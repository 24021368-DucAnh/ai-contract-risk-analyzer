# N2 · Bổ sung sau đối soát ngày 16/12/2026

**PROVISIONAL/AI-assisted · chỉ phục vụ review.** Dùng cùng [báo cáo WP2](https://github.com/24021368-DucAnh/ai-contract-risk-analyzer/blob/b35185044a5fb4900591d6155de3767abef8ea94/docs/N2_WP2_REVIEW_20261216.md). Số liệu phân xử vẫn là 33 nội bộ, 50 có điều kiện và 17 HOLD. Cả 16 HOLD_RUNTIME thuộc nhóm 50. Không có quyết định phát hành.

## Hiệu chỉnh vị trí PDF ngày 17/12

Dùng [bảng tra đã kiểm](verified_pages_20261217.json) cho hai mục sau. Bảng này chỉ bổ sung vị trí cho đúng mã nguồn và hash văn bản, giữ nguyên dữ liệu và biên nhận ngày 11/12.

| Mục | Mã nguồn | Trang PDF tính từ 1 | Phần dẫn chiếu cần xem cùng |
| --- | --- | --- | --- |
| COND_08 | BLLD2019:art111:cl3 | 44 | Điều 112 khoản 1, tiêu đề ở trang 44 |
| COND_07 | BLLD2019:art29:cl4 | **12–13** | Điều 99, tiêu đề ở trang 40 |

Phiếu cũ của COND_07 ghi trang 12. Phần cuối chứa dẫn chiếu Điều 99 nằm ở trang 13. Khi trích xuất cần ghép hai trang sau khi loại đúng tiêu đề Công báo. Không thay đổi câu chữ hoặc hash nội dung. Chạy `python -m scripts.n2_source_pages` từ thư mục gốc Data có PyMuPDF để đối chiếu. Kết quả chỉ xác nhận vị trí, chưa xác nhận điều kiện theo vai trò hoặc quyền mở HOLD.

## Định vị nguồn

[Hồ sơ Quốc hội trên Cổng Chính phủ](https://vanban.chinhphu.vn/?docid=218008&pageid=27160) và [PDF](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/4/nq28phattrienvanhoa.pdf) có cùng tệp đã ghim trong E13. Trang 1 có Điều 2 khoản 1. Trang 8 có Điều 13 khoản 1 và 2. Đọc thêm khoản 3 vì khoản 2 dẫn ngoại lệ. Không tự động áp dụng khoản 2.

[NQ28.csv](NQ28.csv) có ba mã cần xác minh và một dòng CONTEXT_ONLY. Số trang từ 1, vị trí từ 0 đến trước điểm cuối trên chữ PyMuPDF sau khi gộp khoảng trắng. SHA-256 tính trên đoạn UTF-8 đã bỏ khoảng trắng hai đầu. Không chỉ ra hiệu lực hiện hành.

Cộng 20 vị trí PDF đã ghi ở E13, hiện 23/23 mã có vị trí tra. Cả 23 vẫn thiếu mã trực tiếp trong Dev191. Không mở thêm bất kỳ cặp nào. Trong 162 lượt offline có 42 lượt thiếu mã, 36 lượt chưa có danh sách tham chiếu, 84 lượt chỉ đủ mã để kiểm tiếp. Ưu tiên COND_08 (10 lượt thiếu mã), COND_07 (8 lượt) và COND_01 (đối chiếu NQ28).

## Dữ liệu và nghiệm thu

96 hợp đồng giả toàn văn và 114 văn cảnh ngắn có cùng nguồn AI. Kết quả kiểm 708 cặp toàn văn giống nhau ở ngưỡng Jaccard 0,80 chỉ tính trong bộ 96. Khi thêm 114 văn cảnh, 17.385 cặp mới không chạm ngưỡng cảnh báo của phép kiểm riêng. Giữ chung họ và chưa dùng làm Gold độc lập. 130 trang OCR chỉ được rà chọn lọc. Trong 75 trang đợt cuối có 59 đoạn chính khác ảnh và 16 đoạn khớp, chưa nghiệm thu toàn trang.

[Phiếu trống](risk_receipt_template.csv) dành cho một ca khi có phép chạy. Giữ cùng case_id cho hai vai trò và hai chế độ Graph. Lưu tệp dự đoán, dữ liệu cá nhân và biên nhận chi tiết ở nơi nội bộ. Báo rỗng hoặc lỗi nếu có, không bỏ dòng hay tự suy kết quả.

C5 toàn D1 thiếu log lần đầu, C6 và X25 mở. Giữ hai ATVSLĐ STOP, BR011/015 HOLD, NĐ293 ngoài runtime, T1/T2 đóng, Gold và RC02 nguyên trạng.
