# Tra cứu 21 nhóm rủi ro

PROVISIONAL/AI-assisted. Chỉ mục trỏ tới toàn văn giả lập. Mở documents.json để xem khoảng ký tự và mã băm. Các dòng cùng mã câu hỏi có thể dùng chung ngữ cảnh. Mục ATVSLĐ giữ STOP.

## N2COV-001 · CONTRACT_TERM_TYPE

Dữ kiện cần đối chiếu gồm ngày giao kết/bắt đầu/kết thúc; loại hợp đồng; lịch sử gia hạn/ký lại; nhóm đối tượng.

Xác minh ngoại lệ và điều kiện ký tiếp theo đúng đối tượng/thời điểm; không suy từ thời hạn đơn lẻ.

Căn cứ ứng viên gồm BLLD2019:art20, BLLD2019:art22, BLLD2019:art33.

- N2P0-A01 · Đối chiếu loại/thời hạn và ký tiếp hợp đồng
  [SYN18-0001](../n2_review21_20261213/pairs/SYN18-0001.txt) · [SYN18-0002](../n2_review21_20261213/pairs/SYN18-0002.txt)
- N2P0-A03 · Phụ lục và sửa đổi hợp đồng có vượt phạm vi/thỏa thuận?
  [CTX12-0003](../n2_review21_20261213/pairs/CTX12-0003.txt)

## N2COV-002 · PROBATION

Dữ kiện cần đối chiếu gồm công việc/trình độ; thời gian thử việc; lương công việc/lương thử việc; lịch sử thử việc; loại thỏa thuận.

Xác minh mức thời gian theo công việc, trường hợp không áp dụng và quyền chấm dứt; các khoản đã có không chứng minh đủ mọi ngoại lệ.

Căn cứ ứng viên gồm L02.24, L02.25, L02.26, L02.27.

- Q-N2COV-002 · Thử việc có lặp lại cho cùng công việc hoặc sai nhóm thời hạn, mức lương không?
  [SYN54-0001](../n2_syn_expansion_20261213/generated/documents/SYN54-0001.txt) · [SYN54-0002](../n2_syn_expansion_20261213/generated/documents/SYN54-0002.txt) · [SYN54-0003](../n2_syn_expansion_20261213/generated/documents/SYN54-0003.txt) · [SYN54-0004](../n2_syn_expansion_20261213/generated/documents/SYN54-0004.txt) · [SYN54-0005](../n2_syn_expansion_20261213/generated/documents/SYN54-0005.txt) · [SYN54-0006](../n2_syn_expansion_20261213/generated/documents/SYN54-0006.txt)

## N2COV-003 · WAGE_AMOUNT_COMPONENTS

Dữ kiện cần đối chiếu gồm thành phần lương; gross/net; kỳ tính; giờ và ngày làm thực tế; căn cứ đóng/thuế; vai trò; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Tách khoản trả và căn cứ đóng/thuế; ngày áp dụng riêng cần nguồn; không suy tất cả khoản phụ cấp cùng cách tính. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm BLLD2019:art100, BLLD2019:art90, BLLD2019:art91, BLLD2019:art92, BLLD2019:art93, BLLD2019:art99.

**HOLD_RUNTIME_ND293_EXCLUDED**

- N2P0-D01 · Thành phần lương, thang bảng và lương tối thiểu là các tầng khác nhau
  [SYN18-0003](../n2_review21_20261213/pairs/SYN18-0003.txt) · [SYN18-0004](../n2_review21_20261213/pairs/SYN18-0004.txt)
- N2P0-D02 · Ngừng việc và qua trung gian phải phân biệt nguyên nhân/trách nhiệm
  [CTX12-0001](../n2_review21_20261213/pairs/CTX12-0001.txt)

## N2COV-004 · BONUS_BENEFITS

Dữ kiện cần đối chiếu gồm cam kết hợp đồng; quy chế thưởng/công khai; điều kiện hưởng; khoản cố định hay tùy nghi; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Nhờ reviewer phân biệt quyền lợi đã cam kết với thưởng tùy điều kiện; không dùng một từ “thưởng” làm kết luận. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm BLLD2019:art103, BLLD2019:art104.

- N2P0-D03 · Nâng lương, thưởng và phúc lợi xét nguồn cam kết/quy chế
  [SYN18-0005](../n2_review21_20261213/pairs/SYN18-0005.txt) · [SYN18-0006](../n2_review21_20261213/pairs/SYN18-0006.txt)

