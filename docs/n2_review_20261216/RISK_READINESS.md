# Khả năng đánh giá rủi ro hợp đồng lao động · 17/12/2026

**Quyết định đề xuất** — Dùng bản hiện tại để trình diễn luồng hai vai trò và báo cáo kết quả thực nghiệm có giới hạn. Chưa đủ bằng chứng xác nhận hệ thống phát hiện tốt cả 21 nhóm trên hợp đồng mới. Khi không có cảnh báo, giao diện cần giữ thông điệp giới hạn phạm vi rà soát. Không suy ra hợp đồng an toàn.

Phạm vi kiểm là Data `34ebade` và Pipeline `b133c3a`. Chỉ đọc báo cáo tổng hợp đã công bố và tài liệu giả lập. Không mở văn bản T1/T2, gọi mô hình, sửa nhãn, thay nguồn đang chạy hoặc cấp quyền phát hành.

## 1. Số lượng và giá trị sử dụng

| Bằng chứng | Đơn vị thực sự được đếm | Giới hạn |
|---|---|---|
| D1 | 4 hợp đồng, 3 nhóm tương đồng, 183 điều khoản đã rà. M7 có 174 mục Gold trong lần đo tháng 12 | Mẫu cùng họ có thể giống nhau. 183 không phải số rủi ro |
| D2 | 4 bản dẫn xuất D1, 236 đoạn, 30 lỗi chèn, 60 bộ ba khi xét hai vai trò | Chỉ 2 nhãn dương tính trong báo cáo M2, cùng văn bản gốc với D1 |
| D3 | 10 cặp mâu thuẫn và 10 đối chứng tổng hợp | Kiểm tra quan hệ giữa điều khoản, không cộng vào cỡ mẫu hợp đồng thật |
| T1 | [Cổng tương đương](../../reports/intake/t1_equivalent_gate_v1_2026-11-06.json) gồm 4 hợp đồng thực hạn chế, 5 mẫu công khai, 1 đối chứng tổng hợp | Báo riêng 8 tài liệu khác họ, 9 tài liệu thực/mẫu và 10 tài liệu gồm đối chứng. Không cộng 3 lát cắt |
| T2 | 9 bản dẫn xuất, 872 đoạn, 30 lỗi chèn theo BRD | Đủ số lượng tối thiểu trên giấy. Cần đối chiếu ít nhất 10 lỗi mỗi vai trò và hai người xác minh từng lỗi trên phiên bản chốt |
| [Bộ ví dụ](../../research/n2_review21_20261213/INDEX.md) | 96 văn bản giả, 96 hash toàn văn riêng, một họ soạn thảo. Đã kiểm ID, liên kết, hash đoạn và toàn văn | Cả 96 đang chờ review, chưa chia tập. Không đưa mục tiêu soạn ca vào prompt hay tự nhận là Gold |

## 2. Rủi ro lớn nhất là thiếu ví dụ dương tính độc lập

[Bảng 21 nhãn](dev_support.csv) ghép theo tên nhãn từ [M2 Dev v04](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/blob/b133c3a/reports/evaluation/d1_m7_offline_pr26_2026-11-09/m2_m2b_dev_label_scoped_v04_2026-11-13.json). Một bộ ba gồm điều khoản, vai trò và nhãn. D1 có 18 bộ ba ở 4 nhãn. D2 có 60 ở 2 nhãn. Hai nhóm giữ giấy tờ/đặt cọc và nghĩa vụ kỷ luật chiếm 60/78 (76,9%). Có 15 nhãn không có mẫu dương trong báo cáo. Số 0 không chứng minh mọi ví dụ thuộc nhóm đó đều âm tính.

Bộ quy tắc Dev đạt Macro-F1 0,971 khi tính riêng 6 nhãn có mẫu và 0,277 nếu tính cả 21 theo quy ước của báo cáo. Cách thứ hai gán 0 cho nhãn không có mẫu. Cả hai đều không cho biết độ chính xác của mô hình sản phẩm trên 15 nhãn còn thiếu.

[Metadata T1 v02](../M2_T1_CLOSED_CORPUS_METADATA_2026-11-13.md) có 1.494 hàng theo vai trò, gồm 3 dương tính thuộc 2 nhãn, 1.474 âm tính trong phạm vi và 17 ngoại lệ. Một hệ thống luôn trả âm tính sẽ đúng 1.474/1.477 hàng được xét (99,8%) nhưng bỏ sót cả ba ca. Vì vậy cần báo số dương, TP/FP/FN và từng nhãn chưa đo được, kèm khoảng tin cậy theo tài liệu.

