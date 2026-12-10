# Protocol ứng viên Gold mới — đề xuất v0.1, ngày 11/12/2026

Phạm vi `N2_STEP56_LOCAL_METADATA_AND_PROTOCOL`. Đây là hồ sơ chuẩn bị, không thay guideline đóng băng, Gold gốc, RC02 hoặc schema runtime. Các nguồn và hash kế thừa nằm trong `STEP56_INPUT_RECEIPTS.json`: guideline review N2 §14 trên Pipeline `5ab9527`, taxonomy Clause/Risk và TDD §18. Guideline Data một nhãn là tài liệu lịch sử, không ghi đè chính sách OI-10 hiện hành.

## 1. Nguồn được dùng và đơn vị tính

Gói hiện tại chỉ dùng lại 88 vignette giả do dự án tạo ở bước 4. Đây là tình huống ngắn để thảo luận, không phải hợp đồng đã ký, clause thật hoặc nguồn luật. `GOLD_CANDIDATE_INDEX.csv` nối case với câu hỏi rule và căn cứ đề xuất. POS/HN/MF/EX là ý định soạn ca, chưa phải nhãn Gold.

Một collection chứa 88 case, được gom vào một root family bảo thủ. Hai vai trò, nhiều nhãn hoặc nhiều bản phái sinh không làm tăng số hợp đồng độc lập. Quyền hiện có chỉ bao gồm chuẩn bị metadata và protocol cục bộ. Chưa được dùng collection này để chạy model, làm Gold hoặc công bố.

Hợp đồng thật chỉ được tiếp nhận khi có receipt thực đúng phạm vi và người kiểm quyền/ẩn danh độc lập theo `INTAKE_REQUIREMENTS.md`. Chưa đủ quyền thì `BLOCKED_RIGHTS`, không annotation hoặc model. Không suy quyền từ việc tải miễn phí, đã nằm trong Git hoặc có mẫu đồng ý chưa ký. Bản thật và giấy phép có định danh phải ở vùng hạn chế theo cơ chế hiện hữu; Git chỉ giữ metadata được phép.

## 2. Đọc toàn văn, tách clause và giữ phiên bản

Khi có nguồn được phép, người gán đọc toàn văn hợp đồng, phụ lục và nội quy/thỏa ước/quy chế liên quan trước khi tách semantic clause. Một Điều không mặc nhiên là một clause. Heading, phần hành chính và PII không trở thành clause Gold. Không viết lại câu để hợp nhãn. Nếu phải lặp ngữ cảnh khi tách, ghi rõ và không coi phần lặp là span exact.

Không có toàn văn thì ghi `LIMITED_CONTEXT`; không kết luận về toàn hợp đồng. Giữ source bytes, phiên bản canonical text và SHA-256 bất biến trong một vòng. Khi đổi normalization, redaction hoặc text, tạo revision dẫn xuất mới, giữ parent/family và xác định lại span trên revision đó. Không chuyển offsets cũ sang text mới hoặc sửa Gold cũ để khớp dự đoán model.

## 3. Clause, role, basis và Risk

Clause giữ 12 nhãn hiện có, data taxonomy `clause_taxonomy_v03`; `v05` là revision chính sách prompt/validator riêng. Mặc định một nhãn, tối đa ba nhãn có chủ đề độc lập, không trùng. Nhãn đầu theo chủ đề thực chất chính; nếu hòa, chọn chủ đề xuất hiện trước. `OTHER` luôn đứng một mình. Clause không nhận role và không suy Risk từ Clause. Các ranh giới topic dùng chính sách kế thừa ở guideline §14; không tự đóng C6.

