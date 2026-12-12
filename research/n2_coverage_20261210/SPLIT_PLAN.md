# Đề xuất family/split — chưa chia dataset

Một sourcecollection `N2SRC-P0-VIGNETTES-20261210` chứa88vignettes kế thừa từ bước4, gom mộtfamily `N2FAM-P0-AUTHORING-ROOT-20261210`.22rulegroups chỉ là strata để chọn review, không22nguồn hay22family độc lập. Không phát sinh hợp đồng mới. Tất cả giữ`UNASSIGNED_REVIEW_ONLY`; đây là trạng thái chưa phân, không tên datasetDev/test được chấp nhận. Không đặt bất kỳcase nào vàoT1/T2, prompt, few-shot hay model.

## Quy tắc áp dụng khi được phép tiếp tục

- MọiPOS/HN/MF/EX, sửa câu, dịch, injection, vai trò và annotationround phái sinh giữ cùngrootfamily. Cùngparent/template/near-duplicate tạo thành cùng nhóm liên thông; nếu phát hiện nối haifamily đã phân khác split thìHOLD cảhai, dừng dùng cho đánh giá cho tới quyết định mới; không chia lại để giữ con số đẹp.
- Source/familyID không là bằng chứng độc lập. Chuỗi tạo dữ liệu tương tự giữa22rulegroups là lý do gộp bảo thủ toànpacket. Không dùng cùngfamily vừa làm hướng dẫn/prompt vừa làmholdout.
- Đối chiếu bộ cũ chỉ qua metadata/xác nhận của người giữ được phép biết. `overlap_with_closed_sets=UNKNOWN`: chưa kiểmT1/T2, không suy không trùng từ việc văn bản vừa tạo. Không lập fingerprint/index của dữ liệu kín.
- Nguồn mới đủ quyền sau này cần đăng kýparent/rootfamily và quyền/facts trước đề xuất phânDev hoặcholdout mới. Tỷ lệ/seed/quy mô chưa chốt; không tự áp80/20 khi chỉ có mộtfamily. Mỗifamily tối đa mộtsplit, lock chỉ sau quyết định có người vàrevision, không lock cục bộ bằngscript.
- Chỉ có nguồnsynthetic chưa đủ đại diện cho hợp đồng thực tế. D3 và các tậpđã khóa không mở; protocol không cấp quyền thực nghiệm. Task7–9 chưa thực hiện.

## Cần người giữ nguồn/bộ cũ xác nhận khi có đợt mới

Receipt quyền cụ thể, kiểm riêng tư thực, quan hệfamily và phạmvi xác nhận không trùng phải có chứng cứ thật. Hiện không có xác nhận mới và không ghi tên ai là đã nhận việc.
