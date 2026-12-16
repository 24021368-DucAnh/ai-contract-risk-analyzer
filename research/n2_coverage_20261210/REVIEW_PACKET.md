# Gói đề nghị review Data — chuẩn bị cục bộ ngày 11/12/2026

**READY_FOR_TECHNICAL_REVIEW chỉ là trạng thái hồ sơ. LEGAL_PENDING, MODEL_NOT_EVALUATED và mọi HOLD vẫn giữ.** Chưa gửi/đăng gói này, chưa có xác nhận con người cho nhánh Data mới. Baseline nội dung bước 1–6 là `6aef6d8`; các thay đổi bước 7–9 được ghim bằng `PACKET_MANIFEST.json`. Lấy SHA-256 của manifest và hash code/test trong `TECHNICAL_CHECK_RECEIPT.json` khi review; ghi cả commit đã xem và manifest hash vào quyết định.

## Đọc nhanh

1. `STATUS.json` và `INTEGRATION_GATES.csv`: trạng thái hiện hành, gate và người còn cần xác nhận. Các mục step34/step56 có mốc lịch sử riêng.
2. `REMOTE_REVIEW_SNAPSHOT.json`, `STACK_PIN_SNAPSHOT.json`, `INTEGRATION_PIN_MATRIX.csv`: PR50 vẫn mở/Ready/chưa merge; chỉ có N1 CHANGES_REQUESTED trên bản cũ, chưa có review lại head5ab9527 hoặc review Tú. Không xem xác nhận upstream/policy cũ là xác nhận Data mới.
3. `RISK_COVERAGE.csv`, `P0_CITATION_TRACE.csv`, `PACK_COVERAGE.json`: 26 câu hỏi ma trận/21 nhãn, 5 gói P0 có phần chưa đủ; không đồng nghĩa hỗ trợ đủ mọi nhãn.
4. Registry/provenance và rules: 48 nguồn, 49 node candidate DRAFT (47 điều mới trích + 2 khoản29 kế thừa), 22 câu hỏi và 88 vignette review. Nguồn M, hướng dẫn NĐ145, Điều29 khoản3–4 và các nhánh khác vẫn cần căn cứ.
5. `SOURCE_RIGHTS_EVIDENCE.json`, register, family/split, protocol/index/support: một collection/1 family, chưa chia dataset, 0 hợp đồng thật mới/0 Gold mới/0 quyết định. Quyền chỉ chuẩn bị metadata/protocol cục bộ; không cấp quyền annotation/model/Git publication cho nguồn thật.
6. Bộ kiểm mới và receipt: kiểm schema, ID/hash, phiên bản/hiệu lực, trace, family/split, quyền khai báo và chống promotion thiếu bằng chứng. Không import runner/loader sản phẩm, không kiểm lại nội dung pháp lý đã audit, không mở raw/Gold/T1/T2.

## Các mục đề nghị quyết định

`REVIEW_DECISIONS.csv` có tám yêu cầu PENDING, NOT_SENT_LOCAL_ONLY. Nhật `sosadsonar` xem Clause/retrieval và pin; Tú `AnhTuHoangPahm` xem Risk/citation; Đức Anh `24021368-DucAnh` xác nhận thực tế phần N2; các slot pháp lý độc lập, N4 và chủ nguồn chưa được gán người/Git login khi chưa có bằng chứng. Đây là đề nghị theo vai trò, không cam kết họ đã nhận việc hoặc ký.

Mỗi phản hồi sau này cần request ID, actual reviewer, commit và manifest SHA đã xem, scope, ngày và URL/receipt thật. Chỉ ghi ACCEPTED/CHANGES_REQUESTED theo phản hồi thật. Sửa target payload thì tạo snapshot mới và ghi rõ review nào còn áp dụng; không chuyển kết luận của snapshot cũ sang bản mới. Nhãn trong CSV không tự chứng minh quyền hoặc đóng gate. Review C6 có thể chốt riêng nếu đủ xác nhận cùng pin, không đợi C5; đóng OI10 vẫn cần C1–C6. X25 cần người phù hợp độc lập.

## Phần không làm lại và phần chưa làm

Phần giao Sang đã nhận qua Nhật, scorer/model lịch sử, 10 delta nguồn/context, sửa N1 ở7b3af3c và6GUIDES5ab9527 giữ nguyên. Không chạy99test/6GUIDES/scorer/D3 hoặc làm lại audit nguồn cũ để tạo số mới. Bộ kiểm mới chỉ kiểm gói nghiên cứu, không là phép đo sản phẩm. C5 subset0mixedOTHER/20raw first-attempt items không đóng toànD1; ATVSLĐ STOP và16WP2 HOLD_RUNTIME giữ nguyên. BR011/015 citation HOLD, C6 OPEN, X25 pending, NĐ293 ngoài runtime.

Người review không cần mở dữ liệu kín để đọc gói này. Nếu sau này có quyền nguồn thật hoặc family metadata, dùng cơ chế restricted hiện hữu; không gửi bản hợp đồng/PII lên PR. Không có thư hay comment sẵn được gửi trong bước này. Chỉ khi người dùng giao xuất bản mới chuẩn bị nội dung đăng đúng revision; hiện chưa push/merge/đổi trạng thái PR.