## N2COV-005 · PAYMENT_TIMING_METHOD

Dữ kiện cần đối chiếu gồm kỳ trả lương; hình thức trả; thời điểm trả; điều kiện trì hoãn; phí/người nhận; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Xác minh trường hợp/chuyển tiếp/điều kiện trả chậm thay vì kết luận từ lịch trả đơn lẻ. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm L02.94, L02.95, L02.96, L02.97.

- Q-N2COV-005 · Người nhận, kỳ hạn, phí tài khoản và lý do trả chậm được xác định thế nào?
  [SYN54-0007](../n2_syn_expansion_20261213/generated/documents/SYN54-0007.txt) · [SYN54-0008](../n2_syn_expansion_20261213/generated/documents/SYN54-0008.txt) · [SYN54-0009](../n2_syn_expansion_20261213/generated/documents/SYN54-0009.txt) · [SYN54-0010](../n2_syn_expansion_20261213/generated/documents/SYN54-0010.txt) · [SYN54-0011](../n2_syn_expansion_20261213/generated/documents/SYN54-0011.txt) · [SYN54-0012](../n2_syn_expansion_20261213/generated/documents/SYN54-0012.txt)

## N2COV-006 · WORKING_HOURS_OVERTIME

Dữ kiện cần đối chiếu gồm giờ/ngày/tuần; giờ thực tế; làm đêm; sự đồng ý; ngành/nhóm đối tượng; thời điểm; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Xác minh giới hạn/ngoại lệ theo đối tượng và hoàn cảnh; phân biệt giờ bình thường với làm thêm. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm L02.98, BLLD2019:art105, BLLD2019:art106, BLLD2019:art107, BLLD2019:art108.

- N2P0-C01 · Giờ bình thường, ban đêm và làm thêm cần tính riêng
  [SYN18-0007](../n2_review21_20261213/pairs/SYN18-0007.txt) · [SYN18-0008](../n2_review21_20261213/pairs/SYN18-0008.txt)
- N2P0-C02 · Làm thêm trong trường hợp đặc biệt có giới hạn bảo vệ
  [CTX12-0010](../n2_review21_20261213/pairs/CTX12-0010.txt)

## N2COV-007 · REST_AND_LEAVE

Dữ kiện cần đối chiếu gồm lịch làm; nghỉ giữa ca/tuần/lễ/phép; thâm niên; nhóm công việc; thỏa thuận và thời điểm; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Xác minh điều kiện từng loại nghỉ và thanh toán; không coi citation Điều21 hay mappingLEAVE là đủ căn cứ. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm BLLD2019:art109, BLLD2019:art110, BLLD2019:art111, BLLD2019:art112, BLLD2019:art113, BLLD2019:art114, BLLD2019:art115, BLLD2019:art116.

- N2P0-C03 · Nghỉ trong giờ, chuyển ca và hằng tuần là ba nghĩa vụ
  [SYN12-0005](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0005.txt) · [SYN12-0006](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0006.txt) · [SYN12-0007](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0007.txt) · [SYN12-0008](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0008.txt)
- N2P0-C04 · Ngày lễ và phép năm phụ thuộc đối tượng/thâm niên/cách tính
  [CTX12-0011](../n2_review21_20261213/pairs/CTX12-0011.txt)
- N2P0-C05 · Nghỉ việc riêng, không lương và công việc đặc biệt cần phân loại
  [CTX12-0012](../n2_review21_20261213/pairs/CTX12-0012.txt)

## N2COV-008 · SOCIAL_INSURANCE

Dữ kiện cần đối chiếu gồm đối tượng tham gia; thời hạn/loại hợp đồng; nhiều hợp đồng; quốc tịch/hưu; tiền lương đóng; thời điểm.

BHXH/BHYT/BHTN là các nhánh riêng; không suy có BHXH là đủ hai nhánh còn lại; các số văn bản gợi ý chưa được coi đã xác minh.

Căn cứ ứng viên gồm L14.2, L14.31, L14.33, L14.34, L17.6, L17.7, L19.31, L19.32, L35.43, L35.44.

- Q-N2COV-008 · Đối tượng, căn cứ và trách nhiệm đóng từng loại bảo hiểm có bị gom thành khoản trả bằng tiền không?
  [SYN54-0013](../n2_syn_expansion_20261213/generated/documents/SYN54-0013.txt) · [SYN54-0014](../n2_syn_expansion_20261213/generated/documents/SYN54-0014.txt) · [SYN54-0015](../n2_syn_expansion_20261213/generated/documents/SYN54-0015.txt) · [SYN54-0016](../n2_syn_expansion_20261213/generated/documents/SYN54-0016.txt) · [SYN54-0017](../n2_syn_expansion_20261213/generated/documents/SYN54-0017.txt) · [SYN54-0018](../n2_syn_expansion_20261213/generated/documents/SYN54-0018.txt)

