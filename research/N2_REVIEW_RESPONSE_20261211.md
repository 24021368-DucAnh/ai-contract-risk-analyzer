# N2 xử lý review ngày 11/12/2026 — bản sửa cục bộ

Nhật đã review [Data #36, bản d19d8b6](https://github.com/24021368-DucAnh/ai-contract-risk-analyzer/pull/36#pullrequestreview-6292692609) và [Pipeline #50, bản 5ab9527](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/pull/50#pullrequestreview-6292692175). Chưa thấy phản hồi của Tú lúc kiểm tra. Các nhận xét này là review kỹ thuật của N1, chưa phải nghiệm thu pháp lý hay chữ ký C6/X25.

Đã sửa phần N2 tự xử lý:

- Thêm PyYAML 6.0.4 vào yêu cầu CI; chỉ miễn lỗi dòng trống cuối file cho nhóm TXT hợp đồng giả, giữ nguyên byte và hash của cả 12 văn bản.
- Sửa dấu phân cách nhãn Clause của N2COV-010/023 thành dấu chấm phẩy; bộ kiểm xác thực từng nhãn trong danh sách 12 nhãn. Test dùng cùng bộ nhãn hợp lệ để phân biệt đúng dấu phẩy và dấu chấm phẩy.
- Đổi metadata Điều 7 của nhóm G2 từ TARGET thành S07. Target thật vẫn là S05; không đổi nội dung, span hay 9 biến thể có kiểm soát.
- Cập nhật manifest, đích của 8 yêu cầu review và đích review trong trạng thái hiện hành. Giữ mã kiểm cũ dưới mục lịch sử; thêm kiểm tra phát hiện trạng thái trỏ nhầm manifest. Các receipt 41/54 test và manifest f06c/9312 là bằng chứng của bản trước sửa, không phải kết quả của bản mới.
- Pipeline bỏ PROGRESS.md khỏi allowlist/pin; fixture portable tính hash từ file vừa copy để lỗi checksum cũ không che lỗi metadata cần kiểm. Bộ kiểm thật vẫn giữ các pin code, corpus và prompt.

CHECK_POLICY ghi lại hash cũ/mới và review yêu cầu sửa hai ô CSV; các nguồn, annotation và quyết định đánh giá khác không đổi. Không biến kết quả test thành nhãn Gold hoặc xác nhận pháp lý.

Nhật đã báo kiểm hash, offset, 9 biến thể và parser của 12 bản trên d19d8b6; N2 không chạy lại phần đó. G3 **chưa dùng đánh giá Clause/Risk** vì parser gộp Phụ lục 1 vào Điều 13; phần parser thuộc N1. Placeholder cho 0 PII span nên batch này **không chứng minh masking**. Corpus 49 node vẫn DRAFT; tách khoản/điểm và nối dòng còn chờ, chưa đưa vào retrieval, label map hoặc edges.

Nhật đã xác nhận các sửa prompt, Graph, signoff và PPE của Pipeline trong phạm vi review N1. Không chạy lại 468 so sánh hay các bộ test cũ đã xong. Gitlink vẫn giữ nguyên, chưa tự tích hợp Data 34dea22.

Giữ nguyên: 16 HOLD_RUNTIME; 2 ATVSLĐ HOLD_REPRODUCIBILITY/STOP; BR011/BR015 citation HOLD; C5 INCOMPLETE_FIRST_ATTEMPT; C6 OPEN; X25 PENDING_INDEPENDENT_SIGNOFF; NĐ 293 ngoài runtime. Dữ liệu vẫn PROVISIONAL/AI-assisted. Không mở T1/T2, sửa Gold/RC02/main, chạy model/scorer/D3, push hoặc merge. Gói Điều 29 ở eda143c vẫn chỉ cục bộ, không đưa thêm khoảng 30 MB nguồn lên PR trong lượt này. Không đăng thêm bình luận lẻ.

Kiểm chứng cục bộ của lượt sửa này: 4 test mới cho Clause/đích manifest, 42 test batch hợp đồng bị ảnh hưởng và 4 test pin Pipeline đều PASS. Bộ kiểm coverage thực có 0 ERROR và 48 mục PENDING; verifier Pipeline PASS với 203 file. Git diff --check đạt. Đây là kiểm kỹ thuật cục bộ; CI trên GitHub vẫn là kết quả lỗi của bản đã đăng, chưa chạy lại vì chưa push. Không chạy lại bộ 54 test cũ hay nhận kết quả 224 test của Nhật làm kết quả N2.
