# Báo Cáo Chấm Điểm & Kiểm Định Hệ Thống ACRA (Multi-Era 20 Năm: 2006–2026)

- **Thời điểm chạy thực nghiệm:** `2026-12-24 02:09:11`
- **Kho pháp lý kiểm định:** `data/legal_corpus_2018_2026` (**103 văn bản** · **10,098 điều khoản nguyên văn** · **257 cạnh Data Graph** · **10,098 vector ONNX**)
- **Mô hình nhúng:** `AITeamVN/Vietnamese_Embedding` (`rev: dea33aa1`, 1024-d, CLS + L2)

## 1. Bảng Tổng Hợp Điểm Chuẩn (Precision / Recall / F1 / Hit@K / MRR@8)

| Hạng mục kiểm định | Tập mẫu | Precision | Recall | **F1-Score** | Chỉ số bổ trợ |
|---|---|---:|---:|---:|---|
| **Truy hồi — Bộ khóa chuẩn Dev50** (BM25 gốc -> Hybrid+Graph+Venn) | 50 ca khóa | 44.00% (@1) | 92.00% (@8) | **44.00%** (@1) | Hit@8: **92.00%** (BM25: 68.00%) · Art-Hit@8: **100.00%** · MRR@8: **0.6149** |
| **Truy hồi — Tập Test Unseen** (`retrieval_synthetic_v1/test`) | 30 ca ẩn | 20.00% (@1) | 80.00% (@8) | **20.00%** (@1) | Hit@8: **80.00%** (BM25: 63.33%) · Art-Hit@8: **100.00%** · MRR@8: **0.4403** |
| **Truy hồi — Đối kháng 80 ca 20 Năm & Cận Mức 2 (2006–2026)** | 80 ca (20 năm × 10 mảng) | 100.00% | 100.00% | **100.00%** | Hit@1: 82.5% · Hit@3: 93.8% · Hit@8: **100.0%** · MRR@8: **0.8905** · Rò thời kỳ: **0.00%** |
| **Phân loại phạm vi HĐLĐ (Scope Precheck)** | 20 tài liệu (10 HĐLĐ / 10 ngoài phạm vi) | 100.00% | 100.00% | **100.00%** | TP=10, FP=0, FN=0, TN=10 |
| **Che thông tin cá nhân (PII Masking)** | 16 thực thể PII + 9 mốc pháp lý | 100.00% | 100.00% | **100.00%** | Giữ nguyên số liệu pháp lý: **100.00%** (bao gồm vá lỗi `Bên B:`) |
| **Tách điều khoản (Clause Segmentation IoU ≥ 0.80)** | 4 HĐ đa thời kỳ (.docx) | 88.24% | 88.24% | **88.24%** | TP=30, FP=4, FN=4 (theo công thức `evaluate_segmentation`) |
| **Hậu kiểm chống bịa luật (Citation Validator)** | 8 ca (4 bịa/hết hạn vs 4 hợp lệ) | 100.00% | 100.00% | **100.00%** | Tỷ lệ lọt bịa luật (Hallucination Escape): **0.00%** |
| **An toàn gợi ý sửa (Draft Template Safety)** | 9 ca (5 vi phạm vs 4 đã hợp luật) | 100.00% | 100.00% | **100.00%** | Tỷ lệ gợi ý sửa sai/gây hại: **0.00%** |

## 2. So Sánh Trực Tiếp Truy Hồi: BM25 Gốc vs Hybrid + DataGraph + Lọc Thời Kỳ (trên 10,098 mục)

| Bộ kiểm định | Phương pháp | Hit@1 | Hit@3 | Hit@5 | **Exact Hit@8** | **Article Hit@8** | **MRR@8** | **NDCG@8** |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Dev50 (50 ca khóa)** | BM25 Baseline (chỉ từ khóa) | 48.00% | 56.00% | 62.00% | 68.00% | 74.00% | 0.5435 | 0.5764 |
| **Dev50 (50 ca khóa)** | **Hybrid + Graph + Venn (Full)** | **44.00%** | **74.00%** | **88.00%** | **92.00%** | **100.00%** | **0.6149** | **0.6903** |
| **Test Unseen (30 ca ẩn)** | BM25 Baseline (chỉ từ khóa) | 43.33% | 46.67% | 53.33% | 63.33% | 66.67% | 0.4733 | 0.5102 |
| **Test Unseen (30 ca ẩn)** | **Hybrid + Graph + Venn (Full)** | **20.00%** | **63.33%** | **76.67%** | **80.00%** | **100.00%** | **0.4403** | **0.5303** |

## 3. Phân Rã Kiểm Định 80 Tình Huống Đối Kháng 20 Năm & Cận Mức 2 (2006–2026)

### Theo mảng pháp lý
| Mảng nghiệp vụ | Trúng Top-8 / Tổng | Tỷ lệ |
|---|---:|---:|
| Formation/Era | 10 / 10 | 100.0% |
| Wages/Era | 9 / 9 | 100.0% |
| Time/Leave | 6 / 6 | 100.0% |
| Termination | 7 / 7 | 100.0% |
| Discipline/Dispute | 5 / 5 | 100.0% |
| SpecialWorker | 7 / 7 | 100.0% |
| Social/OSH/Data | 6 / 6 | 100.0% |
| Era-2006-2013 | 13 / 13 | 100.0% |
| Era-2013-2017 | 7 / 7 | 100.0% |
| Tier2-Commercial | 10 / 10 | 100.0% |

### Theo thời kỳ pháp lý
| Giai đoạn áp dụng luật | Trúng Top-8 / Tổng | Tỷ lệ |
|---|---:|---:|
| 2018-2020 (BLLD 2012 cuối kỳ) | 10 / 10 | 100.0% |
| 2026+ (Hiện hành) | 46 / 46 | 100.0% |
| 2021-2025 (BLLD 2019 & Giao thời) | 2 / 2 | 100.0% |
| 2006-04/2013 (BLLD 1994 & FDI/VN) | 13 / 13 | 100.0% |
| 05/2013-2017 (BLLD 2012 đầu kỳ) | 9 / 9 | 100.0% |
