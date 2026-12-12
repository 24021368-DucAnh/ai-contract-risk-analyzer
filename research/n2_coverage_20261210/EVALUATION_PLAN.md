# Đề xuất đánh giá sau review — chưa chạy

Phạm vi: HĐLĐ tiếng Việt có text và 21 nhãn hiện hữu, chỉ xét nhánh đủ nguồn/facts. Không cam kết mọi hợp đồng/mọi rủi ro, OCR hay phát hiện thiếu điều khoản. Gói hiện có là nguồn công khai và vignette giả đã lộ cho phát triển; một family chưa split, không có Gold mới. Không thể dùng nó làm holdout độc lập hoặc báo precision/recall/F1 hiện hành.

## Câu hỏi và đơn vị

- Retrieval: citation Gold có nằm trong final top5 không, phân theo câu hỏi/nhãn và phiên bản? Dùng predicted Clause labels là đường chính; oracle labels chỉ chẩn đoán. Graph comparison chỉ được xét trong scope riêng, cùng final_k/input/cache hợp lệ, không bật hai bước hoặc mở lại OI09 Graph đã CLOSED.
- Risk: precision/recall/F1 theo `(clause,role,risk_label)`, từng nhãn có support, basis và loại tình huống. Không lấy M7 Clause làm Risk F1. Đếm nhãn nhiều vai trò riêng khi có annotation hợp lệ nhưng không tính thành hợp đồng/family độc lập.
- Citation M3a kế thừa BRD: tồn tại trong candidate/kho, đúng content/version và hiệu lực tại ngày phân tích (`analysis_date`). Ghi riêng đề xuất chẩn đoán khả năng áp dụng tại ngày sự kiện (`event_date`), facts/ngoại lệ/chuyển tiếp; không gộp hai chuỗi kết quả hoặc gọi kiểm event-date là M3a kế thừa. Thiếu ngày phân tích thì M3a chưa kiểm được; thiếu ngày sự kiện thì để UNKNOWN ở đánh giá sự kiện, không đoán bằng ngày phân tích. M3a đạt không tự chứng minh áp dụng đúng cho sự kiện hoặc tính hợp pháp của hợp đồng; metadata M và heading không là căn cứ nội dung hoàn chỉnh.
- Evidence: exact quote và code-point span trên canonical hash; context liên điều khoản và mapping view đúng nguồn. Thiếu facts phải được ghi chưa đủ căn cứ, không suy NO_RISK hoặc tự gán AMBIGUOUS thay thế.
- Giải thích/ngoại lệ: relevance và đúng role theo rubric có người thẩm định; chưa có gói chấm tay/hiệu chuẩn thì NOT_EVALUATED. Ca negative/exception/MF/OOS phải có kết quả phân xử phù hợp, không dùng ý định POS/HN làm đáp án.

## Căn chỉnh span và hai mốc thời gian

Theo đoạn cuối BRD8.3 tại pin5ab9527, khi predicted spans khác Gold, M2, M2b và M7 cùng dùng ghép tham lam một-một theo IoU ≥ 0.5. Gold không khớp là FN; prediction không khớp là FP. M1 giữ ngưỡng khớp IoU ≥ 0.80 riêng. Ghi phương pháp/tie-break, label support và protocol version cùng kết quả; không so trực tiếp với baseline đo trên chính các span tham chiếu. Không tính điểm mới trong lượt này.

Ghim riêng `analysis_date` và `event_date` cùng trạng thái biết/chưa biết. Dòng `EVENT_APPLICABILITY` trong bảng tiêu chí là đề xuất chẩn đoán riêng, không ngưỡng BRD mới và không thay M3a. Có thể kiểm M3a tại ngày phân tích nhưng vẫn thiếu căn cứ áp luật vào sự kiện quá khứ; cả hai kết luận phải giữ riêng, không đổi UNKNOWN thành SUPPORTED.

## Tiêu chí kế thừa và giới hạn so sánh

`EVALUATION_CRITERIA.csv` trích ngưỡng/đơn vị từ BRD8.3/TDD18 đã ghim trong `STEP789_INPUT_RECEIPTS.json`; không đặt/hạ ngưỡng mới. M2/M7/M3b có footnote BRD về đặt lại sau số đo Dev; M9 còn tạm. Nhóm phải xác nhận tiêu chí cho scope/revision mới trước chạy, không hiểu footnote ấy là quyền mở lại OI09 Graph một hop. M2b/M9/M10 là mở rộng/chẩn đoán khi có gói tương ứng. D3 không chạy lại. Không gắn điểm lịch sử, phương pháp khác hoặc weightedQA-F1 của nghiên cứu ngoài thành điểm của candidate này.

Khi có dữ liệu mới được phép: chọn family/ngành/layout/facts khác theo ô thiếu, giữ mọi phái sinh cùng family, chỉ đề xuất split sau quyền và xác nhận metadata không trùng. Không mở T1/T2 cũ để kiểm. Vignette hiện tại dùng thảo luận protocol, không tăng support hợp đồng thật. Báo per-label support, số hợp đồng/family thật, số nguồn synthetic, phân tầng và CI; không cộng 108 intentlinks thành88Gold hoặc108 hợp đồng. Nhãn dưới support>=5 phải báo riêng khi tính macro theo tiêu chí kế thừa; support thấp không là chứng minh không có lỗi.

## Thứ tự và điều kiện dừng

1. Hoàn tất quyết định nguồn/quyền/facts/pháp lý, A/B độc lập và phân xử, canonical/source hashes, family/split và scope. Hiện còn chờ, chưa tạo annotation assignment hoặc view mù.
2. Chọn chung Data/Pipeline/corpus/prompt/config/taxonomy/Graph/version pins và kiểm phần thực sự thay đổi theo quyết định nhóm. PR50 ởgitlink99f7e29,48/49 ở34dea22; không tự đồng bộ bằng kế hoạch này.
3. Nếu sau này muốn chạy model, phải lập đề xuất riêng có model/provider ID/revision/parameters, input được phép và hash, toàn bộ pins, số request nguyên cụ thể, retry/cost/stop budget và ủy quyền trước request đầu. Không suy quyền inference từ quyền review hoặc kiểm offline.
4. Lượt này **không đề xuất một lượt model có thể thực thi**: `RUN_AUTHORIZATION.json` ghi0request, model/input pin chưa chốt và STOP_BEFORE_FIRST_MODEL_REQUEST. Không đo lại D1, không mởT1/T2, không chạyD3, không thử lại ATVSLĐ STOP. Một đầu việc quá3 lần vẫn chưa giải quyết thì dừng và hỏi người dùng, không vòng4.

Kết quả hiện tại: chỉ có kiểm cấu trúc/provenance của gói mới; mọi chất lượng model, Gold và pháp lý vẫn chưa được nghiệm thu. Không báo tỷ lệ phần trăm Data Lead hoàn thành từ số bước chuẩn bị hoặc số test PASS.
