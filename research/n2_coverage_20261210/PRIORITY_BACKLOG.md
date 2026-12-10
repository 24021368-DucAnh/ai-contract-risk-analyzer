# Backlog ưu tiên từ ma trận21 Risk

26 dòng là26câu hỏi/rule cần review của21 nhãn, không phải26 nhãn hay26 Gold. Năm dòng riêng táchNĐ293,BR011,BR015 vàhai vai tròATVSLĐ. Mọi dòng còn chờ review; support Gold hiện hànhUNKNOWN, không phải0. Ưu tiên không là phần trăm hoàn thành.

P0: căn cứ taxonomy cần nhưng chưa có/không đủ hoặc caHOLD phải giữ. P1: selectedIDs đã có, chưa chứng minh đầy đủ rule/ngoại lệ/lineage. Không cóP2 để che khoảng thiếu của21 nhãn hiện hữu. Các đầu việc dưới đây là bước tiếp theo đề xuất, chưa thực hiệnTask3–9.

## P0 — ca có HOLD, chỉ theo dõi/chuẩn bị câu hỏi

- **N2COV-022 — WAGE_AMOUNT_COMPONENTS** (EMPLOYEE;EMPLOYER;MISSING;HOLD_RUNTIME_ND293_EXCLUDED): Chỉ ghi phần đã có ởreference192 và HOLD; không nạp NĐ293 hoặc tính lương vùng.
  Selector chưa có trongauthorizedDev: `ND293_2025:art3:cl1`. Đây không là kết luận luật không tồn tại.
  Khoảng nguồn ngoài: Nguồn thuếTNCN không có trong8 docID Dev; NĐ293 chỉ tham chiếu theo dòngHOLD riêng.
- **N2COV-023 — UNILATERAL_CHANGE** (EMPLOYEE;EMPLOYER;MISSING;HOLD_RUNTIME_CITATION_BR011): Giữ kết quả nguồn/context đã có; chờ Tú/N3 phân xử, không sửa Gold/citationruntime.
  Selector chưa có trongauthorizedDev: `BLLD2019:art29*;BLLD2019:art33*`. Đây không là kết luận luật không tồn tại.
- **N2COV-024 — TERMINATION_GROUNDS_NOTICE** (EMPLOYEE;EMPLOYER;PARTIAL;HOLD_RUNTIME_CITATION_BR015): Giữ enumeration/context proposal đã có; chờ phân xử, không cài citation hoặc đổi Gold.
  Selector chưa có trongauthorizedDev: `BLLD2019:art39*`. Đây không là kết luận luật không tồn tại.
- **N2COV-025 — OSH_OBLIGATION** (EMPLOYEE;PARTIAL;HOLD_REPRODUCIBILITY_ATVSLD): STOP: chỉ liên kết receipt lịch sử và giữ HOLD; không gọi model hoặc thử lại ca này.
- **N2COV-026 — OSH_OBLIGATION** (EMPLOYER;PARTIAL;HOLD_REPRODUCIBILITY_ATVSLD): STOP: chỉ liên kết receipt lịch sử và giữ HOLD; không gọi model hoặc thử lại ca này.

## P0 — khoảng thiếu căn cứ của nhãn hiện hữu

- **N2COV-001 — CONTRACT_TERM_TYPE** (EMPLOYEE;EMPLOYER;MISSING;GLOBAL_HOLDS_UNCHANGED): Lập danh sách khoản/điểm Điều20 cần đối chiếu; chưa chọn kết luận pháp lý.
  Selector chưa có trongauthorizedDev: `BLLD2019:art20*`. Đây không là kết luận luật không tồn tại.
- **N2COV-003 — WAGE_AMOUNT_COMPONENTS** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Tách căn cứ lương/thành phần đã có và thiếu; phần lương tối thiểu theo dõi ở dòng HOLD riêng.
  Khoảng nguồn ngoài: Nguồn thuếTNCN không có trong8 docID Dev; NĐ293 chỉ tham chiếu theo dòngHOLD riêng.
