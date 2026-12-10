# Bước3–4 — gói chuẩn bị review10/12/2026

ĐọcLEGAL_SOURCES.csv →LEGAL_LINEAGE.csv →APPLICABILITY_CASES.jsonl →PACK_COVERAGE.json →5 tệprules vàSYNTHETIC_REVIEW_CASES →corpus_candidate/PROVENANCE. P0_CITATION_TRACE ghi mọi selector của20 dòngP0, có nguồn/locator/hash mới hoặc gap rõ. Ma trận1–2 giữ nguyên vì nó mô tảDev191, không mô tảcandidate mới.

Đã chuẩn bị48 mục nguồn (47 kế thừa+thuế109), 20 ca nguồn/theo thời gian,5 gói/22 câu hỏi rule, 88 tình huống giả chỉ để review, 49 nodecandidate (47 điều mới và2 khoản29 kế thừa). Không phải Gold, nhãn thực nghiệm hay rule được phê duyệt.

Phần còn thiếu: đối chiếu chính xác sửa đổi/hướng dẫnNĐ145 theo từng điều; toàn văn/locator/hash nguồnmetadata;29cl3/cl4; các nhánhBHXH/BHYT/BHTN,5/8/137/138,IP/BLDS,dữ liệu cá nhân và nhánh trongPACK_COVERAGE. Không tuyên bố21Risk đã đầy đủ. Các tình huống giả chưa đầy facts, hardnegative là ca cần phân biệt chứ không phải nhãnNO_RISK đã ký. Trường ngoại lệ cần reviewer kiểm lại.

Giữ16HOLD_RUNTIME,2ATVSLĐHOLD_REPRODUCIBILITY,BR011/015citationHOLD,C5INCOMPLETE_FIRST_ATTEMPT,C6OPEN,X25pending,NĐ293ngoài runtime. Không mởT1/T2, khôngD3/scorer/model, không chạy lại test cũ. Task5–9 chưa thực hiện. Chưa push/merge/gửi ai.

Chốt sửa kỹ thuật11/12, cutoff nghiên cứu giữ10/12. NQ44PDF2trang được đọc thêm chỉ để sửa finding thời gian; mốc deadline khác vận hành thực tế. XemINHERITED_PROVISION_DISPOSITIONS cho35/36/40/41/125(3),94–98/101/102 và heading124/130; giữ nguyên nguồn/audit cũ. Nested.gitattributes giữ byteLF cho hash, PDFbinary.