Risk giữ 21 nhãn `risk_taxonomy_v01` và rubric `severity_v01`. Điều phối viên ghim cùng một role đã định trước (`EMPLOYEE` hoặc `EMPLOYER`) cho A/B trên cùng task; người gán không tự đổi role. Khi role hoặc primary clause chưa xác định, task chưa được giao. Không tự nhân mọi case thành mọi tổ hợp role × basis × label. Mỗi đơn vị clause/role có một basis: `LEGAL_VIOLATION`, `UNFAVORABLE` hoặc `AMBIGUOUS`, và chỉ gán 1–3 Risk labels khi đã xác định có Risk; không có Risk hoặc thiếu căn cứ thì không ép một nhãn. Nếu nhiều basis cùng đủ điều kiện, ưu tiên LEGAL_VIOLATION → UNFAVORABLE → AMBIGUOUS. Thứ tự này không thay việc xác minh facts, không biến nghi vấn vi phạm chưa đủ bằng chứng thành basis được chốt. Kiểm `allowed_role_basis` theo từng dòng ma trận; ô “-” không hợp lệ. Severity chỉ tra xuôi từ bảng, không suy ngược để chọn basis.

`LEGAL_VIOLATION` cần luật áp dụng và facts đủ. `UNFAVORABLE` cần không trái luật nhưng bất lợi đáng kể cho role đã định trước, có so sánh quyền/lợi ích và facts đủ; không hạ vi phạm đã đủ căn cứ thành bất lợi đơn thuần. `AMBIGUOUS` mô tả sự mơ hồ trong nội dung thực tế, không thay cho việc người gán thiếu facts. Khi cần nhiều clause, ghi primary clause và related context, không gán Risk cho heading. Các nhãn ứng viên ở index chỉ là gợi ý chọn ca, không là đáp án hay bộ lọc Risk.

## 4. Trạng thái review

| Loại tình huống | Cách xử lý |
|---|---|
| Potential positive | Ghi giả thuyết, facts và citation cần kiểm; chưa thành Gold positive. |
| Hard negative | Nêu tình tiết phân biệt với vi phạm gần giống; chưa kết luận không Risk khi còn thiếu facts. |
| Exception | Ghi điều/khoản ngoại lệ và điều kiện kích hoạt; thiếu điều kiện thì giữ chờ. |
| Missing facts | Ghi `INSUFFICIENT_BASIS` và facts thiếu; không gán `NO_RISK` hoặc dùng `AMBIGUOUS` để thay thế. |
| Out of scope | Ghi `OUT_OF_SCOPE`, lý do và nhánh cần chuyển; không ép vào `OTHER`. |
| Không thấy Risk trong phạm vi đã đọc | Chỉ ghi `NO_RISK_WITHIN_REVIEWED_SCOPE` khi phạm vi và facts đã được kiểm; không gán Risk label. |
| Không đề cập một điều khoản | Ghi `NOT_MENTIONED_UNASSESSED`; không mặc nhiên là không Risk hoặc vi phạm. Phát hiện thiếu điều khoản nằm ngoài scope hiện tại. |

Các tên trên là trạng thái workflow sidecar, không phải nhãn mới của sản phẩm. Role/basis/label trong index hiện để trống nghĩa là chưa gán, khác với “không Risk”. Những ô chưa kiểm không được tự đổi thành 0 hoặc N/A.

## 5. Căn cứ, facts và thời điểm

Quyết định `SUPPORTED` phải có citation đã xác nhận, nối citation ID, source version, content hash, locator điều/khoản/điểm, URL/byte hash nguồn và ngày sự kiện. Trạng thái hoãn/thiếu bằng chứng giữ INSUFFICIENT_EVIDENCE: confirmed_citation_ids=[]; ghi lý do và bằng chứng/facts thiếu, không bịa citation để đủ cột. Candidate citations và `applicable_law_ref` chỉ là đầu mối cần review, không được ghi thành confirmed citations. Severity của kết quả thiếu bằng chứng là null; chưa có kết luận không đồng nghĩa NO_RISK. Quy tắc này là protocol sidecar, không sửa enum/runtime. Đọc đủ nội dung, ngoại lệ và chuyển tiếp; heading hoặc một đoạn trích không đủ. Registry, ma trận và provenance ở bước 3–4 là điểm bắt đầu; metadata M và candidate DRAFT chưa phải xác nhận pháp lý.

