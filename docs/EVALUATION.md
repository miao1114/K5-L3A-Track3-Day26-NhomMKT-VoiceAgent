# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 92% (22/24)
```

Hai câu sai:

- "muốn ra trường thì phải đủ những gì": không tìm thấy (điểm cao nhất 0.17 < `KB_MIN_SCORE=0.2`).
- "kết quả trận bóng đá tối qua thế nào" (ngoài phạm vi): khớp nhầm mục bảo lưu kết quả học tập, điểm 0.29.

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

Ba lỗi dưới đây lấy từ các phiên đo CP4 (bảng Mục 4 `ARCHITECTURE.md`) và từ `voice-agent eval`.

**Lỗi 1 — STT nghe tiếng Việt thành ngôn ngữ khác (nguyên nhân: STT).** Ở cấu hình
`VAD_STOP_SECS=1.0`, STT trả về chữ nước ngoài hai lượt liên tiếp; ở cấu hình `gpt-4.1` cũng có một
lượt như vậy. Ở baseline, câu "giá vé gửi xe máy" bị nghe thành "vé buổi chiếu". Bot làm đúng quy
tắc: hỏi lại chứ không đoán, nhưng người dùng phải nói lại nên lượt đó chậm gấp đôi. Đổi VAD hay
LLM đều không hết lỗi này vì nó nằm trước LLM. Đề xuất: khoá ngôn ngữ STT về tiếng Việt
(`language="vi"`) thay vì để tự nhận diện, hoặc thử Deepgram `nova-3` với tiếng Việt rồi so số lượt
nghe sai trên cùng bộ câu.

**Lỗi 2 — `gpt-4.1-mini` bỏ qua tool và tự thêm thông tin (nguyên nhân: LLM/prompt).** Ở cấu hình
`VAD_STOP_SECS=0.6`, câu hỏi về mất thẻ sinh viên được trả lời mà không gọi `search_knowledge`, và
bot thêm "mang theo giấy tờ tùy thân". Trong `knowledge/faq.md` không có ý này: mục thẻ sinh viên
chỉ nói báo khoá thẻ, đăng ký ở phòng Công tác Sinh viên, lệ phí năm mươi nghìn và chờ năm ngày.
Câu nghe hợp lý nên rất khó phát hiện nếu không đối chiếu tài liệu. Đã sửa bằng cách chốt
`LLM_MODEL=gpt-4.1`: các phiên đo với model này chưa thấy lặp lại. Nếu cần giữ model nhỏ cho rẻ,
có thể đặt `tool_choice="required"` ở lượt đầu để buộc tra cứu trước khi trả lời.

**Lỗi 3 — tìm kiếm từ khoá lệch với cách nói (nguyên nhân: retrieval).** Câu "muốn ra trường thì
phải đủ những gì" không tìm thấy vì "ra" nằm trong danh sách stopword, cụm "ra trường" bị mất. Các
từ còn lại ("muốn", "trường", "phải", "đủ") xuất hiện ở nhiều mục nên trọng số IDF thấp, điểm chỉ
0.17. Ngược lại, câu ngoài phạm vi "kết quả trận bóng đá" khớp cụm "kết quả" của mục bảo lưu kết
quả học tập với điểm 0.29, vượt ngưỡng. Lúc đó LLM vẫn nhận đoạn bảo lưu, và chỉ prompt mới giúp
bot không trả lời lạc đề. Đề xuất: thêm cách nói "đủ điều kiện ra trường" vào heading mục tốt
nghiệp, bỏ "ra" khỏi stopword, và về lâu dài dùng embedding retrieval (Bài A trong
`docs/advanced/`) để xử lý từ đồng nghĩa.