## 3. Đối chiếu tiêu chí nghiệm thu

Theo [BRD §8](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/blob/b133c3a/docs/BRD_AI_Labor_Contract_Risk_Analyzer_v0.6.md), nhóm cần báo cả chỉ tiêu dưới ngưỡng và chưa chạy. [Báo cáo 13/11](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/blob/b133c3a/docs/reports-N2/PROJECT_ACCEPTANCE_READOUT_2026-11-13.md) ghi các lần chạy lịch sử, không thay kết quả trên bản cuối.

| Chỉ tiêu | Bằng chứng đã có | Cách chốt |
|---|---|---|
| M1 ≥ 0,85 | [Mốc 06/11](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/blob/b133c3a/reports/evaluation/t1_t2_equivalent_gate_eval_2026-11-06/acceptance_readout.md) T1 thực/mẫu 0,3713 | Đo lại phân đoạn trên phiên bản khóa theo ba lát cắt |
| M2 ≥ 0,80 | Bộ quy tắc cũ T1 đạt 0,3333 trên 2 nhãn có mẫu | Chấm pipeline thật. Tách ngoại lệ và tình huống chưa có bằng chứng |
| M3a và M4 100% | M3a lịch sử kiểm ID. M4 T1 từng không có đầu ra để chấm | Kiểm ứng viên, phiên bản, nguyên văn và vị trí. Không có đầu ra thì ghi không xác định. M3b chấm riêng mức liên quan |
| M5 ≥ 90% | T2 lịch sử 26/30, cần ít nhất 27/30 | Đóng băng trước khi chạy. Không chỉnh quy tắc theo các lỗi T2 |
| M7 ≥ 0,80 | [D1 tháng 12](../../reports/evaluation/d1_m7_x26_ms3_2026-12-08.json) Macro-F1 0,6553 trên 12 nhãn điều khoản | Báo riêng T1 toàn bộ và điều khoản thực chất. M7 khác M2 |
| M8 ≥ 90% | T2 lịch sử tắt/bật Graph 15/30 và 14/30 | Kiểm Recall@5 cùng bộ ứng viên, cùng phiên bản. Không lấy điểm Dev thay thế |

Kiểm thêm BR-01 đến BR-18, quyền riêng tư §7.3 và toàn luồng T1 cho hai vai trò. Mỗi phiên tối đa hai lần thử lại thủ công. Với M6, hai người chấm độc lập 40 đầu ra theo rubric, lưu bất đồng trước khi phân xử. Chỉ công bố đạt khi agreement ≥80% và kappa ≥0,6. M6 là gói riêng.

## 4. Việc bổ sung theo thứ tự

