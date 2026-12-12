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

Cấu hình chốt = `.env.example` + `LLM_MODEL=gpt-4.1` (số liệu và lý do ở Mục 4).

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Nhận dạng tiếng Việt tốt, dễ cấu hình chung một `OPENAI_API_KEY` |
| LLM | OpenAI `gpt-4.1` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Trả lời đúng 6/6 câu thử và có latency thấp nhất trong 4 cấu hình đã đo |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `TTS_VOICE=marin`, `TTS_SPEED=1.0` | Giọng đọc tự nhiên, hỗ trợ `TTS_INSTRUCTIONS` tiếng Việt rõ ràng |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Hỗ trợ ngắt lời (barge-in); tăng lên 0.6 hoặc 1.0 làm chậm hơn mà không giảm số lần cắt lời |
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
- *Bị cắt lời*: người dùng nói tiếp trong vòng 2 giây sau khi agent cho là đã hết lượt. Đây là
  số đếm tự động từ log, không phải đếm bằng tai.
- *Latency TB* tính trên mọi lượt nói của phiên, kể cả lượt STT nghe sai. TTFB của STT đã gồm
  `VAD_STOP_SECS`, nên không cộng thẳng các TTFB để ra latency.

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
| 0 | Baseline (`.env.example`) | 4.74 (p90 6.37) | 0 | 6/6 | Câu 2 ngập ngừng vẫn được ghép đủ. Câu 6 bị STT nghe thành "vé buổi chiếu" nhưng bot vẫn từ chối đúng. Một phiên trước đó bị ngắt sau câu 1 bởi lượt nói không rõ lời nên đo lại từ đầu (phiên hỏng có 1 lần cắt lời, không tính vào bảng) |
| 1 | `VAD_STOP_SECS=0.6` | 4.82 (p90 6.89) | 1 | 5/6 | Câu 4 bị cắt, phải hỏi lại. Câu 2 sai grounding: LLM không gọi `search_knowledge` và tự thêm "mang theo giấy tờ tùy thân" |
| 2 | `VAD_STOP_SECS=1.0` | 5.66 (p90 5.84) | 1 | 4/6 | Chậm nhất. STT nghe sai 2 lượt liên tiếp (ra chữ nước ngoài), bot hỏi lại; câu 3 và 4 không có câu trả lời trong log. Lần cắt lời xảy ra lúc nói chen câu chào |
| 3 | `LLM_MODEL=gpt-4.1` | 3.92 (p90 4.65) | 0 | 6/6 | STT nghe sai 1 lượt, bot hỏi lại và câu 4 đúng ở lần nói thứ hai |

Các lượt STT nghe sai chỉ gọi LLM một lần nên ngắn hơn và kéo trung bình xuống. Nếu chỉ tính lượt có
tra cứu `search_knowledge` (LLM được gọi hai lần, TTFB LLM cộng dồn > 1 giây):

| Cấu hình | Số lượt có tra cứu | Latency TB (s) |
| --- | ---: | ---: |
| #0 `VAD_STOP_SECS=0.2`, `gpt-4.1-mini` | 6 | 4.74 |
| #1 `VAD_STOP_SECS=0.6` | 6 | 5.34 |
| #2 `VAD_STOP_SECS=1.0` | 4 | 5.60 |
| #3 `VAD_STOP_SECS=0.2`, `gpt-4.1` | 6 | 4.09 |

**Kết luận:** chốt cấu hình #3 (`VAD_STOP_SECS=0.2`, `LLM_MODEL=gpt-4.1`).

- **VAD:** tăng từ 0.2 lên 1.0 làm chậm thêm khoảng 0.9 giây nhưng không giảm số lần cắt lời (0 → 1). Ở mức
  0.2, câu 2 có chỗ ngập ngừng vẫn được ghép đủ, nhờ mô hình smart-turn của Pipecat quyết định thời điểm hết lượt.
- **LLM:** `gpt-4.1` đúng 6/6 và nhanh hơn baseline khoảng 0.65 giây ở lượt có tra cứu. Điều này ngược với dự
  đoán model nhỏ sẽ nhanh hơn. Baseline có một lượt TTFB LLM tới 3.3 giây, nên một phần chênh lệch có thể do
  tải của provider lúc đo. Đổi lại, `gpt-4.1` có giá token cao hơn `gpt-4.1-mini`.
- **Grounding:** `gpt-4.1-mini` có một lần bỏ qua tool và thêm chi tiết ngoài tài liệu (#1, câu 2); chưa thấy lỗi
  này ở `gpt-4.1`.
- **Giới hạn:** mỗi cấu hình chỉ có một phiên với 6–9 lượt và một người nói, nên chênh lệch nhỏ chưa đủ tin cậy.
  Latency 4–5 giây vẫn chậm cho hội thoại. STT đôi khi nghe tiếng Việt thành ngôn ngữ khác ở mọi cấu hình, tuning
  VAD và LLM không sửa được lỗi này.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | `search_knowledge` trả `found=false`, bot từ chối lịch sự và gợi ý chủ đề khác | Có. `voice-agent eval`: 4/5 câu ngoài phạm vi trả `found=false`; câu "kết quả trận bóng đá" khớp nhầm mục bảo lưu (xem Lỗi 3 trong `docs/EVALUATION.md`). Bằng giọng nói ở CP4: câu "giá vé gửi xe máy" bị từ chối đúng ở cả 4 cấu hình. CP5 (phiên `d405e161`): từ chối đúng 5/5 câu ngoài phạm vi, kể cả câu bóng đá |
| STT nghe sai / câu mơ hồ | Bot hỏi lại một câu ngắn để làm rõ (theo quy tắc 6 trong `prompts.py`) | Có. Ở CP4, cấu hình #2 và #3 có lượt STT ra chữ nước ngoài; bot hỏi lại và không đoán câu trả lời. CP5: bot hỏi lại ở các lượt STT ra chữ Hán, nhưng một lượt nghe sai giống câu hợp lệ ("Gần mấy phẩy. Thì vào học mà.") thì bot trả lời luôn sang chủ đề khác (Lỗi 1 trong `docs/EVALUATION.md`) |
| Người dùng ngắt lời | Khi `ALLOW_INTERRUPTIONS=true`, Silero VAD phát hiện giọng nói mới và dừng phát TTS ngay lập tức | Có. CP5: nói chen khi bot đang trả lời về tốt nghiệp, bot dừng ngay cả 2 lần thử (log ghi `interrupted: true`). Tuy vậy câu chen ngắn "thôi, cho em hỏi học phí" bị STT nghe thành chữ Hán nên bot phải hỏi lại; nói đủ câu thì bot trả lời đúng |
| Provider lỗi 401/429/timeout | `voice-agent check --online` phát hiện trước khi chạy; khi runtime cần kiểm tra log terminal và key/quota | Một phần. `tests/test_config.py` kiểm tra thiếu key hoặc key mẫu bị báo lỗi trước khi chạy. Chưa gặp 429/timeout thật trong các phiên đo |
| Người dùng im lặng lâu | Bot giữ kết nối chờ lượt mới; không tự bịa câu trả lời | Có. CP5: im lặng khoảng 50 giây, bot không nói gì và kết nối vẫn còn; bot vẫn nghe và phản hồi câu hỏi tiếp theo (câu đó bị STT nghe sai, xem `docs/EVALUATION.md`) |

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
