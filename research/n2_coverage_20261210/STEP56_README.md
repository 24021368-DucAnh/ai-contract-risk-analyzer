# Bước 5–6 — hồ sơ chuẩn bị ngày 11/12/2026

Đọc theo thứ tự: `SOURCE_RIGHTS_EVIDENCE.json` → `CONTRACT_SOURCE_REGISTER.csv` → `INTAKE_REQUIREMENTS.md` và `SOURCE_REUSE_DECISIONS.csv` → `FAMILY_REGISTRY.csv` và `SPLIT_PLAN.md` → `ANNOTATION_PROTOCOL.md` và `REVIEWER_ROLES.json` → `GOLD_CANDIDATE_INDEX.csv`, `ANNOTATOR_DECISIONS.csv`, `ANNOTATION_SUPPORT.csv` → `ANNOTATION_READINESS.json`.

`STEP56_INPUT_RECEIPTS.json` ghi pin/hash đầu vào. `STEP56_CHECK_RECEIPT.json` ghi phạm vi kiểm cấu trúc mới; `STEP56_TECHNICAL_REVIEW.md` ghi review và giới hạn khi có. Đây không phải bộ kiểm Task 7 hoặc bằng chứng nghiệm thu pháp lý.

Chỉ dùng lại 88 vignette giả do dự án tạo ở bước 4 để lập metadata review. Không tạo lại tình huống, không lấy hợp đồng thật/mẫu web hoặc đọc bộ khóa. Register có một collection, gom một root family bảo thủ; không phải 88 hợp đồng hoặc 22 family độc lập. Index có 88 case PROVISIONAL, role/basis/label trống, span chưa gán và 0 quyết định. Gói này có 0 Gold mới và 0 hợp đồng thật mới; support Gold hiện hữu vẫn UNKNOWN.

Quyền hiện có là ủy quyền của người dùng cho chuẩn bị metadata/protocol cục bộ, không phải giấy phép bên thứ ba hoặc quyền đưa vignette vào Gold/model. Quyền/phê duyệt ngoài phạm vi chưa kiểm thì giữ chờ; không khẳng định toàn project thiếu quyền.

Bước 5–6 hoàn tất phần chuẩn bị trong phạm vi đủ căn cứ. Annotation, phân xử, pháp lý và dataset release chưa thực hiện. Chưa chia Dev/test hoặc chứng minh không trùng T1/T2. Giữ mọi HOLD, Gold gốc, RC02, main và runtime. Chưa push, merge hoặc gửi ai. Bước 7–9 chưa được giao.

Sau review: `ANNOTATION_TASKS.csv` chỉ có schema, chưa phân công; index ghim thêm hash chuỗi scenario, chưa gán clause/span. Protocol quy định cùng role, ưu tiên basis, citation trống khi thiếu bằng chứng, anchor nguồn/view và hai kênh nộp tách biệt trước khi khóa/hợp nhất. Chưa tạo view mù hoặc kênh nộp thực tế.