- **N2COV-004 — BONUS_BENEFITS** (EMPLOYEE;EMPLOYER;MISSING;GLOBAL_HOLDS_UNCHANGED): Ưu tiên nguồn Điều104 và danh sách facts cần đối chiếu.
  Selector chưa có trongauthorizedDev: `BLLD2019:art104*`. Đây không là kết luận luật không tồn tại.
- **N2COV-006 — WORKING_HOURS_OVERTIME** (EMPLOYEE;EMPLOYER;MISSING;GLOBAL_HOLDS_UNCHANGED): Đưa Điều105/107 vào backlog P0 và chỉ mục nguồn cần lấy ở bước 3–4.
  Selector chưa có trongauthorizedDev: `BLLD2019:art105*;BLLD2019:art107*`. Đây không là kết luận luật không tồn tại.
- **N2COV-007 — REST_AND_LEAVE** (EMPLOYEE;EMPLOYER;MISSING;GLOBAL_HOLDS_UNCHANGED): Tách các nhóm nghỉ trong backlog để người review chọn phạm vi P0.
  Selector chưa có trongauthorizedDev: `BLLD2019:art109*;BLLD2019:art110*;BLLD2019:art111*;BLLD2019:art112*;BLLD2019:art113*;BLLD2019:art114*;BLLD2019:art115*`. Đây không là kết luận luật không tồn tại.
- **N2COV-008 — SOCIAL_INSURANCE** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Ghi BHXH hiện có; lập các khoảng thiếu BHYT/BHTN/hướng dẫn và chế tài; chưa tính mức đóng.
  Khoảng nguồn ngoài: NguồnBHYT/BHTN và hướng dẫn tương ứng chưa có trong8 docID Dev; BHXH có selectedIDs.
- **N2COV-010 — UNILATERAL_CHANGE** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Dùng đề xuất nguồn Điều29 đã có; lập khoảng thiếu29/33 và facts; không audit lại nguồn cũ.
  Selector chưa có trongauthorizedDev: `BLLD2019:art29*;BLLD2019:art33*`. Đây không là kết luận luật không tồn tại.
- **N2COV-012 — DISCIPLINE_OBLIGATION** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Lập các khoảng thiếu118–123/128 và phần125 chưa trích; không gán thủ tục đã làm từ nội dung hợp đồng.
  Selector chưa có trongauthorizedDev: `BLLD2019:art118*;BLLD2019:art119*;BLLD2019:art120*;BLLD2019:art121*;BLLD2019:art122*;BLLD2019:art123*;BLLD2019:art128*`. Đây không là kết luận luật không tồn tại.
- **N2COV-013 — POST_EMPLOYMENT_RESTRICTION** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Tách câu hỏi bảo mật/IP/hạn chế sau việc và khoảng thiếu nguồn; chờ reviewer pháp lý.
  Selector chưa có trongauthorizedDev: `BLLD2019:art5*`. Đây không là kết luận luật không tồn tại.
  Khoảng nguồn ngoài: NguồnSHTT chưa có trong8 docID Dev; không suy từ BLDS/TT10 là đủ mọi nhánh.
- **N2COV-015 — DISCRIMINATION_PROTECTED_GROUPS** (EMPLOYEE;EMPLOYER;MISSING;GLOBAL_HOLDS_UNCHANGED): Ưu tiên nguồn5/8/137/138 liên quan scope đã chọn; không đẩy nhãn hiện hữu sang out-of-scope để che thiếu.
  Selector chưa có trongauthorizedDev: `BLLD2019:art8*;BLLD2019:art137*;BLLD2019:art138*`. Đây không là kết luận luật không tồn tại.
- **N2COV-016 — TRAINING_COMMITMENT** (EMPLOYEE;EMPLOYER;MISSING;GLOBAL_HOLDS_UNCHANGED): Lập khoảng thiếu61/62 và nguồn sửa đổi; mappingTRAINING hiện có không là đủ căn cứ.
  Selector chưa có trongauthorizedDev: `BLLD2019:art8*;BLLD2019:art61*;BLLD2019:art62*`. Đây không là kết luận luật không tồn tại.
