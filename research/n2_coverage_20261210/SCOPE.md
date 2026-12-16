# Phạm vi đề xuất và phần kế thừa — N2 bước 1–2

ScopeID: N2_COVERAGE_PREPARATION_20261210_TASKS_1_2. Đây là hồ sơ nghiên cứu/coverage, không là bộ quy tắc runtime hoặc nghiệm thu chức năng pháp lý. Người dùng đã giao thực hiện bước 1–2; chưa suy rằng nhóm đã duyệt scope sản phẩm mới.

## Phạm vi chuẩn bị

- Tiếp tục phạm vi BRD/SRS hiện hữu: HĐLĐ tiếng Việt PDF/DOCX có text, bản soạn/chưa ký theo phạm vi sản phẩm,12 Clause labels và21 Risk labels hữu hạn.
- Lập câu hỏi/rule cần thẩm định, nối citation đã có/thiếu với facts, ngoại lệ và bằng chứng. Có ID luật không có nghĩa đủ toàn bộ điều/rule. Clause-label tham khảo không là bộ lọc Risk.
- Phân biệt default16(APPROVED theo manifest), authorizedDev191(DRAFT) và reference192; metadata APPROVED không thay chữ ký pháp lý. Data main34dea22 khác gitlink99f7e29 của Pipeline; không tự đồng bộ.
- Phân biệt LEGAL_VIOLATION/UNFAVORABLE/AMBIGUOUS theo taxonomy; role/basis phải nằm trong tổ hợp hợp lệ, không suy ngược severity thành basis. Mọi nhãn trong ma trận còn chờ review.

## Không nằm trong đợt này

Không cam kết mọi hợp đồng/mọi rủi ro, không thêm OCR hoặc phát hiện thiếu điều khoản, không sửa taxonomy/severity/Gold/RC02, không lấy thêm hợp đồng, không làm bước 3–9. Nhánh đặc thù chưa hỗ trợ phải ghi rõ; căn cứ cần cho nhãn hiện hữu không được giấu bằng cách tự đổi nhãn thành ngoài phạm vi.

Không chạy model/scorer/D3, không mở T1/T2/raw/restricted, không audit nguồn hoặc chạy lại99test/6GUIDES. Không tạo chữ ký, push, đăng/gửi hoặc merge.

## Cần quyết định của nhóm

Nhật/N1 xem quan hệ Clause/retrieval/pin; Tú/N3 xem risk/citation/điều kiện vàBR011/BR015; người phù hợp thẩm định pháp lýX25; N1/N2/N3 xác nhận C6 trên cùng revision. Đây là lời đề nghị review, chưa là giao việc đã được nhận hoặc chữ ký. Phát biểu policy/kiêm nhiệmN2 ở guideline upstream giữ làm lịch sử, không thay chữ ký Đức Anh trên ứng viên.

## Giữ nguyên gate

16HOLD_RUNTIME;2ATVSLĐ HOLD_REPRODUCIBILITY;BR011/BR015citation runtimeHOLD;C5INCOMPLETE_FIRST_ATTEMPT;C6 OPEN;X25 chờ xác nhận độc lập. NĐ293 ngoài runtime; Graph hai bước không bật; main/Gold gốc/RC02 nguyên. C6 độc lập C5; đóngOI10 cầnC1–C6. Một đầu việc chạy lại3 lần chưa giải quyết thì dừng và hỏi người dùng.

## Bằng chứng đã có, không làm lại

Danh sách và hash ở BASELINE_RECEIPTS.json: phần giaoSang đã nhận quaNhật; savedD1scorer; source/context và10delta; C5 subset:0 mục mixed_OTHER trên20mục raw ởlần thửđầu của tậpcon; sửaN1 ở7b3af3c;6GUIDES ở5ab9527. M7≈0,6553 là Clause trên đầu vào lịch sử, không là RiskF1 hiện tại. C5 subset không đóngC5 toàn D1. SupportGold hiện hành chưa xác minh vẫnUNKNOWN, không ghi0 hoặc dùng mappingweight thay sốmẫu.

Các trạng thái PARTIAL/MISSING trong CSV chỉ nói về selectedIDs trong snapshot và giới hạn review, không phán nguồn tồn tại/không tồn tại ở ngoài snapshot. Các candidate selectors/nguồn ngoài là danh sách cần kiểm, không citation được cấp cho model.

## Facts, thỏa ước và đơn vị bằng chứng

Thỏa ước lao động tập thể, nội quy/quy chế áp dụng là facts cần đối chiếu ở các nhóm liên quan như lương, thưởng, giờ/nghỉ, điều chuyển, kỷ luật và thanh toán cuối. Gói này chưa thu thập facts hoặc tài liệu doanh nghiệp; không có thì UNKNOWN, không suy NO_RISK. Các facts trong CSV là danh mục cần biết, không phải dữ kiện đã xác nhận của một hợp đồng.

Hồ sơ Dev v04 lịch sử có78role tuples trên6nhãn: D1v04 có18trên4nhãn, D2 có60trên2nhãn. Metadata tổng hợp đã lưu được liên kết riêng; không mở Gold để đếm lại. D2 là bản phái sinh cùngfamilyD1, hai vai trò không là hai hợp đồng độc lập. Bằng chứng loại nhãn không là xác nhận case BR011/BR015; currentGold vẫnUNKNOWN. C5 lưu0mixed_OTHER/20raw first-attempt items của tập con, không phải0rủi ro hoặc tỷ lệ toànD1.
