# Hợp đồng giả lập bổ sung ngày 13/12/2026

**PROVISIONAL / AI-assisted.** Chỉ để đọc và so sánh tình huống cục bộ. Tác giả AI tự soạn toàn bộ lời văn từ yêu cầu phân nhóm, dùng mã giả cho các bên, cơ sở và chữ ký. Không lấy văn bản hay định danh từ hợp đồng thật. Mốc ký 01/01/2026 và các thời hạn là dữ kiện hư cấu, chưa xác định luật áp dụng. Chưa có người duyệt nội dung, căn cứ, quyền phát hành hay nhãn.

[SAMPLE_INDEX.csv](SAMPLE_INDEX.csv) ghi riêng 54 bản mới. Cộng 12 bản theo [chỉ mục cũ](../n2_synthetic_fulltext_20261211/SAMPLE_INDEX.csv) là 66 văn bản trong một họ soạn thảo bảo thủ, 0 hợp đồng thật độc lập. Không sửa hoặc kiểm lại 12 tệp cũ. Dùng chung family_id để tránh tách họ. Nhóm mới thay đổi nghề, quy trình, giờ, lương, vị trí điều khoản và thời hạn trên một khung chung. Không suy độ đa dạng thị trường từ số bản. Không dùng để chia tập, đo hiệu năng hay huấn luyện.

| Nhóm | Số cuối ID | Công việc | Vấn đề cần đọc |
|---|---|---|---|
| G4 | 0001–0006 | Kỹ sư âm thanh | Lịch sử thử việc |
| G5 | 0007–0012 | Điều phối tuyến | Người chịu phí chuyển lương |
| G6 | 0013–0018 | Biên mục | Hưu trí và nhiều hợp đồng |
| G7 | 0019–0024 | Hoàn thiện mộc | Cấp, đổi trang bị. STOP |
| G8 | 0025–0030 | Thử mẫu | Giữ bí mật và cấm hành nghề |
| G9 | 0031–0036 | Thủ kho | Bản chính và tiền bảo đảm |
| G10 | 0037–0042 | May mẫu | Tình trạng hôn nhân khi xét trưởng nhóm |
| G11 | 0043–0048 | Bán vé | Ký nhận và quyền yêu cầu giải quyết |
| G12 | 0049–0054 | Trưng bày | Ảnh thẻ và mục đích sử dụng |

Chín chủ đề là hiệu giữa risk_label của [ma trận](../n2_coverage_20261210/RISK_COVERAGE.csv) và hợp risk_labels của năm tệp quy tắc, không dựa vào source_status. Chỉ bổ sung tình huống, chưa tạo quy tắc hay lấp khoảng trống nguồn luật. Mỗi nhóm có BASE làm đối chiếu, POTENTIAL_RISK nêu dấu hiệu, EXCEPTION thay bối cảnh cần kiểm, MISSING_FACT để thiếu một dữ kiện đích, EDGE đặt tình huống giáp ranh và CONFLICT đặt hai mệnh đề mâu thuẫn trong cùng điều. Một số cặp đổi nhiều dữ kiện. BASE và EXCEPTION không bảo đảm an toàn. Không suy nhãn từ tên biến thể.

[Hồ sơ đọc](generated/review_intents.jsonl) ghi câu hỏi, dữ kiện thiếu chủ đích, các điều khoản và đoạn đối chiếu. Offset Unicode [start,end) từ 0, UTF-8 NFC LF, tính trên thân điều không gồm tiêu đề. base_focus thuộc bản nền. quote chỉ là neo kỹ thuật. Các thông tin khác chưa nêu như thỏa ước, nội quy, chứng từ và ngoại lệ vẫn chưa biết. Không trộn metadata vào văn bản đầu vào.

## Tái tạo và kiểm tra

Từ thư mục này, chạy bằng Python chuẩn.

```powershell
python -B build.py check
python -B validate.py
```

Để tạo bản mới, sao chép build.py, profiles.txt và scenarios.txt vào thư mục trống rồi chạy `python -B build.py build` ở đó. Chương trình từ chối ghi đè. Manifest dùng SHA-256 byte tệp xuất và SHA-256 nội dung nguồn UTF-8 đã chuẩn hóa xuống dòng và bỏ khoảng trắng hai đầu. validate.py cần các thư mục anh em để đối chiếu ma trận, năm gói và chỉ mục cũ.

Kết quả 13/12/2026, cả build, check và validate đều PASS. Mỗi bản có 13 điều, 4.145–4.350 ký tự. Đã đối chiếu 54 hash, vị trí thân điều, parent và 45 biến thể chỉ thay thân một điều. Kiểm tra mẫu định danh đơn giản không chứng nhận ẩn danh. Không xác minh tính đầy đủ pháp lý, độ độc lập hay trùng gần với tập kín.

Giữ STOP cho cả 6 bản ATVSLĐ, 2 HOLD_REPRODUCIBILITY và mọi HOLD_RUNTIME. Không thay BR011/BR015, C5/C6, X25 hoặc trạng thái NĐ 293. Không model, runtime, T1/T2, D3, Gold/RC02 hay phê duyệt. Chưa phân tập, chưa cho phép tích hợp.
