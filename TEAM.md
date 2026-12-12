# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: NhomMKT
Lớp (L3A / L3B): L3A

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Nguyễn Đức Minh | 2A20260365 | Trưởng nhóm | CP1 & CP2: Thiết lập cấu hình, chọn domain Hỗ trợ Sinh viên & Quy chế Học vụ, viết `knowledge/faq.md` (16 mục), viết `ARCHITECTURE.md` (mục 1, 2, 3, 5, 6), tạo khung `eval/questions.json`, phân công & tổng hợp `TEAM.md` |
| 2 | Nguyễn Trần Anh Khôi | 2A202603422 | Thành viên | CP3 & CP4: Hoàn thiện bộ câu hỏi `eval/questions.json` (≥ 15 câu đa dạng văn nói/không dấu, ≥ 3 ngoài phạm vi, `voice-agent eval` ≥ 80%); chạy thí nghiệm tuning ≥ 3 cấu hình, đo latency thực tế và hoàn thiện mục 4 `ARCHITECTURE.md` |
| 3 | Nguyễn Nghiêm Khánh Tiệp | 2A202603863 | Thành viên | CP5: Hỏi bằng giọng nói toàn bộ bộ eval trên cấu hình chốt, điền `docs/EVALUATION.md` từ `logs/transcript-*.jsonl`, cập nhật cột kiểm tra mục 5 `ARCHITECTURE.md`, quay video demo 1–2 phút, điền `report/README.md` và kiểm tra `voice-agent submission-check` |

## Kế hoạch phân công chi tiết cho 2 thành viên còn lại

### Thành viên 2: Nguyễn Trần Anh Khôi (`2A202603422`) — CP3 & CP4 (Bộ đánh giá & Tuning)

1. **Hoàn thiện `eval/questions.json` (CP3):**
   - Kiểm tra và mở rộng `eval/questions.json` (hiện đã có khung 16 câu) để đảm bảo câu hỏi đa dạng cách diễn đạt (từ đồng nghĩa, không dấu, văn nói tự nhiên khác hẳn heading trong `knowledge/faq.md`) và có ít nhất 3 câu ngoài phạm vi (`"expect": null`).
   - Chạy `voice-agent ask "<câu>"` và `voice-agent eval`, tinh chỉnh `KB_MIN_SCORE` / `KB_TOP_K` (hoặc góp ý tinh chỉnh từ khóa heading nếu cần) để retrieval accuracy đạt `≥ 80%` (khuyến khích `≥ 90%`).
2. **Thí nghiệm Tuning & Đo latency thực tế (CP4):**
   - Cài đặt `.env` với `OPENAI_API_KEY` thật, chạy `voice-agent check --online` và `voice-agent run`.
   - Thử nghiệm ít nhất **3 cấu hình khác nhau** so với baseline `.env.example` (ví dụ: thay đổi `VAD_STOP_SECS` giữa `0.2` / `0.6` / `1.0`, đổi `LLM_MODEL` hoặc `LLM_MAX_TOKENS`, chỉnh `TTS_VOICE` / `TTS_SPEED`).
   - Với mỗi cấu hình, hỏi cùng một bộ `≥ 5` câu qua micro, đọc `TTFB` trong log terminal và ghi nhận số lần bot cắt lời.
   - Điền đầy đủ bảng kết quả, kết luận cấu hình chốt (trade-off độ trễ vs. cắt lời) vào **Mục 4** và thông số máy/mạng vào **Mục 6** của `ARCHITECTURE.md` (xóa hết `TODO` ở Mục 4).
   - *(Tuỳ chọn cộng điểm)*: Thực hiện 1 bài trong `docs/advanced/` (ví dụ Bài C: Đo latency tự động hoặc Bài A: Embedding retrieval) kèm test mới.

### Thành viên 3: Nguyễn Nghiêm Khánh Tiệp (`2A202603863`) — CP5 (Đánh giá End-to-End, Video Demo & Nộp bài)