## N2COV-009 · OSH_OBLIGATION

Dữ kiện cần đối chiếu gồm nghề/công việc; PPE/khám sức khỏe; phí ban đầu/phí thay thế; nhiều nghĩa vụ cùng câu; sự kiện tai nạn.

Không suy cấp ban đầu miễn phí giải quyết mọi nghĩa vụ PPE khác; hai ca model ATVSLĐ đang STOP/HOLD.

Căn cứ ứng viên gồm L21.7, L21.21, L21.23.

**HOLD_REPRODUCIBILITY_ATVSLD, HOLD_REPRODUCIBILITY_ATVSLD**

- Q-N2COV-009 · Chi phí khám sức khỏe và trang cấp bảo hộ được phân bổ cho ai theo công việc?
  [SYN54-0019](../n2_syn_expansion_20261213/generated/documents/SYN54-0019.txt) · [SYN54-0020](../n2_syn_expansion_20261213/generated/documents/SYN54-0020.txt) · [SYN54-0021](../n2_syn_expansion_20261213/generated/documents/SYN54-0021.txt) · [SYN54-0022](../n2_syn_expansion_20261213/generated/documents/SYN54-0022.txt) · [SYN54-0023](../n2_syn_expansion_20261213/generated/documents/SYN54-0023.txt) · [SYN54-0024](../n2_syn_expansion_20261213/generated/documents/SYN54-0024.txt)

## N2COV-010 · UNILATERAL_CHANGE

Dữ kiện cần đối chiếu gồm loại thay đổi; hợp đồng/ngữ cảnh toàn văn; lý do; thời gian; thỏa thuận; thông báo; giới hạn công việc; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Đổi tạm thời và sửa hợp đồng cần phân biệt; BR011 có ngữ cảnh giới hạn nên chưa chốt từ đoạn riêng. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm L02.29, L02.33, BLLD2019:art22, BLLD2019:art28, BLLD2019:art29:cl1, BLLD2019:art29:cl2, BLLD2019:art30, BLLD2019:art31, BLLD2019:art32, BLLD2019:art33, BLLD2019:art34.

**HOLD_RUNTIME_CITATION_BR011**

- N2P0-A03 · Phụ lục và sửa đổi hợp đồng có vượt phạm vi/thỏa thuận?
  Tham chiếu chéo. Ví dụ toàn văn nằm ở nhãn chính của câu hỏi này.
- N2P0-A04 · Điều chuyển tạm thời khác sửa đổi lâu dài; không tự phân xử BR011
  [SYN12-0001](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0001.txt) · [SYN12-0002](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0002.txt) · [SYN12-0003](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0003.txt) · [SYN12-0004](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0004.txt)
- N2P0-A05 · Thực hiện/tạm hoãn và nhận lại khác chấm dứt
  [CTX12-0004](../n2_review21_20261213/pairs/CTX12-0004.txt)

## N2COV-011 · PENALTY_DEDUCTION_DAMAGES

Dữ kiện cần đối chiếu gồm loại khoản thu; hành vi; thiệt hại/lỗi; tài sản; mức/giới hạn khấu trừ; hoàn cảnh; chấm dứt hay kỷ luật.

Tách phạt kỷ luật, khấu trừ, bồi thường và nghĩa vụ khi chấm dứt; giữ các bất đồng tỷ lệ và16WP2 ở HOLD.

Căn cứ ứng viên gồm L02.102, L02.127, L02.129, L02.130, BLLD2019:art62.

- N2P0-E02 · Cam kết đào tạo/hoàn trả cần chi phí và thỏa thuận thật, khác phạt tiền
  Tham chiếu chéo. Ví dụ toàn văn nằm ở nhãn chính của câu hỏi này.
- N2SUP-F01 · Việc trừ lương khi mất thẻ có phân biệt phạt tiền với bồi thường thiệt hại thực tế không?
  [SYN18-0009](../n2_review21_20261213/pairs/SYN18-0009.txt) · [SYN18-0010](../n2_review21_20261213/pairs/SYN18-0010.txt)

