# Điều kiện tích hợp — chưa đủ điều kiện cài runtime

Trạng thái hiện hành: **READY_FOR_TECHNICAL_REVIEW / LEGAL_PENDING / MODEL_NOT_EVALUATED / HOLD_RUNTIME**. Chỉ phần chuẩn bị hồ sơ được hoàn tất. Không có quyết định merge, promote corpus/Gold hoặc bật tính năng. Các gate và owner-role ở `INTEGRATION_GATES.csv`; quyết định thật còn PENDING trong `REVIEW_DECISIONS.csv`.

## File/version cần thống nhất

`INTEGRATION_PIN_MATRIX.csv` và snapshot remote ngày11/12 giữ riêng: Data main34dea22; Data research baseline6aef6d8; PR50head5ab9527/gitlink99f7e29; PR48head740f692 vàPR49headdcb2753 cùnggitlink34dea22. PR50base0ac4652, PR49basePR48. Đây là metadata đã kiểm tại đúng head; chưa rebase, mô phỏng merge hoặc chọn thứ tự tích hợp cuối. Nội dung checker/docs mới được ghim bằng packet manifest và commit của gói review, không tự gọi baseline6aef làhead cuối của toàn nhánh.

Giữ default16, authorizedDev191/71edges DRAFT và reference192 ở Pipeline theo receipt ghim; không trộn49node source-candidate vào các bộ đó. Candidate49 vẫnDRAFT, empty weights/manual edges; trích toànĐiều chưa là addressing khoản/điểm, semantic retrieval mapping hoặc luật đã được duyệt. NĐ293 giữ ngoài runtime. Không sửa prompt/config/Graph/gitlink khi lập bảng này; OI09 Graph tối đa1hop giữCLOSED, hai bước mặc địnhtắt.

## Thứ tự đề nghị khi có phản hồi/ủy quyền tiếp

1. Nhật/N1 và Tú/N3 đọc đúng manifest/commit, ghi finding và scope. N2 xử lý phần thuộc mình với ca kiểm mới/đúng phần thay đổi; giữ snapshot và review cũ theo revision. Chưa gửi gói hoặc nhận review mới thì không điền ACCEPTED.
2. Thẩm định độc lập nguồn/phiên bản/điều kiện/ngoại lệ cho nhãn được tuyên bố hỗ trợ; xử lý nguồn M, hướng dẫnNĐ145,29cl3/4 và những nhánh còn thiếu, hoặc giữ unsupported/HOLD rõ. X25 không do AI hoặc N1 policy-signoff thay thế.
3. Với dữ liệu mới, có quyền thực, kiểm riêng tư độc lập, hai người gán và phân xử, canonicaltext/evidence, family/split và metadata khôngtrùng được phép xác nhận. Hiện0hợpđồngthật/0Gold, mọi assignment/decision vẫntrống. Một family synthetic không thành chứng nhận độc lập.
4. N1/N2/N4 chọn common Data gitlink và các pin cấu hình/corpus/EV07/stack PR. Khi revision đổi, lập delta rồi chỉ kiểm phần bị ảnh hưởng và CI đúnghead theo ủyquyền; không dùng receipt pin-overlayc78c7a0 lịch sử đểcài runtime. Không tựmerge/rebase/squash hayviết lại author.
5. C6 có thể xác nhận riêng khi đủ N1/N2/N3 đúng revision, không phụ thuộc đóngC5; OI10 chỉđóng khi đủC1–C6. C5 toànD1 cònthiếu rawfirstattempt; subset lịch sử khôngbùđủ và lượt mới khôngđược ngầm chạy.
6. Trước bất kỳ integration/evaluation/publish nào, có yêu cầu riêng cụthể về scope, pins, dữliệu, request/cost/stopbudget vàquyền tươngứng. Kếhoạch này khôngcấp quyền thực thi, khôngtự chuyểnmanifestAPPROVED hoặc bậtGraph/runtime khi chỉthấy testPASS.

## Các điểm giữ nguyên

16HOLD_RUNTIME;2ATVSLĐHOLD_REPRODUCIBILITY/STOP;BR011/BR015citationHOLD;C5INCOMPLETE_FIRST_ATTEMPT;C6OPEN;X25PENDING_INDEPENDENT_SIGNOFF;NĐ293excluded. Main,Goldgốc,RC02 nguyên. Khôngđọc/hashing/T1T2data, khôngD3/model/scorer, chưapush/merge/gửiai.

Không có lời khẳng định “đủ mọiHĐLĐ”, “toàn Data Lead hoàn tất” hoặc “merge-ready”. Hồ sơ này nêu chính xác điều kiện cònthiếu đểngười cóthẩmquyền quyếtđịnh.