- **N2COV-017 — TERMINATION_GROUNDS_NOTICE** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Nối nguồn đã có và đề xuất nguồn39; bổ sung backlog phần thiếu, giữ BR015 riêng ở HOLD.
  Selector chưa có trongauthorizedDev: `BLLD2019:art34*;BLLD2019:art37*;BLLD2019:art38*;BLLD2019:art39*`. Đây không là kết luận luật không tồn tại.
- **N2COV-019 — WAIVER_RIGHTS_DISPUTE** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Ghi khoảng thiếu5 và phần49 còn thiếu; không suy kết quả tranh chấp từ điều khoản duy nhất.
  Selector chưa có trongauthorizedDev: `BLLD2019:art5*`. Đây không là kết luận luật không tồn tại.
- **N2COV-020 — PERSONAL_DATA_PRIVACY** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Nối4 nodeBVDLCN và BLDS có sẵn, ghi phần hướng dẫn/điều kiện chưa có.
  Khoảng nguồn ngoài: NĐ356/2025 chưa có trong8 docID Dev;4 nodeBVDLCN không thay hướng dẫn.
- **N2COV-021 — CONTRACT_FORM_RULES** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Tách14 có sẵn khỏi118–121 và nguồn điện tử chưa có; không sửa scope BRD hay phát hiện omissions trong bước 1–2.
  Selector chưa có trongauthorizedDev: `BLLD2019:art118*;BLLD2019:art119*;BLLD2019:art120*;BLLD2019:art121*`. Đây không là kết luận luật không tồn tại.
  Khoảng nguồn ngoài: NĐ337/2025/chuyển tiếp điện tử chưa có trong8 docID Dev.

## P1 — citation đã trích chọn, còn phải kiểm điều kiện/ngoại lệ

- **N2COV-002 — PROBATION** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Nối quy tắc thử việc với citation đang có và ghi phần cần reviewer xác minh; không chạy lại ca lương thử việc đã đo.
- **N2COV-005 — PAYMENT_TIMING_METHOD** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Gắn citation có sẵn với câu hỏi điều kiện; không đo lại scorer hay model.
- **N2COV-009 — OSH_OBLIGATION** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Nối nguồn ATVSLĐ đã có và phần thiếu; tách hai ca HOLD_REPRODUCIBILITY bên dưới, không chạy lại.
- **N2COV-011 — PENALTY_DEDUCTION_DAMAGES** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Nối citation đã có vào từng tiểu mục cần phân xử; không sửa oracle/Gold hoặc chạy lại bridge.
- **N2COV-014 — DEPOSIT_DOCUMENT_HELD** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Nối Article17 có sẵn và ghi giới hạn tình huống; không làm lại audit/benchmark đã hoàn tất.
- **N2COV-018 — TERMINATION_SETTLEMENT** (EMPLOYEE;EMPLOYER;PARTIAL;GLOBAL_HOLDS_UNCHANGED): Gắn các citation46–48 với facts còn cần và nguồn hướng dẫn còn thiếu.

## Cách đọc và điều kiện dừng

Mỗi gói sau này phải chọn rule_id, nguồn/locator, facts và ngoại lệ từCSV. SOURCE_STATUS là trạng thái ID/scope, không là đánh giá nội dung pháp lý; không có dòngSOURCE_CHECKED/APPROVED. Thiếu facts giữ cần rà, không suyNO_RISK. Citation selector theo ranh giới thành phần: Điều 5 không khớp50/51, khoản 1 không khớp10. Heading124/130 được tách riêng, không dùng làm căn cứ nội dung độc lập.

Nhật/Tú review theo vai trò; X25/C6 cần xác nhận đúngscope/revision. Chưa đăng/gửi gói. Sau3 lần một đầu việc chưa giải quyết thì dừng/hỏi, không vòng4. Không chạy lại model/scorer/D3/T1/T2/audit hay test cũ.

- P0: 20 dòng.
- P1: 6 dòng.