1. **Kiểm sáu ca BO-3 trước buổi demo.** Theo kỳ vọng của BRD §3.3, ca 1, 2, 3 cảnh báo cao cho cả hai bên nhưng khác hệ quả. Ca 4 chỉ cảnh báo bên sử dụng lao động, ca 5 không cảnh báo cả hai, ca 6 chỉ cảnh báo người lao động. Ghi nhãn, mức độ, vị trí trích, căn cứ và kết quả thực tế từng vai trò. D1/D2 chưa có dương tính cho 3 nhóm liên quan là phạt/trừ lương, thử việc và báo trước. Không ép hai vai trò phải khác nhãn ở mọi ca.
2. **Dùng lại ví dụ có sẵn trước khi thu thêm.** Bắt đầu với SYN18-0009/0010, SYN54-0001–0006 và SYN18-0013/0014 cùng CTX12-0005/0006. Xác minh từng văn bản với ngữ cảnh và ngoại lệ. Với từng nhóm trong 15 nhãn thiếu, tìm một ca dương, một đối chứng gần giống và một ca thiếu dữ kiện. Đây là 45 vị trí cần rà, có thể tái sử dụng tài liệu. Không mặc định biến thể đã đúng nhãn. Tiếp tục giữ các HOLD trong [ma trận gốc](../../research/n2_review21_20261213/risk21.json).
3. **Tăng tính độc lập.** Bổ sung hợp đồng được phép sử dụng từ các họ mẫu mới, tách họ trước khi gán tập, ẩn thông tin định danh, kiểm trùng văn bản và đoạn. Với đợt đánh giá mới, khóa guideline và phiên bản trước, xác minh độc lập toàn bộ, gán đôi ít nhất 20%, công bố kappa, phân xử và phân bố theo vai trò. Không trộn tập tăng cường rủi ro với tập đo tần suất tự nhiên. Không thay T1/T2 hiện hành.
4. **Chốt nguồn.** [#46](https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/pull/46) đã có biên nhận nội bộ cho 192 đơn vị, 71 cạnh, 180 ánh xạ từ 11 nguồn cho 9 văn bản. Không suy ra X-25 đã thẩm định độc lập hoặc runtime đang dùng toàn bộ. Giữ BR-011/015, 16 HOLD_RUNTIME, kiểm COND_08 rồi COND_07 theo [ghi chú nguồn](N2_DELTA.md). C5 thiếu 40/178 lượt đầu, C6 cần xác nhận đúng phiên bản. Không đưa PDF hạn chế, log thô hay hợp đồng lên Git.

## 5. Tái lập và trình bày

Tại thư mục gốc Data có Python 3.10+, với bản sao Pipeline có commit b133c3a, chạy `python scripts/audit_risk_evidence.py PATH_TO_PIPELINE` rồi so sánh đầu ra với CSV. Chạy `python -m pytest -q tests/test_risk_evidence.py`. Công cụ chỉ đọc báo cáo tổng hợp đã ghim từ Git và các ví dụ trong gói review.

**Cách trình bày khi bảo vệ** — “Nhóm tách ba câu hỏi. Phần mềm có chạy trọn luồng không? Các nhãn có đủ ví dụ để kiểm thử không? Mô hình có nhận ra rủi ro trên hợp đồng mới không? Chúng em đã diễn tập hai vai trò và có ví dụ cho 21 nhóm. Tuy nhiên, dữ liệu Dev được chấm dương tính mới bao phủ sáu nhóm. Vì vậy nhóm báo riêng kết quả từng tập và chỉ dùng hệ thống để hỗ trợ người đọc tìm điều khoản cần xem lại.”

Tham khảo phương pháp [CUAD](https://arxiv.org/abs/2103.06268) về gán nhãn chuyên môn và [ContractNLI](https://doi.org/10.18653/v1/2021.findings-emnlp.164) về đánh giá theo bằng chứng, mâu thuẫn và thiếu thông tin. Không dùng cỡ mẫu hay kết quả của hai nghiên cứu làm ngưỡng cho hợp đồng lao động Việt Nam.

## 6. Đọc lỗi M7 trên D1

[Báo cáo D1](../../reports/evaluation/d1_m7_x26_ms3_2026-12-08.json) đánh giá 12 nhãn điều khoản trên 4 văn bản Dev thuộc 3 nhóm tương đồng. Trong `aggregate_m7`, 137 cặp đoạn được ghép theo IoU với ngưỡng 0,5. Mỗi đoạn có thể mang nhiều nhãn. Vì vậy 41 đoạn dự đoán không ghép được tạo ra 51 lượt nhãn dự đoán thừa.

| Lượt lỗi nhãn | Đoạn không ghép được | Đoạn đã ghép | Tổng |
|---|---:|---:|---:|
| Dự đoán thừa (FP) | 35 + 16 = 51 | 6 + 14 = 20 | 71 |
| Bỏ sót (FN) | 37 | 14 | 51 |

Để kiểm lại, cộng các trường có `unmatched` trong `fp_fn_breakdown` rồi chia cho tổng FP và FN trong `micro`. Có 88/122 lượt lỗi (72,1%) ở đoạn không ghép được. Một cặp sai nhãn có thể đóng góp cả FP lẫn FN. Tỷ lệ này gợi ý kiểm tra cách tách và ghép đoạn trước khi sửa bộ phân loại. Chưa thể quy toàn bộ lỗi cho ranh giới đoạn hoặc suy ra mức cải thiện nếu đổi cách ghép.

Với 123 lượt đúng, Micro-F1 bằng 246/(246 + 71 + 51) ≈ 0,6685. Macro-F1 trung bình trên 12 nhãn là 0,6553. Hai điểm này đo nhãn điều khoản trên D1, không đo độ phủ 21 nhóm Risk.
