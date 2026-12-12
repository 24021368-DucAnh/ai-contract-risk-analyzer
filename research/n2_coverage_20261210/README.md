# N2 coverage preparation — bước 1–2

Đọc SCOPE.md trước, sau đó RISK_COVERAGE.csv và PRIORITY_BACKLOG.md. BASELINE_RECEIPTS.json ghi nguồn/hash và phần lịch sử kế thừa; evidence/CITATION_METADATA.json chỉ chứa ID/metadata luật công khai, không nội dung hợp đồng. STATUS.json phân biệt việc chuẩn bị xong với gate pháp lý/nghiệm thu còn mở.

CSV dùng UTF-8, comma, LF, một dòng/rule question; danh sách trong ô ngăn bằng dấu chấm phẩy. candidate_citation_selectors chỉ là selector cần đối chiếu; citation_ids chỉ gồm ID thực có trong authorizedDev191. default_runtime_citation_ids là giao vớidefault16, reference_only_citation_ids không được đưa vào runtime. allowed_role_basis là cột kiểm soát hiệu lực cặpvai trò–basis; basis là hợp các giá trị có ít nhất một vai trò hợp lệ trong dòng, không cho phép mọi tích tổ hợp; phải dùng allowed_role_basis. Heading được chỉ rõ riêng, không là căn cứ nội dung độc lập.

Tất cả26 dòng đang PENDING_HUMAN_LEGAL_REVIEW, Gold support hiện hànhUNKNOWN. Không row nào là rule đã ký, model acceptance hay hoàn tất một nhãn. Không tạo mới corpus hoặc annotation. Chủ ý chưa cóLEGAL_SOURCES/rulepacks/Gold mới: đó là bước 3 trở đi chưa được giao.

NhánhData riêng n2/law-coverage-20261210, base34dea22. Checkoutthưa docs/research để không mở bộ hợp đồng/T1/T2. Pipeline5ab9527 và main/Gold/RC02 giữ nguyên. Chưa push/merge.

## Tiếp tục bước3–4 đã được giao
Đoạn trên là trạng thái lịch sử bước1–2, được giữ để không viết lại bằng chứng. ĐọcSTEP34_README.md vàSTATUS.json cho trạng thái mới; candidate ởresearch không thay corpus được phép.

## Tiếp tục bước5–6,11/12/2026
Userđãgiaobước5–6; cácđoạnkhônglàmbước3–9ởtrên/SCOPElàtrạngtháilịchsử. ĐọcSTEP56_README vàSTATUSchoủyquyền/trạngtháimới; chưa cóannotation/Goldaccepted/runtime.

## Tiếp tục bước7–9, ngày11/12/2026
Đã được giao bộ kiểm mới và chuẩn bị hồ sơ review/điều kiện tích hợp. ĐọcSTEP789_README, REVIEW_PACKET vàSTATUS cho trạng thái mới; cácđoạnscope cũ cómốc riêng. Quyền/human/legal/model/runtime gates khôngđổi từ việc hoàn thành hồ sơ chuẩn bị.