## N2COV-012 · DISCIPLINE_OBLIGATION

Dữ kiện cần đối chiếu gồm nội quy; tiêu chí đánh giá; hành vi; trình tự; thời hiệu; hình thức xử lý; nhóm được bảo vệ; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Căn cứ và thủ tục tách biệt; có Điều125cl3 không bao hết sa thải; nguồn chỉ là heading124 không được dùng riêng. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm L02.124, L02.125, L02.127, BLLD2019:art118, BLLD2019:art119, BLLD2019:art120, BLLD2019:art121, BLLD2019:art122, BLLD2019:art123, BLLD2019:art128.

- N2P0-E03 · Nội quy, đăng ký, hồ sơ và hiệu lực phải tách khỏi câu hợp đồng
  [CTX12-0008](../n2_review21_20261213/pairs/CTX12-0008.txt)
- N2P0-E04 · Kỷ luật cần lỗi, thủ tục, thời hiệu và thời gian không được xử lý
  [SYN18-0011](../n2_review21_20261213/pairs/SYN18-0011.txt) · [SYN18-0012](../n2_review21_20261213/pairs/SYN18-0012.txt)
- N2P0-E05 · Tạm đình chỉ công việc khác hình thức kỷ luật
  [CTX12-0009](../n2_review21_20261213/pairs/CTX12-0009.txt)

## N2COV-013 · POST_EMPLOYMENT_RESTRICTION

Dữ kiện cần đối chiếu gồm loại hạn chế; công việc/quyền truy cập; phạm vi/thời gian/địa bàn; bù đắp; IP/NDA; hoàn cảnh.

Không coi mọi NDA/non-compete tự động vô hiệu hoặc hợp lệ; nhận định theo vụ việc không thành quy tắc chung.

Căn cứ ứng viên gồm L02.5, L02.21, L13.4, L36.117, L36.123.

- Q-N2COV-013 · Phạm vi bảo mật có bị mở rộng thành cấm làm việc sau khi nghỉ không?
  [SYN54-0025](../n2_syn_expansion_20261213/generated/documents/SYN54-0025.txt) · [SYN54-0026](../n2_syn_expansion_20261213/generated/documents/SYN54-0026.txt) · [SYN54-0027](../n2_syn_expansion_20261213/generated/documents/SYN54-0027.txt) · [SYN54-0028](../n2_syn_expansion_20261213/generated/documents/SYN54-0028.txt) · [SYN54-0029](../n2_syn_expansion_20261213/generated/documents/SYN54-0029.txt) · [SYN54-0030](../n2_syn_expansion_20261213/generated/documents/SYN54-0030.txt)

## N2COV-014 · DEPOSIT_DOCUMENT_HELD

Dữ kiện cần đối chiếu gồm bản chính/bản sao; bên giữ; quyền nhận lại; tiền/giấy tờ; lý do và điều kiện.

Phân biệt hành vi giữ bản chính/đặt bảo đảm với tình huống giấy tờ khác; nguồn gợi ý không tự quyết định basis.

Căn cứ ứng viên gồm L02.17.

- Q-N2COV-014 · Việc đối chiếu có chuyển thành giữ bản chính hoặc yêu cầu bảo đảm bằng tài sản không?
  [SYN54-0031](../n2_syn_expansion_20261213/generated/documents/SYN54-0031.txt) · [SYN54-0032](../n2_syn_expansion_20261213/generated/documents/SYN54-0032.txt) · [SYN54-0033](../n2_syn_expansion_20261213/generated/documents/SYN54-0033.txt) · [SYN54-0034](../n2_syn_expansion_20261213/generated/documents/SYN54-0034.txt) · [SYN54-0035](../n2_syn_expansion_20261213/generated/documents/SYN54-0035.txt) · [SYN54-0036](../n2_syn_expansion_20261213/generated/documents/SYN54-0036.txt)

## N2COV-015 · DISCRIMINATION_PROTECTED_GROUPS

Dữ kiện cần đối chiếu gồm điều kiện tuyển dụng/làm việc; nhóm bảo vệ; nghề/yêu cầu hợp pháp; thời điểm; căn cứ xử lý dữ liệu nhạy cảm.

Chỉ thu facts cần thiết có căn cứ; không suy tình trạng cá nhân; cần xét điều kiện nghề và bảo vệ cụ thể.

Căn cứ ứng viên gồm L02.3, L02.5, L02.8, L02.137, L02.138.

