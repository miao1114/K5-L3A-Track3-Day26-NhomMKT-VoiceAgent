# Thông tin nhóm

Chỉ điền file này nếu **làm nhóm (2–3 người)**. Làm cá nhân thì không cần điền.

Tên nhóm: NhomMKT
Lớp (L3A / L3B): L3A

## Thành viên

| STT | Họ tên | MSSV | Vai trò | Phần việc chính |
| --- | --- | --- | --- | --- |
| 1 | Nguyễn Đức Minh | 2A20260365 | Trưởng nhóm | CP1 & CP2: Thiết lập cấu hình, chọn domain Hỗ trợ Sinh viên & Quy chế Học vụ, viết `knowledge/faq.md` (16 mục), viết `ARCHITECTURE.md` (mục 1, 2, 3, 5, 6), tạo khung `eval/questions.json`, phân công & tổng hợp `TEAM.md` |
| 2 | Nguyễn Trần Anh Khôi | 2A202603422 | Thành viên | CP3 & CP4: Hoàn thiện bộ câu hỏi `eval/questions.json` (≥ 15 câu đa dạng văn nói/không dấu, ≥ 3 ngoài phạm vi, `voice-agent eval` ≥ 80%); chạy thí nghiệm tuning ≥ 3 cấu hình, đo latency thực tế và hoàn thiện mục 4 `ARCHITECTURE.md` |
| 3 | Nguyễn Nghiêm Khánh Tiệp | 2A2026 | Thành viên | CP5: Hỏi bằng giọng nói toàn bộ bộ eval trên cấu hình chốt, điền `docs/EVALUATION.md` từ `logs/transcript-*.jsonl`, cập nhật cột kiểm tra mục 5 `ARCHITECTURE.md`, quay video demo 1–2 phút, điền `report/README.md` và kiểm tra `voice-agent submission-check` |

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

### Thành viên 3: Nguyễn Nghiêm Khánh Tiệp (`2A2026`) — CP5 (Đánh giá End-to-End, Video Demo & Nộp bài)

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

- Phần việc đã làm: *(Cập nhật sau khi hoàn thành CP3 & CP4)*
- Commit / file chính: `eval/questions.json`, `ARCHITECTURE.md` (Mục 4 & 6)
- Điều học được: *(Cập nhật sau khi hoàn thành)*

## NguyenNghiemKhanhTiep-2A2026

- Phần việc đã làm: *(Cập nhật sau khi hoàn thành CP5)*
- Commit / file chính: `docs/EVALUATION.md`, `report/README.md`, `ARCHITECTURE.md` (Mục 5)
- Điều học được: *(Cập nhật sau khi hoàn thành)*