VBHN không có ngày hiệu lực chung thay luật thành phần. Không chọn luật chỉ theo ngày ban hành mới nhất, áp bản tương lai vào sự kiện trước hiệu lực, hoặc suy một deadline thành sự kiện vận hành đã xảy ra. Thiếu ngày, vùng, nghề, nhóm đối tượng, lịch sử hợp đồng hay thỏa ước thì ghi thiếu và chờ. Giữ các gap đã nêu, gồm Điều 29 khoản 3–4 và hướng dẫn NĐ145; không tự lấp. BR011/BR015 giữ HOLD, NĐ293 ngoài runtime.

## 6. Evidence spans và liên điều khoản

Chỉ điền span khi có exact substring trong canonical text đã ghim hash. Mỗi source revision có `canonical_text_ref` (locator giải được tới một chuỗi text cụ thể), `canonical_text_sha256` và chính sách normalization. Quyết định phải có `primary_clause_id`, `related_clause_refs`, `evidence_bundle_ref` và `evidence_bundle_sha256`. Clause ID định danh một occurrence cụ thể trong source revision, không chỉ chủ đề hoặc câu trùng văn bản; evidence bundle bất biến nối mỗi clause ID với canonical hash và span. Không có anchor thì chưa gán span exact. Offset là Unicode code point, 0-based, khoảng `[start,end)` với end exclusive; không dùng UTF-8 bytes, UTF-16 code units hoặc số trang PDF.

Nếu có nhiều đoạn tách rời, dùng mảng span riêng. Related clause/context nằm ở `context_offsets`; không ghép thành quote giả liền mạch. Lưu quote ở nơi được phép và kiểm `text[start:end] == quote`. Với nguồn thật, không đưa quote vào Git nếu phạm vi quyền không cho phép.

Chỉ ghi `EXACT` khi đoạn nguồn thực sự khớp và đã được kiểm. `CONTEXT`, nguồn tái dựng hoặc phần lặp ngữ cảnh giữ exact span là null; không chấm thành Gold exact. Index hiện tại ghim `canonical_text_locator` tới trường JSON `scenario` của từng case và SHA-256 của đúng chuỗi JSON-decoded đó, encode UTF-8, không normalize thêm. Hash này định danh vignette, không phải toàn hợp đồng hoặc bản view mù. Primary clause còn trống, related clause refs rỗng vì chưa segmentation/annotation. Với index hiện tại, `evidence_offsets=[]` nghĩa là chưa có span được gán, không phải xác nhận nguồn không có bằng chứng. Không tự điền `[0,len(scenario)]` để tăng coverage.

## 7. Hai người độc lập và phân xử

`REVIEWER_ROLES.json` đề xuất hai người thực A/B khác nhau và người phân xử phù hợp chuyên môn khác A/B. Người kiểm quyền/PII của nguồn thật độc lập với người xử lý nguồn. Mọi slot hiện `UNASSIGNED`; chưa giao việc hoặc ghi chữ ký cho Nhật, Tú hay Đức Anh. Không liên hệ ai trong lượt này.

A/B nhận cùng source hash, protocol, taxonomy và facts. Khi thực sự được giao annotation, cần tạo view mù, không chứa POS/HN/expected behavior, nhãn ứng viên hoặc quyết định ban đầu của người kia. Hiện chưa tạo view hoặc gửi dữ liệu. Khi tạo view được phép sau này, lưu `blind_view_sha256`, `view_to_source_mapping_ref` và `view_to_source_mapping_sha256`; mapping nối từng đoạn ký tự của view với đúng canonical revision/span gốc, giữ bản nguồn bất biến. Không dùng offsets trên view đã xóa gợi ý làm offsets nguồn nếu chưa kiểm mapping. Nếu không ánh xạ exact được thì giữ CONTEXT/chưa xác minh, không tính Gold exact. Không dùng tên case có hậu tố POS/HN/MF/EX trong view mù; phải dùng mã ngẫu nhiên ổn định và giữ bảng nối riêng. Đồng thời loại trường `case_kind`, hướng dẫn “reviewer”, tên rule và câu gợi đáp án khỏi view; nếu không thể tách khỏi tình huống mà không viết lại facts thì đánh dấu ca không phù hợp để đo agreement mù.

