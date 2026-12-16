# Batch 12 hợp đồng giả toàn văn — 11/12/2026

**PROVISIONAL / AI-assisted — chỉ chuẩn bị và kiểm thử cục bộ.** Chưa có nhãn pháp lý, Gold, đánh giá model hoặc chấp thuận của người review.

## Có gì trong batch

12 tệp UTF-8 toàn văn trong [generated/documents](generated/documents), dài khoảng 9.500–10.800 ký tự Unicode, gồm hợp đồng và phụ lục khi có. [SAMPLE_INDEX.csv](SAMPLE_INDEX.csv) dẫn từng tài liệu. Ba hợp đồng nền, mỗi bản có thêm ba biến thể: tình huống có dấu hiệu rủi ro, thay đổi điều kiện áp dụng và thiếu dữ kiện.

| Tài liệu | Nhánh tình huống | Khối được phép thay |
|---|---|---|
| 0001–0004 | Điều chuyển tạm thời và tiền lương | Điều 7 |
| 0005–0008 | Ca làm và nghỉ giữa giờ | Điều 5 |
| 0009–0012 | Nguồn kinh phí, cam kết và chi phí đào tạo | Phụ lục 1 |

Trong mỗi hàng, thứ tự là BASE / POTENTIAL_RISK / EXCEPTION / MISSING_FACT. Đây là ý định soạn tình huống, **không phải nhãn chuẩn**. BASE không có nghĩa hợp pháp; EXCEPTION chỉ thay điều kiện đang xét, không bảo đảm toàn hợp đồng không có rủi ro. Các đoạn khác được giữ nguyên từng ký tự so với bản nền.

## Tạo và kiểm

Chỉ dùng thư viện chuẩn Python. Từ thư mục repo:

```powershell
python -B research/n2_synthetic_fulltext_20261211/tools/syn12.py check --root research/n2_synthetic_fulltext_20261211
```

`build` chỉ tạo khi chưa có thư mục `generated`; từ chối ghi đè. Để thử tái tạo, dùng bản sao đầu vào trong thư mục thử riêng; không xóa đầu ra đã có. `spec.json` là nội dung nguồn, `tools/syn12.py` tạo văn bản, SHA-256, quan hệ cha/con, vùng thay đổi và offset Unicode 0-based, half-open. `records.jsonl`, `changes.jsonl`, `review_intents.jsonl` và manifest là hồ sơ kỹ thuật; không đưa ý định/nhãn vào nội dung tài liệu để chấm. Không dùng metadata làm đầu vào model.

41 test mới (gồm 13 ca hồi quy sau review) kiểm biến đổi ngoài khối, sai offset/cha/hash, đường dẫn vượt phạm vi, trùng/thiếu tài liệu, facts chưa biết, tính tái tạo và các khai báo Gold/runtime sai. Bản sau sửa review: **0 lỗi; 2 pending**. Xem [CHECK_RECEIPT.json](CHECK_RECEIPT.json). Chưa chạy lại bộ test/gói cũ.

## Căn cứ bổ sung và giới hạn

Tái sử dụng các điều 20, 29 khoản 1–2, 33, 61, 62, 105, 109 đã ghim từ gói trước, không kiểm toán lại. Bổ sung Điều 29 khoản 3–4 BLLĐ (bản hợp nhất 18/VBHN-VPQH, trang PDF gốc 12), Điều 63–64 NĐ 145/2020 (trang PDF gốc 46–47). [legal_delta/SOURCE_RECEIPTS.json](legal_delta/SOURCE_RECEIPTS.json) phân biệt hash PDF gốc với PDF trích trang. Bản trích không giữ tư cách chữ ký số của bản gốc.

Điều 29 khoản 4 mới có nguồn, chưa có tình huống dương riêng trong 12 bản này. Điều 29 khoản 3 chưa tạo phép tính sàn lương vùng; NĐ 293 vẫn ngoài runtime. Bản gốc NĐ 145 không chứng nhận đã kiểm hết sửa đổi đến năm 2026. Tính hiệu lực và áp dụng cụ thể vẫn chờ rà soát pháp lý. Chi phí đào tạo dự kiến không thay chứng từ thực chi; nghĩa vụ hoàn trả không được tự kết luận từ con số hoặc khóa học.

12 văn bản thuộc **một họ soạn thảo bảo thủ**, với ba kiểu tình huống; không phải 12 hợp đồng thật hay ba họ độc lập. Không mở tập kín để kiểm trùng. Chưa gán train/dev/test, không đưa vào benchmark, không dùng chứng minh khả năng rà soát hợp đồng bất kỳ. Offset/fact literal chỉ là neo kỹ thuật, chưa phải bằng chứng Gold hoặc xác nhận pháp lý. Bộ quét định dạng định danh chỉ là kiểm sơ bộ; dữ liệu này được soạn từ placeholder, không lấy từ hợp đồng thật.

## Trạng thái và bước tiếp

Giữ 16 HOLD_RUNTIME; 2 ATVSLĐ HOLD_REPRODUCIBILITY; citation BR011/BR015 HOLD; C5 INCOMPLETE_FIRST_ATTEMPT; C6 OPEN; X25 PENDING_INDEPENDENT_SIGNOFF; NĐ 293 EXCLUDED. Không thay main, gói chuẩn bị cũ, Gold gốc/RC02 hoặc Pipeline; không mở T1/T2; không chạy model, push hay merge.

Bước kế tiếp là review nội dung tình huống và căn cứ theo từng cặp, quyết định nhãn/bằng chứng bằng người có trách nhiệm; chỉ sau đó xem xét thêm dữ liệu có quyền sử dụng rõ ràng, kiểm độc lập và điều kiện tích hợp. Review kỹ thuật của AI trong batch này không thay Nhật/Tú hoặc người review pháp lý.

Review kỹ thuật phát hiện và đã sửa trong một lượt: mâu thuẫn nghỉ ca, dự toán bị gọi là thực chi, thời gian điều chuyển qua hai năm, cam kết đào tạo vượt hạn hợp đồng, dẫn chiếu thiếu, kiểm metadata chưa đầy đủ và biến thể trùng bản nền. Bản xuất đầu giữ ở commit `94dfb61`; bản sửa có manifest mới và được kiểm riêng, không chạy lại cùng đầu vào đã hoàn tất.