- Q-N2COV-015 · Điều kiện khác biệt xuất phát từ yêu cầu cụ thể của nghề hay đặc điểm được bảo vệ?
  [SYN54-0037](../n2_syn_expansion_20261213/generated/documents/SYN54-0037.txt) · [SYN54-0038](../n2_syn_expansion_20261213/generated/documents/SYN54-0038.txt) · [SYN54-0039](../n2_syn_expansion_20261213/generated/documents/SYN54-0039.txt) · [SYN54-0040](../n2_syn_expansion_20261213/generated/documents/SYN54-0040.txt) · [SYN54-0041](../n2_syn_expansion_20261213/generated/documents/SYN54-0041.txt) · [SYN54-0042](../n2_syn_expansion_20261213/generated/documents/SYN54-0042.txt)

## N2COV-016 · TRAINING_COMMITMENT

Dữ kiện cần đối chiếu gồm loại đào tạo/học nghề; thỏa thuận; chi phí thực tế/chứng từ; nguồn tiền; thời gian cam kết; lý do chấm dứt.

Tách khoản hoàn trả chi phí với khoản phạt; không giả định có chi phí/chứng từ hoặc đủ điều kiện thực tế.

Căn cứ ứng viên gồm BLLD2019:art61, BLLD2019:art62.

- N2P0-E01 · Học nghề/tập nghề do NSDLĐ tuyển khác đào tạo nghề bằng kinh phí
  [CTX12-0007](../n2_review21_20261213/pairs/CTX12-0007.txt)
- N2P0-E02 · Cam kết đào tạo/hoàn trả cần chi phí và thỏa thuận thật, khác phạt tiền
  [SYN12-0009](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0009.txt) · [SYN12-0010](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0010.txt) · [SYN12-0011](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0011.txt) · [SYN12-0012](../n2_synthetic_fulltext_20261211/generated/documents/SYN12-0012.txt)

## N2COV-017 · TERMINATION_GROUNDS_NOTICE

Dữ kiện cần đối chiếu gồm bên chấm dứt; căn cứ thực tế; loại hợp đồng; thông báo; tình trạng bảo vệ; toàn bộ danh mục và thời điểm.

Tách35/36, trường hợp cấm/không báo trước và sửa/hủy thông báo; BR015 không đủ để chọn một điểm36.1.

Căn cứ ứng viên gồm L02.36, L02.37, L02.39, BLLD2019:art28, BLLD2019:art30, BLLD2019:art31, BLLD2019:art32, BLLD2019:art34, BLLD2019:art37, BLLD2019:art38, BLLD2019:art39, BLLD2019:art42, BLLD2019:art43, BLLD2019:art44, BLLD2019:art45.

**HOLD_RUNTIME_CITATION_BR015**

- N2P0-A05 · Thực hiện/tạm hoãn và nhận lại khác chấm dứt
  Tham chiếu chéo. Ví dụ toàn văn nằm ở nhãn chính của câu hỏi này.
- N2P0-B01 · Tách căn cứ, nhóm được bảo vệ, báo trước và rút thông báo
  [SYN18-0013](../n2_review21_20261213/pairs/SYN18-0013.txt) · [SYN18-0014](../n2_review21_20261213/pairs/SYN18-0014.txt)
- N2P0-B02 · Thay đổi cơ cấu/công nghệ hoặc kinh tế không đồng nhất kỷ luật
  [CTX12-0005](../n2_review21_20261213/pairs/CTX12-0005.txt)
- N2P0-B03 · Chuyển quyền sở hữu/sáp nhập cần trách nhiệm tiếp nối
  [CTX12-0006](../n2_review21_20261213/pairs/CTX12-0006.txt)
- N2P0-B04 · Thông báo chấm dứt và quyết toán là các nghĩa vụ riêng
  Tham chiếu chéo. Ví dụ toàn văn nằm ở nhãn chính của câu hỏi này.

## N2COV-018 · TERMINATION_SETTLEMENT

Dữ kiện cần đối chiếu gồm thời gian làm/đóngBHTN; lý do chấm dứt; lương tính; hạn thanh toán; phép/giấy tờ; chứng từ; thỏa ước lao động tập thể và nội quy/quy chế áp dụng (nếu có; chưa có thì UNKNOWN).

Phân biệt loại trợ cấp/khoảng thời gian và nghĩa vụ bàn giao; không suy thời gian tham gia bảo hiểm từ hợp đồng. Cần đối chiếu thỏa ước/quy chế áp dụng khi có; thiếu tài liệu/facts không được suy NO_RISK.

