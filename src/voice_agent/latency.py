"""Đo latency và số lần nghi bị cắt lời của từng lượt, ghi vào transcript JSONL.

Latency = từ lúc người dùng THẬT SỰ ngừng nói (đã trừ ``VAD_STOP_SECS``) đến lúc bot bắt đầu
phát tiếng ở phía server. Không gồm độ trễ mạng/phát loa của trình duyệt.

"Nghi bị cắt lời" = người dùng nói tiếp trong vòng ``CUTOFF_WINDOW_SECS`` sau khi agent cho là
họ đã nói xong. Đây là ước lượng tự động: người đo vẫn phải đối chiếu với tai nghe thực tế.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable
from pathlib import Path

from .config import AgentConfig
from .transcript import TranscriptLogger, read_transcript

CUTOFF_WINDOW_SECS = 2.0
SERVICES = ("stt", "llm", "tts")


def config_record(cfg: AgentConfig) -> dict[str, object]:
    """Các tham số tuning của phiên (không có API key), để biết số đo thuộc cấu hình nào."""
    return {
        "VAD_STOP_SECS": cfg.vad_stop_secs,
        "VAD_CONFIDENCE": cfg.vad_confidence,
        "ALLOW_INTERRUPTIONS": cfg.allow_interruptions,
        "LLM_MODEL": cfg.model_for("llm"),
        "LLM_TEMPERATURE": cfg.llm_temperature,
        "LLM_MAX_TOKENS": cfg.llm_max_tokens,
        "STT_MODEL": cfg.model_for("stt"),
        "TTS_MODEL": cfg.model_for("tts"),
        "TTS_VOICE": cfg.tts_voice,
        "TTS_SPEED": cfg.tts_speed,
        "KB_TOP_K": cfg.kb_top_k,
        "KB_MIN_SCORE": cfg.kb_min_score,
    }


class TurnMetrics:
    """Nhận sự kiện từ Pipecat và ghi dòng ``latency`` / ``cutoff`` vào transcript."""

    def __init__(self, transcript: TranscriptLogger, now: Callable[[], float] = time.time):
        self._transcript = transcript
        self._now = now
        self._turn_stopped_at: float | None = None

    def user_turn_started(self) -> None:
        if self._turn_stopped_at is None:
            return
        gap = self._now() - self._turn_stopped_at
        self._turn_stopped_at = None
        if gap <= CUTOFF_WINDOW_SECS:
            self._transcript.write("cutoff", f"nói tiếp sau {gap:.2f}s", gap=round(gap, 3))

    def user_turn_stopped(self) -> None:
        self._turn_stopped_at = self._now()

    def latency_measured(self, breakdown) -> None:
        """Handler cho ``UserBotLatencyObserver.on_latency_breakdown``."""
        if breakdown.user_turn_start_time is None:  # câu chào, không phải lượt trả lời
            return
        secs = self._now() - breakdown.user_turn_start_time
        # Một lượt có tool call gọi LLM 2 lần, nên TTFB được cộng dồn theo loại service.
        ttfb: dict[str, float] = {}
        for metric in breakdown.ttfb:
            for kind in SERVICES:
                if kind in metric.processor.lower():
                    ttfb[kind] = round(ttfb.get(kind, 0.0) + metric.duration_secs, 3)
        self._transcript.write("latency", f"{secs:.2f}s", secs=round(secs, 3), ttfb=ttfb)


def percentile(values: list[float], pct: float) -> float:
    """Nearest-rank percentile; ``values`` không rỗng."""
    ordered = sorted(values)
    return ordered[max(0, math.ceil(pct / 100 * len(ordered)) - 1)]


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def summarize(path: Path) -> dict[str, object]:
    """Tổng hợp một file transcript (một phiên = một cấu hình)."""
    records = read_transcript(path)
    # Không có TTFB của LLM = bot đang đọc câu chào (tiếng ồn lúc chào bị tính thành một lượt).
    turns = [r for r in records if r["role"] == "latency" and "llm" in r["ttfb"]]
    secs = [r["secs"] for r in turns]
    ttfb = {
        kind: mean(values)
        for kind in SERVICES
        if (values := [r["ttfb"][kind] for r in turns if kind in r["ttfb"]])
    }
    config = next((r["config"] for r in records if r["role"] == "config"), {})
    return {
        "session": records[0]["session"] if records else path.stem,
        "config": config,
        "turns": len(secs),
        "mean": mean(secs) if secs else None,
        "p90": percentile(secs, 90) if secs else None,
        "ttfb": ttfb,
        "cutoffs": sum(r["role"] == "cutoff" for r in records),
        "dialog": [r for r in records if r["role"] in ("user", "assistant", "latency", "cutoff")],
    }
