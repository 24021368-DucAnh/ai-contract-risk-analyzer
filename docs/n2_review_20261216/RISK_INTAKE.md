# Đối chiếu biên nhận Risk ngày 17/12/2026

Đề xuất định dạng nội bộ để N2 nhận bằng chứng theo [yêu cầu tại #31](https://github.com/24021368-DucAnh/ai-contract-risk-analyzer/issues/31). Nhóm chưa chốt phiên bản chạy. Giữ nguyên [mẫu CSV ngày 16/12](risk_receipt_template.csv) và 16 cặp HOLD_RUNTIME.

## Một ca trong một thư mục ngoài Git

1. Dùng mã ca giả danh. Điền đủ bốn dòng EMPLOYEE và EMPLOYER, mỗi vai trò có Graph OFF và ON. Dùng chung mã ca, hai Git SHA đầy đủ, SHA-256 của manifest corpus và phiên bản prompt Risk. Ghi hash dạng hex chữ thường trên byte gốc.
2. Mỗi dòng tham chiếu hai tệp cùng thư mục. Ví dụ với EMPLOYEE và OFF, lưu đầu ra JSON trước khi chấm vào `EMPLOYEE_OFF.prediction.json`. Giữ nguyên nhãn, mã điều khoản và căn cứ trong tệp nội bộ. Điền SHA-256 vào `prediction_file_sha`. Trạng thái OK dành cho đầu ra có dự đoán, EMPTY cho kết quả rỗng, ERROR cho lỗi có bản ghi JSON. Nếu chưa chạy hoặc không còn đầu ra gốc, giữ NOT_RUN hoặc báo thiếu. Không tạo dự đoán thay thế.
3. Tệp `EMPLOYEE_OFF.receipt.json` chứa đối tượng JSON có cùng tên và giá trị các trường của dòng CSV, trừ `receipt_sha`. Có thể giữ thêm thông tin kiểm toán nội bộ. Tính SHA-256 của tệp biên nhận sau cùng và ghi vào `receipt_sha` trên CSV. Lặp lại với ba cấu hình còn lại.
4. Từ thư mục gốc Data, chạy `python scripts/n2_risk_receipts.py <đường-dẫn-CSV-nội-bộ>`. Công cụ chỉ đọc, không gọi API. Mã thoát 1 báo thiếu hoặc sai cấu trúc, phiên bản không đồng nhất hay hash lệch. Mã 0 chỉ xác nhận đối chiếu tệp và trả số dòng theo trạng thái, kể cả ERROR.

## Quyết định sau khi đối chiếu

N2 so bốn phiên bản với bản nhóm đã khóa, kiểm tra trạng thái khai báo so với đầu ra và nối nhãn với citation_id. N3 xác nhận điều kiện và căn cứ theo vai trò, ưu tiên COND_08 rồi COND_07. Công cụ không xác nhận nguồn phát hành, độ chính xác của mô hình hay tính áp dụng pháp lý. Không tự mở HOLD, T1/T2 hoặc đăng đầu ra và biên nhận chi tiết lên Git.