1. **Đánh giá End-to-End bằng giọng nói (`docs/EVALUATION.md`):**
   - Dùng cấu hình chốt từ Thành viên 2, chạy `voice-agent run` và hỏi bằng giọng nói toàn bộ các câu trong `eval/questions.json`.
   - Mở file log tại `logs/transcript-*.jsonl`, lấy câu STT nghe được và câu bot trả lời để điền đầy đủ **Mục 1, 2, 3, 4** của `docs/EVALUATION.md` (gồm kết quả `voice-agent eval`, bảng từng câu hỏi giọng nói, bảng tổng hợp chỉ số, và phân tích 3 lỗi đáng chú ý nhất + cách sửa).
   - Cập nhật cột **Đã kiểm tra?** trong **Mục 5 (Failure policy)** của `ARCHITECTURE.md` theo kết quả chạy thực tế (xóa toàn bộ `TODO` còn lại).
2. **Quay Video Demo & Hoàn thiện `report/README.md`:**
   - Quay màn hình có tiếng dài **1–2 phút**, thể hiện đủ 3 tình huống: (1) một câu trả lời đúng theo tài liệu, (2) một câu ngoài phạm vi bị từ chối lịch sự, (3) một lần người dùng ngắt lời bot (barge-in).
   - Upload video lên Google Drive, bật quyền *Bất kỳ ai có đường liên kết đều xem được*, dán link vào `report/README.md`.
   - Điền thông tin nhóm (`NhomMKT`, `L3A`, domain đã chọn) và bảng *Khai báo sử dụng AI* trong `report/README.md`.
3. **Kiểm tra trước khi nộp:**
   - Chạy `ruff check . && pytest -q` và `voice-agent submission-check` đến khi báo `"Sẵn sàng nộp bài."` và GitHub Actions CI xanh.
   - Xác nhận không commit `.env`, API key hoặc file audio/video, rồi báo cả nhóm tự nộp link repo lên LMS trước `23h59`.

## Phần cá nhân

Mỗi thành viên tạo một mục riêng, đổi tiêu đề `HoVaTen-MSSV` thành họ tên không dấu và MSSV của
mình, rồi tự viết.

## NguyenDucMinh-2A20260365

- **Phần việc đã làm:**
  - Nghiên cứu toàn bộ tài liệu hướng dẫn (`README.md`, `CHECKPOINTS.md`, `ARCHITECTURE.md`, `RUBRIC.md`, `RULES.md`, `SUBMISSION.md`, `docs/02-tuning.md`, `docs/examples/`).
  - Lập kế hoạch phân công khối lượng công việc cho 3 thành viên trong `TEAM.md`.
  - Hoàn thành CP1 & CP2: Chọn domain **Hỗ trợ Sinh viên & Quy chế Học vụ**, biên soạn `knowledge/faq.md` gồm 16 mục hỏi đáp chuẩn văn nói (mỗi mục 1–3 câu súc tích, không markdown, dễ đọc TTS).
  - Tạo bộ khung `eval/questions.json` (16 câu: 13 trong phạm vi + 3 ngoài phạm vi) khớp với `knowledge/faq.md` mới để đảm bảo `test_evaluation.py` không bị lỗi khi bàn giao cho Thành viên 2.
  - Hoàn thiện `ARCHITECTURE.md` phần thiết kế hệ thống: Mục 1 (System overview & domain), Mục 2 (Thành phần & cấu hình khởi tạo), Mục 3 (Grounding & an toàn dữ liệu), Mục 5 (Failure policy thiết kế), Mục 6 (Reproducibility).
- **Commit / file chính:**
  - `knowledge/faq.md`
  - `eval/questions.json`
  - `ARCHITECTURE.md`
  - `TEAM.md`
- **Điều học được:**
  - Hiểu rõ pipeline cascade của Pipecat (WebRTC → Silero VAD → STT → LLM + `search_knowledge` → TTS) và cách kiểm soát grounding qua system prompt + ngưỡng `KB_MIN_SCORE`.
  - Biết cách viết knowledge base tối ưu cho cả tìm kiếm từ khóa có trọng số IDF/bỏ dấu tiếng Việt (heading chứa từ khóa văn nói) lẫn trải nghiệm đọc TTS tự nhiên (câu ngắn, không bảng/ký hiệu).

## NguyenTranAnhKhoi-2A202603422

