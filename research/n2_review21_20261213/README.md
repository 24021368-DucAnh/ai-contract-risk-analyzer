# Review 21 nhóm Risk trên 96 hợp đồng giả lập

**PROVISIONAL / AI-assisted · Chưa có Gold mới, chưa chạy model, chưa bật runtime.**

Mở [bảng tra 21 nhóm](INDEX.md) để chọn câu hỏi và đọc toàn văn. [Chỉ mục tài liệu](documents.json) định vị đoạn cần đối chiếu bằng khoảng Unicode từ 0, gồm đầu và loại cuối, tính trên UTF-8 giải mã nguyên trạng. Đọc cả điều và ngữ cảnh xung quanh.

- 12 bản từ [batch gốc](../n2_synthetic_fulltext_20261211/SAMPLE_INDEX.csv) được giữ nguyên. [54 bản bổ sung](../n2_syn_expansion_20261213/README.md) đưa tổng trung gian lên 66.
- [18 bản theo cặp](pairs.tsv) và [12 tình huống bổ sung](additional.tsv) chèn mỗi bản một đoạn vào SYN12-0001. Ngày soạn trong văn bản là ngày của bản nền. Một số câu cố ý mâu thuẫn với phần còn lại, như SYN18-0017 về giữ bản hợp đồng. Tổng cộng 96 bản cùng một họ soạn thảo, chưa chia tập.
- [Ma trận](risk21.json) nối 22 câu hỏi cũ, 9 câu bổ sung và 2 câu riêng về trừ lương khi mất thẻ và giao bản hợp đồng. 88 tình huống ngắn cũ được dẫn riêng. 21/21 chỉ đo sự hiện diện của ví dụ. Chưa đo độ chính xác, độ phủ ngoại lệ hay chất lượng trên hợp đồng thật.
- [58 vị trí tra](evidence.json) lưu tối đa 320 ký tự tại đầu điều, kèm số trang PDF, hash và offset. Đối chiếu [nguồn theo hash](sources.json) và [nguồn kế thừa](../n2_coverage_20261210/corpus_candidate/PROVENANCE.jsonl). L17 dùng phần nghị định, tránh số điều trùng với mẫu hợp đồng. Cần kiểm toàn văn, phiên bản và ngày áp dụng. PDF không đi kèm.

Nhật xem liên kết điều khoản và khoảng ký tự. Tú xem căn cứ, ngoại lệ và dữ kiện còn thiếu. Không dùng mục tiêu soạn ca làm nhãn chuẩn hoặc đưa metadata vào đầu vào model.

Từ gốc repo chạy `python -B research/n2_review21_20261213/verify.py` để kiểm liên kết và bảy ca kiểm âm. Chạy `python -B research/n2_syn_expansion_20261213/validate.py` để kiểm riêng 54 bản. Chỉ tái tạo bằng build.py trong bản sao thử. PACKAGE_PINS.json ghi SHA-256 các tệp mới theo đường dẫn từ gốc repo, trừ chính nó.

[GATES.json](GATES.json) giữ nguyên snapshot lúc chuẩn bị cục bộ, trường push ghi trạng thái lúc đó. 16 HOLD_RUNTIME, hai ATVSLĐ HOLD_REPRODUCIBILITY/STOP, BR011/015 CITATION_HOLD, C5 INCOMPLETE_FIRST_ATTEMPT, C6 OPEN, X25 chờ ký độc lập. NĐ 293 ngoài runtime, T1/T2 đóng. Không thay Gold hoặc RC02.