Trước khi gán, điều phối viên lập task theo schema `ANNOTATION_TASKS.csv`, ghim task ID, primary clause/role, cùng canonical hash và input revision cho A/B. File task hiện chỉ có header; không phát sinh phân công hay tự nhân 88 case thành hai vai trò. A/B nộp riêng qua hai kênh có giới hạn truy cập, không ghi trực tiếp vào cùng CSV hoặc thư mục kết quả người kia đọc được. Mỗi bên chỉ thấy input được cấp và bản nộp của mình; họ không được xem label candidates, case kind hoặc đáp án ban đầu của bên kia. Điều phối viên khóa cả hai bản ban đầu bằng decision ID, hash và thời điểm rồi mới hợp nhất; mọi sửa sau khóa là record revision mới, giữ nguyên bản đầu. Chưa tạo kênh, phân quyền hoặc gửi lời mời trong lượt này.

`ANNOTATOR_DECISIONS.csv` là schema của ledger hợp nhất do điều phối viên giữ, không phải nơi nộp chung của A/B. Record có người/ngày/round, `annotation_task_id`, các hash/anchor nguồn và view, taxonomy, role/basis/labels/outcome/evidence_status, confirmed citations, span/context, facts thiếu và rationale. Quyết định phân xử tạo record mới, tham chiếu `initial_decision_a_id` và `initial_decision_b_id`, cùng hash hai bản khóa; không ghi đè câu trả lời độc lập. Hiện ledger chỉ có header vì chưa có quyết định. Không tạo placeholder đã ký hoặc dùng AI thay người gán/phân xử.

Giữ các bất đồng về segmentation, Clause, role, basis, Risk, citation, hiệu lực, ngoại lệ, span và facts. Không ghi đè quyết định ban đầu. Phân xử phải có người, ngày, bằng chứng, lý do và kết quả. Chưa đủ căn cứ thì `DEFERRED_INSUFFICIENT_EVIDENCE`, giữ `PROVISIONAL`. Hai người đồng ý chưa tự đóng X25/C6 hoặc thay thẩm định pháp lý. Chưa có nhãn thì không tính agreement/accuracy; khi được giao đánh giá, kế thừa quy mô gán đôi và ngưỡng BRD, không tự hạ tiêu chí.

## 8. Support và điều kiện xét Gold sau này

`ANNOTATION_SUPPORT.csv` đếm case–rule–risk intent links theo 21 nhãn × 5 case kinds × split chưa phân. Một case có thể liên kết nhiều nhãn; không cộng thành số case, hợp đồng hoặc family độc lập. Ô không có intent case ghi 0 trong gói này. Support Gold hiện hữu vẫn `UNKNOWN` vì không đọc lại. `new_confirmed_gold=0` vì chưa có decision/adjudication, không phải 0 Gold toàn project. Hợp đồng thật mới là 0; không lấy 78 role-tuples lịch sử làm support hiện hành.

Muốn xét Gold sau này cần: quyền đúng scope, kiểm riêng tư thực, facts và luật đúng phiên bản, A/B/phân xử có người thật, nguồn/span nguyên vẹn, family/split được xác nhận và quyết định tích hợp cùng ủy quyền riêng. Checksum PASS, nhãn PROVISIONAL hoặc review AI không thay các điều kiện đó. Bước 5–6 không thực hiện promotion hay experiment.

Giữ 16 HOLD_RUNTIME; 2 ATVSLĐ HOLD_REPRODUCIBILITY/STOP; BR011/015 citation HOLD; C5 INCOMPLETE_FIRST_ATTEMPT; C6 OPEN độc lập C5; X25 pending; NĐ293 excluded. Không mở T1/T2, không D3/model/scorer, không push/merge. Một đầu việc thử lại 3 lần chưa giải quyết thì dừng và hỏi người dùng. Bước 7–9 chưa thực hiện.
