# Bản dẫn xuất cấu trúc luật — chuẩn bị review ngày 11/12/2026

**PROVISIONAL / AI-assisted. Chỉ cục bộ; chưa đưa vào retrieval, runtime hoặc đánh giá model.**

Bản này xử lý phần chuẩn bị dữ liệu còn thiếu trong review N1: các mục luật đang ở cấp cả điều và còn ngắt dòng theo PDF. Đầu vào là đúng 49 bản ghi DRAFT đã có ở [Data PR #36, bản 8ff3087](https://github.com/24021368-DucAnh/ai-contract-risk-analyzer/pull/36). Không lấy thêm nguồn, trích PDF lại hay rà lại hiệu lực; không sửa các gói đang được Nhật/Tú review.

## Kết quả có thể dùng để review

Từ 49 đầu vào, tạo **255 đơn vị cấu trúc ứng viên**: 47 mục điều được giữ làm cha, 132 khoản tách theo số, 74 điểm tách theo chữ và 2 khoản Điều 29 kế thừa. Các mức có quan hệ cha–con và chứa nội dung lồng nhau: **không cộng thành 255 nguồn luật độc lập, không phải 255 điều mới, Gold hoặc số đo độ phủ pháp luật**.

- [Đầu vào cố định](INPUTS.json): revision, đường dẫn và SHA-256 của ba tệp nhỏ. Không sao chép PDF hoặc gói nguồn khoảng 30 MB.
- [Các đơn vị cấu trúc](generated/units.jsonl): mã citation ứng viên, phiên bản nguồn, điều/khoản cha, nội dung hiển thị, span Unicode `[start,end)`, hash và lịch sử nối dòng.
- [Hàng chờ review](generated/review_queue.jsonl): 111 bản ghi chờ, gồm 49 trạng thái pháp lý/hiệu lực, 48 cảnh báo diễn giải xuống dòng, 11 điều không đánh số khoản, 2 khoản kế thừa thiếu ngữ cảnh cả Điều 29 và 1 danh sách không đánh số cần xem riêng (có Điều 42 khoản 2). **Đây không phải 111 lỗi độc lập hoặc 111 đầu việc mới.**
- [Manifest](generated/manifest.json) và [biên nhận kỹ thuật](CHECK_RECEIPT.json): phạm vi, số lượng, hash và trạng thái giữ gate.

Ví dụ khi xem `BLLD2019:art20:cl2:ptc`, cần đọc cả đoạn dẫn khoản 2 qua `context_spans` và toàn bộ bản ghi nguồn. Không đọc riêng điểm c rồi suy kết luận về hợp đồng. Trường `parent_unit_id` nối đúng phiên bản; cùng citation ở các phiên bản khác nhau không được trộn.

## Cách hiểu dữ liệu

`raw_span` tính theo code point Unicode trong `content` của đúng `source_citation`/`source_version`, không phải offset byte hay offset trang PDF. `normalization_edits` tính tương đối từ đầu span. Mỗi lần thay chỉ đổi khoảng trắng/xuống dòng thành một dấu cách; giữ nguyên mọi chữ, chữ số và dấu câu. Nội dung nguồn và các span nguyên văn vẫn là căn cứ để đối chiếu. Nối dòng hiển thị **không quyết định ranh giới đoạn pháp lý**.

Giữ nguyên toàn bộ điều/khoản cha để kiểm không mất chữ. Nội dung cha bao gồm nội dung con nên có phần lặp theo cấu trúc. Các đơn vị đều `retrieval_eligible=false`; không ghép trực tiếp chúng vào corpus để tránh nhân đôi ngữ cảnh hoặc điểm truy hồi.

Khi số khoản/điểm bị nhảy, trùng, điểm không có khoản cha hoặc phần trích dẫn nhiều dòng gây mơ hồ, bộ tách giữ bản cha và đưa vào hàng chờ. Đoạn không đánh số sau điểm có cảnh báo riêng khi phát hiện được; cảnh báo là cơ chế bảo thủ, **không chứng minh mọi ranh giới đã được phân xử**. Hai khoản Điều 29 không có bản cả điều trong gói đầu vào nên không tự tạo cha, khoản 3–4 hoặc lấy gói Điều 29 cục bộ sang đây.

URL, PDF hash và danh sách trang đều kế thừa từ provenance của **mục nguồn**. Chúng không xác nhận trang riêng của từng khoản/điểm (`pdf_subunit_page_verified=false`). Ngày hiệu lực và ý nghĩa `null` được giữ kèm basis cũ, chưa phải xác minh hiệu lực hiện hành. Bản dẫn xuất không thêm `label_map`, trọng số, Graph edges, nhãn Risk hay kết luận pháp lý.

## Kiểm và tái lập

Từ gốc repo, dùng môi trường Python hiện có:

```powershell
python -B research/n2_corpus_granularity_20261211/tools/granularity.py
python -B -m pytest research/n2_corpus_granularity_20261211/tests -q
```

Lệnh đầu chỉ đọc: kiểm hash ba tệp nguồn cố định, INPUTS.json và tái dựng đúng ba tệp trong generated/. Sai nguồn, offset, nội dung, ngữ cảnh, gate của dữ liệu sinh ra hoặc tệp lạ bên trong generated/ sẽ báo lỗi. README, CHECK_RECEIPT và các tệp nằm ngoài generated/ không thuộc inventory dữ liệu được bộ kiểm xác nhận; receipt là bản ghi kết quả lúc chạy, không phải bằng chứng tự xác thực. Kết quả trả về có verification_boundary để chỉ rõ giới hạn này. Không cần chạy lại test/corpus audit/model của các gói cũ. Công cụ không gọi mạng hoặc model. `--write` chỉ tạo lần đầu và từ chối ghi đè bằng chứng đã có; thử nghiệm sửa dữ liệu trong test chỉ nằm ở thư mục tạm.

35 test mới đã đạt, gồm đối chứng chữ “đ”, khoản 1/10, ngữ cảnh dẫn, ranh giới nguồn, dòng trích dẫn, số điểm bị thiếu, danh sách không đánh số, số thụt đầu dòng, đuôi không đánh số và đầu ra bị sửa. Một review kỹ thuật AI độc lập đã phát hiện các thiếu sót; tác giả thêm 9 test thấy lỗi rồi sửa trong một lượt, không có vòng reviewer xác nhận lại bản sửa. Kết quả cuối cùng nằm trong receipt; test PASS chỉ xác nhận phép biến đổi có kiểm soát, không thay Nhật/Tú hoặc người thẩm định luật.

## Phần tiếp theo và giới hạn

N2 đã chuẩn bị phần cấu trúc; Nhật xem addressing/ngữ cảnh/khả năng dùng cho retrieval, Tú hoặc người thẩm định xem ranh giới và căn cứ pháp lý trên đúng revision. Sau khi có review mới quyết định citation nào được giữ, sửa hoặc loại; chỉ sau đó mới chuẩn bị tích hợp riêng. Không tự đánh dấu ACCEPTED. Lỗi parser Phụ lục G3 vẫn thuộc N1; batch 12 hợp đồng chưa chứng minh masking và chưa được sửa trong gói này.

Giữ **16 HOLD_RUNTIME; 2 ATVSLĐ HOLD_REPRODUCIBILITY/STOP; BR011/BR015 citation HOLD; C5 INCOMPLETE_FIRST_ATTEMPT; C6 OPEN; X25 PENDING_INDEPENDENT_SIGNOFF; NĐ 293 ngoài runtime**. T1/T2 đóng; main, Gold gốc, RC02, Pipeline và gitlink không đổi. Không có nguồn luật mới, hợp đồng thật mới, Gold mới, chữ ký người duyệt hay lượt model/scorer/D3. **Chưa push hoặc merge.**
