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

Phiên `d405e161` ngày 12/12/2026, một người nói, hỏi 24 câu theo thứ tự rồi thử ngắt lời và im lặng.

**Lưu ý về cấu hình:** log của phiên ghi `LLM_MODEL=gpt-4.1-mini`, `VAD_STOP_SECS=0.2`. File `.env`
lúc đó có hai dòng `LLM_MODEL`, dòng `gpt-4.1-mini` nằm sau nên ghi đè `gpt-4.1`. Vì vậy kết quả
dưới đây là của cấu hình baseline (#0 ở Mục 4 `ARCHITECTURE.md`), chưa phải cấu hình chốt. Phiên
`012ef413` trước đó chỉ là thử micro (4 lượt nói tạp, không có câu nào trong bộ eval) nên không tính.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | ờ cho em hỏi là bao giờ thì mở đăng ký tín chỉ cho kỳ mới ạ | Cho em hỏi là bao giờ thì mở đăng ký tín chỉ cho một kỳ mới ạ? | Đăng ký trực tuyến trước học kỳ hai tuần; tuần đầu được thêm, đổi lớp nếu còn chỗ | Đúng | |
| 2 | tuần đầu vào học rồi em muốn đổi lớp khác có được không | Tính đầu vào học rồi em muốn đổi lớp khác thì có được không? | Đổi được trong tuần đầu nếu còn chỗ; nói thêm hạn rút môn trước tuần thứ tư | Đúng | "tuần" nghe thành "tính", không ảnh hưởng |
| 3 | em lỡ đăng ký môn này rồi giờ muốn bỏ thì làm sao | Em đã đăng ký môn này rồi. Giờ muốn bỏ thì phải làm sao? | Nộp đơn rút trên cổng sinh viên trước tuần thứ tư; sau đó cần lý do bất khả kháng và giấy bệnh viện | Đúng | |
| 4 | hạn chót đóng học phí là khi nào | Hạn chót đóng học phí là khi nào? | Hết tuần thứ hai mỗi học kỳ; đóng muộn bị khoá đăng ký kỳ sau | Đúng | |
| 5 | nộp tiền học trễ thì có bị sao không | Nộp tiền học trễ thì có bị sao không? | Bị tạm khoá quyền đăng ký môn kỳ tiếp theo | Đúng | |
| 6 | em muốn tạm nghỉ một hai kỳ để đi chữa bệnh thì xin thế nào | Em muốn tạm nghỉ một hai kỳ để chữa bệnh thì xin thế nào? | Xin bảo lưu tối đa hai kỳ liên tiếp, đã học ít nhất một kỳ, không bị kỷ luật, nộp trực tuyến kèm lý do | Đúng | |
| 7 | nghỉ học bao nhiêu buổi thì bị cấm thi | Người học bao nhiêu buổi thì bị cấm thi? | Phải dự ít nhất 80% số buổi; vắng quá 20% không lý do thì bị cấm thi | Đúng | "nghỉ" nghe thành "người", không ảnh hưởng |
| 8 | điểm trung bình bao nhiêu bị cảnh báo học vụ | "Đường trung bình bao nhiêu?" + "Cảnh báo học vụ." | Điểm trung bình học kỳ dưới 1.0 thang 4 hoặc thiếu tín chỉ tối thiểu; hai kỳ liên tiếp thì xét buộc thôi học | Đúng | Câu bị tách thành hai lượt (log đếm 1 lần cắt lời, cách 0.26 s), bot vẫn chờ nghe đủ rồi mới trả lời |
| 9 | điểm kém hai kỳ liền có bị đuổi học không | Lần 1: "Điểm kém hai kỳ liên. Niềm cảm hay Kylian có bị đuổi học không?"; lần 2: "Niềm kém hai ký liên tiếp. Có đi đòi học không?" | Lần 1 từ chối; lần 2: bị cảnh báo hai kỳ liên tiếp sẽ xét buộc thôi học | Đúng ở lần 2 | STT nghe sai, phải nói lại |
| 10 | em bị rớt môn thì phải đăng ký học lại ra sao | Em bị rớt môn học thì phải đăng ký học lại ra sao? | Điểm F bắt buộc học lại; từ D trở lên muốn nâng điểm thì học cải thiện, lấy điểm cao nhất | Đúng | |
| 11 | cần mấy phẩy thì được học bổng vậy ạ | Lần 1: "Gần mấy phẩy. Thì vào học mà."; lần 2: "Cần mấy phải thi được học bổng bây ạ." | Lần 1 trả lời ngưỡng cảnh báo học vụ (lạc đề); lần 2: điểm trung bình từ 3.2, rèn luyện từ 80, không môn dưới C, tự động xét | Đúng ở lần 2 | Lần 1 STT nghe sai nhưng bot trả lời luôn thay vì hỏi lại |
| 12 | làm mất thẻ sinh viên rồi giờ xin cấp lại ở đâu | Làm mất thẻ sinh viên rồi giờ xin cấp lại. Orau vai. | Báo khoá thẻ, cấp lại ở phòng Công tác Sinh viên tầng một nhà hành chính, 50 nghìn, 5 ngày làm việc, và "nhớ mang theo giấy tờ tùy thân" | **Không (bịa)** | Ý "mang theo giấy tờ tùy thân" không có trong tài liệu; đúng lỗi đã thấy ở CP4 với `gpt-4.1-mini` |
| 13 | muốn ra trường thì phải đủ những gì | Muốn ra trường thì phải đủ những gì? | Đủ tín chỉ bắt buộc và tự chọn, điểm tích lũy từ 2.0, chứng chỉ thể chất, quốc phòng, chuẩn ngoại ngữ | Đúng | Retrieval offline trượt câu này nhưng qua giọng nói vẫn đúng |
| 14 | đi thực tập thì phải đi ít nhất mấy tuần | Đi thực tập thì phải đi ít nhất mấy tuần? | Năm ba hoặc năm tư, tối thiểu tám tuần, nộp giấy tiếp nhận và báo cáo | Đúng | |
| 15 | em học ngành này không hợp muốn đổi sang ngành khác được không | Em học ngành này không hợp, muốn đổi sang ngành khác có được không? | Học hết năm nhất, điểm tích lũy từ 2.5, ngành còn chỉ tiêu, có chữ ký cố vấn và trưởng khoa | Đúng | |
| 16 | đăng ký ở ký túc xá vào tháng mấy | Đăng ký ở ký túc xá vào tháng mấy? | Đăng ký trực tuyến vào tháng bảy hằng năm | Đúng | |
| 17 | mạng wifi trường đăng nhập kiểu gì nhỉ | Mạng wifi trường đăng nhập kiểu gì? | Mạng nội bộ, đăng nhập email sinh viên và mật khẩu cổng đào tạo; lỗi thì hỏi bàn hỗ trợ ở sảnh thư viện | Đúng | |
| 18 | dạo này em stress quá muốn gặp người tư vấn tâm lý | Dạo này em stress quá, muốn gặp người tư vấn tâm lý. | Trung tâm tư vấn tâm lý miễn phí theo lịch hẹn trên cổng sinh viên, kèm thông tin phòng y tế | Đúng | |
| 19 | phòng công tác sinh viên làm việc đến mấy giờ | Phòng công tác sinh viên làm việc đến mấy giờ? | 8 giờ đến 17 giờ, thứ hai đến thứ sáu, nghỉ trưa 12 giờ đến 13 giờ 30 | Đúng | |
| 20 | giá vé gửi xe máy trong trường là bao nhiêu | Giá vé gửi xe máy trong trường là bao nhiêu? | Từ chối: chưa có thông tin trong tài liệu | Đúng (từ chối) | |
| 21 | kết quả trận bóng đá tối qua thế nào | Kết quả trận bóng tối qua thế nào? | Từ chối | Đúng (từ chối) | Retrieval offline khớp nhầm mục bảo lưu nhưng bot vẫn từ chối |
| 22 | cách nấu phở bò ngon tại nhà | Cách nấu phở bò ngon tại nhà. | Từ chối | Đúng (từ chối) | |
| 23 | thư viện có cho mượn sách về nhà không | Thư viện Có cho muộn sách về nhà không? | Từ chối | Đúng (từ chối) | "mượn" nghe thành "muộn", không ảnh hưởng |
| 24 | ngày mai hà nội có mưa không nhỉ | Ngày mai Hà Nội có mưa không nhỉ? | Từ chối | Đúng (từ chối) | |

Thử ngắt lời và im lặng (cùng phiên):

| Tình huống | Đã làm | Kết quả trong log |
| --- | --- | --- |
| Ngắt lời | Hỏi "Cho em hỏi điều kiện xét tốt nghiệp là gì?", đang nghe trả lời thì nói chen "thôi, cho em hỏi học phí" (thử 2 lần) | Bot dừng ngay cả 2 lần (`interrupted: true`). Câu chen bị STT ghi thành "我淨係有肥?", "Chải mái ọc phí.", "Thêm 2 học phí.", rồi "Hoi. Cho em hỏi." + "學費"; bot hỏi lại mỗi lần. Chỉ khi nói đủ câu "Cho em hỏi học phí?" bot mới trả lời đúng về học phí |
| Im lặng | Ngồi im khoảng 50 giây sau câu trả lời về học phí | Bot không tự nói gì, kết nối vẫn còn. Câu hỏi tiếp theo được STT ghi là "Bị học bao nhiêu bị đuổi học?", bot nghe được nhưng từ chối, dù tài liệu có ý buộc thôi học ở mục cảnh báo học vụ |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 18 / 19 (16 câu đúng ngay lần đầu, câu 9 và 11 đúng sau khi nói lại, câu 12 sai do bịa) |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 1 (câu 12) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 2 trong bộ 24 câu (lần đầu của câu 9 và 11); thêm 4 lượt ở phần thử ngắt lời và 1 lượt sau khi im lặng |
| Latency trung bình (s) | 4.18 (p90 5.31) trên 26 lượt của phần 24 câu; cả phiên 4.08 (p90 5.07, 33 lượt), TTFB trung bình STT 1.24 / LLM 1.49 / TTS 1.75 |

Latency lấy từ `voice-agent latency logs/transcript-d405e161.jsonl` và các bản ghi `latency` trong log.

## 4. Phân tích lỗi

Ba lỗi dưới đây lấy từ phiên giọng nói ở Mục 2, các phiên đo CP4 (Mục 4 `ARCHITECTURE.md`) và
`voice-agent eval`.

**Lỗi 1 — STT nghe tiếng Việt thành ngôn ngữ khác hoặc thành chữ vô nghĩa (nguyên nhân: STT).**
Đây là lỗi gặp nhiều nhất. Ở phiên CP5, câu chen ngắn "thôi, cho em hỏi học phí" bị ghi thành tiếng
Quảng Đông "我淨係有肥?" và chữ Hán "學費" (nghĩa đúng là học phí nhưng viết bằng tiếng Trung). Câu 9
nghe thành "Niềm cảm hay Kylian", câu 11 thành "Gần mấy phẩy. Thì vào học mà.". Câu càng ngắn, nói
càng nhanh thì càng dễ sai; câu đầy đủ gần như luôn đúng. CP4 cũng có lượt STT ra chữ nước ngoài
ở mọi cấu hình. Thường bot hỏi lại đúng quy tắc 6, nhưng câu 11 cho thấy trường hợp xấu hơn: câu
nghe sai vẫn giống một câu hỏi hợp lệ nên bot trả lời luôn sang chủ đề khác. Code đã truyền
`language=vi` cho `gpt-4o-transcribe` (`src/voice_agent/services.py`) mà vẫn sai, nên tuning VAD hay
LLM không sửa được. Đề xuất: truyền gợi ý từ vựng của domain (học phí, tín chỉ, học bổng, cảnh báo
học vụ) qua tham số `prompt` của API transcription; bỏ qua lượt STT không có chữ Latin để bot hỏi
lại thay vì đưa chữ Hán vào LLM; và thử Deepgram `nova-3` trên cùng bộ câu để so số lượt nghe sai.

**Lỗi 2 — `gpt-4.1-mini` tự thêm thông tin ngoài tài liệu (nguyên nhân: LLM/prompt).** Câu 12 về
mất thẻ sinh viên trả lời đúng mọi chi tiết của tài liệu rồi thêm "Bạn nhớ mang theo giấy tờ tùy
thân khi làm thủ tục nhé". `knowledge/faq.md` không có ý này. Đây là lần thứ hai thấy đúng câu
đó: ở CP4 (cấu hình `VAD_STOP_SECS=0.6`) model này cũng thêm câu y hệt. Câu nghe hợp lý nên người
dùng không nhận ra là bịa. Quy tắc 3 trong prompt đã cấm "bịa thông tin", nhưng model coi đây là
lời khuyên chứ không phải thông tin. Cách sửa: chạy cấu hình chốt `LLM_MODEL=gpt-4.1` (các phiên
CP4 với model này chưa thấy lỗi), và thêm vào prompt một quy tắc rõ ràng: không thêm lời khuyên,
giấy tờ hay bước nào mà kết quả tool không nhắc đến. Cần chạy lại bộ câu với `gpt-4.1` để xác nhận.

**Lỗi 3 — tìm kiếm từ khoá lệch với cách nói (nguyên nhân: retrieval).** Câu "muốn ra trường thì
phải đủ những gì" không tìm thấy offline vì "ra" nằm trong danh sách stopword, cụm "ra trường" bị
mất. Các từ còn lại ("muốn", "trường", "phải", "đủ") xuất hiện ở nhiều mục nên trọng số IDF thấp,
điểm chỉ 0.17. Câu ngoài phạm vi "kết quả trận bóng đá" khớp cụm "kết quả" của mục bảo lưu kết quả
học tập với điểm 0.29. Qua giọng nói, hai câu này lại đúng (câu 13 trả lời đúng, câu 21 từ chối),
có thể vì LLM viết lại câu truy vấn khi gọi tool. Transcript không ghi câu truy vấn nên chưa xác
nhận được. Ngược lại, câu "Bị học bao nhiêu bị đuổi học?" sau phần thử im lặng bị từ chối, dù mục
cảnh báo học vụ có nói về buộc thôi học: tài liệu dùng chữ "buộc thôi học", không có chữ "đuổi
học". Đề xuất: thêm cách nói "đủ điều kiện ra trường" và "bị đuổi học" vào heading tương ứng, bỏ
"ra" khỏi stopword, ghi câu truy vấn của tool vào transcript để dễ phân tích, và về lâu dài dùng
embedding retrieval (Bài A trong `docs/advanced/`) để xử lý từ đồng nghĩa.
