from __future__ import annotations

import asyncio
import time

import pytest

from voice_agent.cli import main
from voice_agent.config import load_config
from voice_agent.latency import TurnMetrics, config_record, percentile, summarize
from voice_agent.transcript import TranscriptLogger, read_transcript


class Clock:
    t = 100.0

    def __call__(self) -> float:
        return self.t


def test_resuming_speech_soon_after_turn_end_counts_as_cutoff(tmp_path):
    log, clock = TranscriptLogger("s", tmp_path), Clock()
    metrics = TurnMetrics(log, now=clock)
    metrics.user_turn_started()  # lượt đầu tiên
    metrics.user_turn_stopped()
    clock.t += 0.8  # ngập ngừng rồi nói tiếp -> bị cắt lời
    metrics.user_turn_started()
    metrics.user_turn_stopped()
    clock.t += 9  # nghe bot xong mới hỏi câu mới
    metrics.user_turn_started()
    assert [r["gap"] for r in read_transcript(log.path)] == [0.8]


def test_percentile_is_nearest_rank():
    assert percentile([3.0, 1.0, 2.0], 50) == 2.0
    assert percentile([float(i) for i in range(1, 11)], 90) == 9.0
    assert percentile([1.5], 90) == 1.5


def test_config_record_never_contains_api_key(base_env):
    assert base_env["OPENAI_API_KEY"] not in str(config_record(load_config(base_env)))


async def test_latency_is_measured_from_real_pipecat_frames(tmp_path):
    """Đẩy frame thật qua observer của Pipecat: fail nếu bản Pipecat mới đổi API."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        MetricsFrame,
        VADUserStartedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.metrics.metrics import TTFBMetricsData
    from pipecat.observers.base_observer import FramePushed
    from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver
    from pipecat.processors.filters.identity_filter import IdentityFilter
    from pipecat.processors.frame_processor import FrameDirection

    log = TranscriptLogger("s", tmp_path)
    metrics = TurnMetrics(log)
    observer = UserBotLatencyObserver()

    @observer.event_handler("on_latency_breakdown")
    async def on_breakdown(_, breakdown):
        metrics.latency_measured(breakdown)

    node = IdentityFilter()

    async def push(frame):
        await observer.on_push_frame(
            FramePushed(node, node, frame, FrameDirection.DOWNSTREAM, timestamp=0)
        )

    await push(BotStartedSpeakingFrame())  # câu chào: không được tính là một lượt
    await push(VADUserStartedSpeakingFrame())
    # VAD chốt lượt 1 giây trước, sau khi đã chờ 0.5 giây im lặng -> latency 1.5 giây.
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.5, timestamp=time.time() - 1.0))
    for value in (0.4, 0.3):
        await push(
            MetricsFrame(data=[TTFBMetricsData(processor="OpenAILLMService#0", value=value)])
        )
    await push(BotStartedSpeakingFrame())
    await asyncio.sleep(0.05)

    summary = summarize(log.path)
    assert summary["turns"] == 1
    assert summary["mean"] == pytest.approx(1.5, abs=0.1)
    assert summary["ttfb"] == {"llm": pytest.approx(0.7)}


def test_latency_command_reports_session(tmp_path, capsys):
    log = TranscriptLogger("abc", tmp_path)
    log.write("config", "cấu hình phiên", config={"VAD_STOP_SECS": 0.6})
    log.write("user", "học phí đóng khi nào")
    log.write("latency", "2.00s", secs=2.0, ttfb={"stt": 0.5, "llm": 0.9})
    log.write("latency", "1.00s", secs=1.0, ttfb={"llm": 0.7})
    log.write("cutoff", "nói tiếp", gap=0.5)
    assert main(["latency", "--turns", str(log.path)]) == 0
    out = capsys.readouterr().out
    assert "VAD_STOP_SECS=0.6" in out and "TB 1.50s" in out and "p90 2.00s" in out
    assert "cắt lời: 1" in out and "học phí đóng khi nào" in out


def test_greeting_after_noise_is_not_counted_as_a_turn(tmp_path):
    log = TranscriptLogger("abc", tmp_path)
    log.write("latency", "0.41s", secs=0.41, ttfb={"tts": 0.7})
    log.write("latency", "4.00s", secs=4.0, ttfb={"llm": 1.5, "tts": 1.5})
    summary = summarize(log.path)
    assert summary["turns"] == 1 and summary["mean"] == 4.0


def test_latency_command_without_measurements_fails(tmp_path, capsys):
    log = TranscriptLogger("abc", tmp_path)
    log.write("user", "xin chào")
    assert main(["latency", str(log.path)]) == 1
    assert "Chưa có số đo" in capsys.readouterr().out
