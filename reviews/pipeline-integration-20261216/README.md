# Bàn giao tích hợp Pipeline ngày 16/12/2026

Nhánh này chỉ chuyển bản ghép sang [Pipeline](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline). Không merge nhánh bàn giao này vào Data. [Data #38](https://github.com/24021368-DucAnh/ai-contract-risk-analyzer/pull/38) là PR riêng cho mã Data.

GitHub App không ghi được vào Pipeline. Tệp Git bundle tăng dần lưu 9 commit tích hợp mới và chỉ tham chiếu các commit công khai đã có của nhóm. Không chứa bộ hợp đồng, Gold, phiếu nội bộ hay khóa truy cập. Đã kiểm tra bằng cách nạp vào repo mới và xác minh bằng git fsck.

- HEAD Pipeline cần khôi phục là `4e93e66bfb5e54da48f1896158157a430b202d3f`.
- Git tree là `f4595835f0b4d21f243d9104547f2e96b24a6eee`.
- SHA-256 của Pipeline_Integration_20261216.bundle là `cc8a6487b3d18a5cc4919c6afb8b693d9c7a0bae57d4064f16ba8e9252fe47ec`.

## Nhận bản ghép

Dùng Git Bash trong thư mục mới. Đặt tệp bundle đã tải tại thư mục đó. Kiểm tra từng bước và dừng nếu có sai khác.

```bash
echo 'cc8a6487b3d18a5cc4919c6afb8b693d9c7a0bae57d4064f16ba8e9252fe47ec  Pipeline_Integration_20261216.bundle' | sha256sum -c -
git init pipeline-review
cd pipeline-review
git remote add origin https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline.git
git fetch --no-tags --no-recurse-submodules origin main refs/heads/backend/n4-w8-demo-readiness refs/pull/41/head refs/pull/46/head refs/pull/47/head refs/pull/48/head refs/pull/49/head refs/pull/50/head refs/pull/51/head
git bundle verify ../Pipeline_Integration_20261216.bundle
git fetch ../Pipeline_Integration_20261216.bundle refs/heads/integration/dec16:refs/heads/integration/dec16
git rev-parse integration/dec16
git rev-parse 'integration/dec16^{tree}'
git fsck --full --no-dangling
```

Sau khi đối chiếu đúng hai mã trên, maintainer có quyền ghi có thể chạy `git push origin refs/heads/integration/dec16:refs/heads/integration/dec16` rồi mở PR vào main trên Pipeline. Không force push. Không cần merge từng PR thành phần thêm lần nữa khi đánh giá bản ghép.

## Phạm vi

- #41 và #50 có xung đột Dev TF-IDF. M8 giữ OTHER, provider Dev bật thay thế có điều kiện. Giữ các dự đoán đã đủ ba nhãn.
- #46–49 bổ sung kiểm tra D1, D3, M10 và EV-07. Bản ghép kiểm tra gitlink hiện tại và từ chối chấm khi thiếu tài liệu dự đoán, thiếu hash, trùng chế độ hoặc sai phiên bản bộ chấm.
- #51 và nhánh N4 tại dc60aff cùng được giữ. Giải quyết xung đột nhật ký tuần 8, giữ script kiểm tra demo và tài liệu của N4.
- Data gitlink vẫn là 34dea228500229f6f2b1c1d536cfd140e0da2a69 theo EV-07. Cây data/ của Data #38 không đổi so với phiên bản này.

## Kiểm tra trên bản ghép

- Python 3.12 đạt 1.375 test, bỏ qua 1 mẫu PII ngoài D1, loại 4 test gọi mô hình. Ruff đạt.
- Frontend đạt 50 test, TypeScript và build thành công.
- Chạy smoke_demo_runtime.py bằng provider fake, một worker. EMPLOYEE và EMPLOYER cùng hoàn thành, xuất DOCX, 0 lỗi schema. Truy vấn kết quả cũ sau restart trả 410, script không tìm thấy chuỗi kiểm tra nhạy cảm trong DB.
- Kiểm tra 203 tệp, 191 nút và 71 cạnh đạt. Checklist Phụ lục D đạt 10, chờ xác nhận 5, lỗi 0.
- C5 toàn D1 chưa đủ log lần đầu. C6 và X25 còn mở. Giữ 16 HOLD_RUNTIME, không thay Gold, không mở T1/T2. Chưa xác nhận hiệu năng hay chi phí chạy mô hình thật trên bản ghép.
