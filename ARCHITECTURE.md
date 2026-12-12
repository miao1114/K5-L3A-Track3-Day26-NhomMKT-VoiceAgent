# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Luồng xử lý giọng nói thời gian thực sử dụng Pipecat pipeline theo mô hình cascade (STT → LLM → TTS):

1. Micro của người dùng gửi âm thanh qua trình duyệt (WebRTC tại `http://localhost:7860/client`).
2. `SileroVADAnalyzer` phát hiện khoảng lặng để xác định thời điểm người dùng nói xong (`VAD_STOP_SECS`).
3. STT chuyển đoạn âm thanh thành văn bản tiếng Việt.
4. LLM đọc văn bản, gọi tool `search_knowledge` tra cứu trong `knowledge/faq.md` (sử dụng tìm kiếm từ khóa có trọng số IDF và chuẩn hóa bỏ dấu tiếng Việt).
5. TTS tổng hợp câu trả lời ngắn gọn thành giọng nói phát lại qua WebRTC về loa người dùng.
6. Toàn bộ lượt hội thoại (chỉ văn bản, không ghi audio hay key) được lưu vào `logs/transcript-<session>.jsonl`.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge (knowledge/faq.md)
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
                                │
                                ▼
                    logs/transcript-<session>.jsonl
```

- **Domain đã chọn:** Hỗ trợ Sinh viên & Quy chế Học vụ (đăng ký tín chỉ, rút môn, học phí, bảo lưu, điểm danh, cảnh báo học vụ, học lại/cải thiện, học bổng, thẻ sinh viên, xét tốt nghiệp, thực tập, chuyển ngành, ký túc xá, Wi-Fi, y tế/tư vấn tâm lý, liên hệ phòng CTSV).
- **Người dùng mục tiêu:** Sinh viên cần tra cứu nhanh quy định học vụ và thủ tục hành chính bằng giọng nói.
- **Phạm vi câu hỏi:** Chỉ trả lời các câu hỏi nằm trong 16 mục của `knowledge/faq.md`; các câu hỏi ngoài phạm vi được từ chối lịch sự.

## 2. Thành phần và cấu hình chốt

*(Cấu hình khởi tạo ban đầu từ `.env.example`; các tham số tối ưu cuối cùng sẽ được chốt sau thí nghiệm CP4 ở Mục 4.)*

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Nhận dạng tiếng Việt tốt, dễ cấu hình chung một `OPENAI_API_KEY` |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Phản hồi nhanh (TTFB thấp), hỗ trợ function calling ổn định, bám sát tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `TTS_VOICE=marin`, `TTS_SPEED=1.0` | Giọng đọc tự nhiên, hỗ trợ `TTS_INSTRUCTIONS` tiếng Việt rõ ràng |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2` (cần tune ở CP4), `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Hỗ trợ phát hiện ngắt lời (barge-in) và kiểm soát độ trễ chờ hết lượt |
| Knowledge base | `knowledge/faq.md` (16 mục tự biên soạn) | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Độ dài câu trả lời 1–3 câu, không markdown, tối ưu cho TTS đọc thành tiếng |

## 3. Grounding và an toàn

- **System prompt (`src/voice_agent/prompts.py`):** Bắt buộc trả lời bằng tiếng Việt, tối đa 3 câu ngắn, không dùng markdown/emoji/bảng/gạch đầu dòng để TTS đọc tự nhiên.
- **Khi nào gọi tool:** Với mọi câu hỏi về kiến thức, LLM bắt buộc phải gọi `search_knowledge` trước khi trả lời (chỉ bỏ qua với câu chào hỏi, cảm ơn, tạm biệt).
- **Xử lý `found=false`:** Khi `search_knowledge` không tìm thấy mục nào đạt ngưỡng `KB_MIN_SCORE`, prompt ép LLM trả lời đúng mẫu *"Xin lỗi, mình chưa có thông tin này trong tài liệu."* và gợi ý người dùng hỏi chủ đề khác.
- **Chống bịa thông tin:** Kết hợp `LLM_TEMPERATURE=0.3`, chỉ thị chỉ dùng thông tin từ tool trả về, và thiết kế `knowledge/faq.md` ngắn gọn, rõ ràng.
- **An toàn dữ liệu & log (`src/voice_agent/transcript.py`):** `TranscriptLogger` chỉ ghi `ts`, `session`, `role`, `text` (và metadata lượt); tuyệt đối không ghi file âm thanh, không lưu API key hay biến môi trường. File `.env` được loại trừ trong `.gitignore` và kiểm tra bởi `voice-agent submission-check`.

## 4. Thí nghiệm tuning

**Cách đo.** `src/voice_agent/latency.py` gắn `UserBotLatencyObserver` của Pipecat vào pipeline và
ghi từng lượt vào `logs/transcript-*.jsonl`; `voice-agent latency --turns` in trung bình, p90 và TTFB
của STT/LLM/TTS cho mỗi phiên.

- *Latency*: từ lúc người dùng thật sự ngừng nói (gồm cả `VAD_STOP_SECS`) đến lúc bot bắt đầu phát
  tiếng ở server, chưa gồm thời gian trình duyệt phát ra loa.
- *Bị cắt lời*: người dùng nói tiếp trong vòng 2 giây sau khi agent cho là đã hết lượt; người đo
  đối chiếu lại bằng tai.

**Bộ câu hỏi chung.** Mỗi cấu hình là một phiên mới, hỏi đúng 6 câu sau qua micro, mỗi lần chỉ đổi
một tham số:

1. "Hạn chót đóng học phí là khi nào?"
2. "Ờ… cho em hỏi… *(dừng khoảng 1 giây)* … mất thẻ sinh viên thì cấp lại ở đâu?" (câu thử cắt lời)
3. "Nghỉ học bao nhiêu buổi thì bị cấm thi?"
4. "Cần mấy phẩy thì được học bổng vậy ạ?"
5. "Em muốn đổi sang ngành khác thì cần điều kiện gì?"
6. "Giá vé gửi xe máy trong trường là bao nhiêu?" (ngoài phạm vi, phải từ chối)

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | `VAD_STOP_SECS=0.6` | TODO | TODO | TODO | TODO |
| 2 | `VAD_STOP_SECS=1.0` | TODO | TODO | TODO | TODO |
| 3 | `LLM_MODEL=gpt-4.1` | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | `search_knowledge` trả `found=false`, bot từ chối lịch sự và gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Bot hỏi lại một câu ngắn để làm rõ (theo quy tắc 6 trong `prompts.py`) | TODO |
| Người dùng ngắt lời | Khi `ALLOW_INTERRUPTIONS=true`, Silero VAD phát hiện giọng nói mới và dừng phát TTS ngay lập tức | TODO |
| Provider lỗi 401/429/timeout | `voice-agent check --online` phát hiện trước khi chạy; khi runtime cần kiểm tra log terminal và key/quota | TODO |
| Người dùng im lặng lâu | Bot giữ kết nối chờ lượt mới; không tự bịa câu trả lời | TODO |

## 6. Reproducibility

- **Phiên bản Python yêu cầu:** `>=3.11,<3.15` (môi trường kiểm thử trên Windows: Python 3.14.10).
- **Framework:** `pipecat-ai[openai,anthropic,deepgram,cartesia,runner,silero,webrtc]>=1.18,<2`, `python-dotenv>=1.1,<2`.
- **Lệnh kiểm tra & chạy:**
  - Offline test & lint: `ruff check . && pytest -q`
  - Đánh giá retrieval offline: `voice-agent eval`
  - Kiểm tra cấu hình & API key: `voice-agent check --online`
  - Khởi chạy server WebRTC: `voice-agent run` (truy cập `http://localhost:7860/client`)
  - Tổng hợp latency từ transcript: `voice-agent latency --turns`
- **Phần cứng/mạng của máy đo CP4:** Dell G15 5511 (Intel Core i5-11400H, 16 GB RAM), Windows 11 Pro
  build 26300, Python 3.12.10, `pipecat-ai` 1.18.0; Wi-Fi 6 Intel AX201, link 144 Mbps. Bắt tay TCP tới
  `api.openai.com` 46–68 ms (3 lần đo bằng `curl`). Server và trình duyệt chạy cùng máy (`localhost`).