Căn cứ ứng viên gồm L02.46, L02.47, L02.48, BLLD2019:art45.

- N2P0-B04 · Thông báo chấm dứt và quyết toán là các nghĩa vụ riêng
  [SYN18-0015](../n2_review21_20261213/pairs/SYN18-0015.txt) · [SYN18-0016](../n2_review21_20261213/pairs/SYN18-0016.txt)

## N2COV-019 · WAIVER_RIGHTS_DISPUTE

Dữ kiện cần đối chiếu gồm quyền bị hạn chế; chủ thể; diễn đàn giải quyết; phạm vi; toàn văn; thời điểm.

Tách thỏa thuận giải quyết với từ bỏ quyền; thẩm quyền/thủ tục phải có nguồn theo thời điểm, không áp tòa cũ máy móc.

Căn cứ ứng viên gồm L02.5, L02.49, L02.50, L02.51, L02.187, L02.188, L36.117, L36.123.

- Q-N2COV-019 · Quy trình phản ánh nội bộ có loại bỏ quyền yêu cầu giải quyết tranh chấp không?
  [SYN54-0043](../n2_syn_expansion_20261213/generated/documents/SYN54-0043.txt) · [SYN54-0044](../n2_syn_expansion_20261213/generated/documents/SYN54-0044.txt) · [SYN54-0045](../n2_syn_expansion_20261213/generated/documents/SYN54-0045.txt) · [SYN54-0046](../n2_syn_expansion_20261213/generated/documents/SYN54-0046.txt) · [SYN54-0047](../n2_syn_expansion_20261213/generated/documents/SYN54-0047.txt) · [SYN54-0048](../n2_syn_expansion_20261213/generated/documents/SYN54-0048.txt)

## N2COV-020 · PERSONAL_DATA_PRIVACY

Dữ kiện cần đối chiếu gồm dữ liệu/mục đích; căn cứ xử lý; bên nhận; thời hạn; dữ liệu nhạy cảm; chuyển ngoài nước; quyền NLĐ.

Tách điều khoản hợp đồng với quyền dùng hợp đồng làm dữ liệu dự án; không suy có quyền/đồng ý.

Căn cứ ứng viên gồm L30.9, L30.19, L30.20, L30.25, L31.4, L36.38.

- Q-N2COV-020 · Việc thu thập, giám sát, chuyển và lưu dữ liệu có căn cứ cho từng mục đích không?
  [SYN54-0049](../n2_syn_expansion_20261213/generated/documents/SYN54-0049.txt) · [SYN54-0050](../n2_syn_expansion_20261213/generated/documents/SYN54-0050.txt) · [SYN54-0051](../n2_syn_expansion_20261213/generated/documents/SYN54-0051.txt) · [SYN54-0052](../n2_syn_expansion_20261213/generated/documents/SYN54-0052.txt) · [SYN54-0053](../n2_syn_expansion_20261213/generated/documents/SYN54-0053.txt) · [SYN54-0054](../n2_syn_expansion_20261213/generated/documents/SYN54-0054.txt)

## N2COV-021 · CONTRACT_FORM_RULES

Dữ kiện cần đối chiếu gồm hình thức/ký; chủ thể; bản giữ; nội quy/quy chế viện dẫn; ngày giao kết/kết nối; giá trị/chuyển đổi.

Giữ giới hạn không phát hiện mọi điều khoản bị thiếu; không suy thiếuID điện tử tự động vô hiệu khi chưa xét chuyển tiếp.

Căn cứ ứng viên gồm L02.14, BLLD2019:art118, BLLD2019:art119, BLLD2019:art120, BLLD2019:art121, BLLD2019:art18, BLLD2019:art19, BLLD2019:art23.

- N2P0-A02 · Thẩm quyền giao kết, nhiều hợp đồng và thời điểm hiệu lực
  [CTX12-0002](../n2_review21_20261213/pairs/CTX12-0002.txt)
- N2P0-E03 · Nội quy, đăng ký, hồ sơ và hiệu lực phải tách khỏi câu hợp đồng
  Tham chiếu chéo. Ví dụ toàn văn nằm ở nhãn chính của câu hỏi này.
- N2SUP-F02 · Hai bên có được giao và giữ bản hợp đồng theo hình thức đã chọn không?
  [SYN18-0017](../n2_review21_20261213/pairs/SYN18-0017.txt) · [SYN18-0018](../n2_review21_20261213/pairs/SYN18-0018.txt)