- **Phần việc đã làm:**
  - CP3: viết lại `eval/questions.json` thành 24 câu (19 trong phạm vi, phủ đủ 16 mục; 5 ngoài phạm vi), gồm văn nói, từ đồng nghĩa và câu không dấu.
  - CP3: bộ 16 câu ban đầu đạt 94% (15/16) nhưng nhiều câu gần trùng heading; bộ 24 câu mới chỉ đạt 75% (18/24). Bổ sung từ đồng nghĩa vào 6 heading của `knowledge/faq.md`, đạt 92% (22/24).
  - CP3: thử `KB_MIN_SCORE` 0.15 / 0.2 / 0.25 / 0.3, kết quả lần lượt 88% / 92% / 75% / 62%, nên giữ 0.2. `KB_TOP_K` không ảnh hưởng chỉ số này vì eval chỉ xét kết quả đầu tiên.
  - CP3: còn 2 câu sai, giữ lại trong bộ eval: "muốn ra trường thì phải đủ những gì" (không tìm thấy) và "kết quả trận bóng đá tối qua thế nào" (khớp nhầm chữ "kết quả" ở mục bảo lưu). Trên 17 câu kiểm chứng riêng (`voice-agent eval --path eval/heldout.json`), số câu đúng chỉ tăng từ 7 lên 9.
  - CP4: viết `src/voice_agent/latency.py`, lệnh `voice-agent latency` và `tests/test_latency.py` để đo latency và số lần bị cắt lời tự động.
  - CP4: đo 4 cấu hình bằng giọng nói, mỗi cấu hình 6 câu hỏi chung. Latency trung bình: baseline 4.74 giây, `VAD_STOP_SECS=0.6` 4.82 giây, `VAD_STOP_SECS=1.0` 5.66 giây, `LLM_MODEL=gpt-4.1` 3.92 giây. Chốt `VAD_STOP_SECS=0.2` + `LLM_MODEL=gpt-4.1` (đúng 6/6, không bị cắt lời).
- **Commit / file chính:** `eval/questions.json`, `knowledge/faq.md` (heading), `src/voice_agent/latency.py`, `tests/test_latency.py`, `ARCHITECTURE.md` (Mục 4 & 6)
- **Điều học được:**
  - Điểm eval cao chưa chắc là retrieval tốt: câu hỏi càng giống heading thì điểm càng đẹp. Tìm kiếm từ khóa yếu với từ đồng nghĩa, và thêm từ vào heading này có thể kéo nhầm câu của heading khác.
  - Tăng `VAD_STOP_SECS` chắc chắn làm bot chậm hơn nhưng chưa chắc bớt cắt lời, vì smart-turn mới là bên quyết định người dùng đã nói xong.
  - Phải đọc log từng lượt thay vì chỉ nhìn số trung bình: log cho thấy có lượt STT nghe sai, có lượt LLM bỏ qua tool và tự thêm thông tin.

## NguyenNghiemKhanhTiep-2A202603863

- Phần việc đã làm:
  - Chạy lại `voice-agent eval` trên cấu hình chốt: 92% (22/24), điền Mục 1 `docs/EVALUATION.md`.
  - Phân tích 3 lỗi (STT nghe sai ngôn ngữ, `gpt-4.1-mini` tự thêm thông tin, retrieval lệch cách
    nói) ở Mục 4 `docs/EVALUATION.md`, có chỉ ra stopword "ra" làm mất cụm "ra trường".
  - Hỏi bằng giọng nói đủ 24 câu của bộ eval, thử ngắt lời và im lặng trong cùng phiên `d405e161`:
    đúng tài liệu 18/19, từ chối đúng 5/5, 1 câu bịa, latency trung bình 4.18 giây. Điền Mục 2, 3
    `docs/EVALUATION.md`. Phiên này chạy nhầm `gpt-4.1-mini` do `.env` có hai dòng `LLM_MODEL`.
  - Điền cột kiểm tra Mục 5 `ARCHITECTURE.md` cho cả 5 tình huống.
- Commit / file chính: `docs/EVALUATION.md`, `report/README.md`, `ARCHITECTURE.md` (Mục 5)
- Điều học được: 
   - Cách quay video demo cũng như thực hiện luồng End-to-End như 1 người dùng thực thụ.
   - Cần tỉ mỉ test các trường hợp để check xem hệ thống trả lời đã phù hợp hay chưa

