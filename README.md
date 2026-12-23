# ACRA — Legal Data Engineering Pipeline & 20-Year Vietnamese Labor Law Corpus (2006–2026+)

> **Author:** Ngọ Bùi Đức Anh (`24021368`) — Lớp `INT3011E_6` (Các vấn đề Khoa học Máy tính), Nhóm 6  
> **Live Web Demo (Azure VM + HTTPS):** https://acra-nhom6.eastasia.cloudapp.azure.com  
> **Team Full-Stack Pipeline Repo:** https://github.com/sosadsonar/ai-contract-risk-analyzer-pipeline/tree/local/n6-final-integrated  

Kho lưu trữ **Data Engineering Pipeline, Tri thức Pháp lý Đa Thời Kỳ 20 năm (2006–2026+) và Bộ kiểm định chuẩn** của hệ thống **AI Contract Risk Analyzer (ACRA)** — rà soát rủi ro hợp đồng lao động Việt Nam theo đúng hiệu lực thời gian, không bịa điều luật và không rò rỉ chéo thời kỳ.

---

## 1. Chỉ Số Tổng Quan (Bản Nâng Cấp 20 Năm · Cận Mức 2)

| Hạng mục | Chỉ số thực nghiệm mới nhất |
|---|---:|
| **Quy mô kho pháp lý nguyên văn (2006–2026+)** | **103 văn bản chính thống** · **10.098 điều khoản** |
| **Đồ thị tri thức pháp lý (Data Graph)** | **257 cạnh** (`REPLACES` / `GUIDES` / `AMENDS` / `REFERS_TO`) |
| **Chỉ mục vector ONNX (`AITeamVN/Vietnamese_Embedding`)** | **10.098 / 10.098 vector** (1024-d, CLS + L2, `legal.sqlite3` = **54,12 MB**) |
| **Kiểm định đối kháng 80 ca 20 năm (2006–2026 × 10 mảng)** | **80 / 80 PASS (100,00%)** · Hit@1: **82,50%** · Hit@3: **93,75%** · MRR@8: **0,8905** |
| **Tỷ lệ rò rỉ chéo thời kỳ (Cross-Era Leakage)** | **0 / 80 (0,00%)** |
| **Truy hồi bộ khóa chuẩn Dev50 (50 ca)** | **Exact Hit@8: 92,00%** · **Article Hit@8: 100,00%** · MRR@8: **0,6149** · NDCG@8: **0,6903** *(BM25 gốc: 68,00%)* |
| **Truy hồi tập Test Unseen (30 ca ẩn)** | **Exact Hit@8: 80,00%** · **Article Hit@8: 100,00%** *(BM25 gốc: 63,33%)* |
| **Live LLM End-to-End Risk Classification F1** *(Gemini)* | **Precision: 89,47%** · **Recall: 94,44%** · **F1: 91,89%** |
| **Scope Precheck · PII Masking · Citation Validator · Draft Safety** | **100,00% F1** *(0% Hallucination Escape · 0% Harmful Edit)* |
| **Tách điều khoản (Clause Segmentation IoU ≥ 0,80)** | **88,24% F1** |

Báo cáo thực nghiệm đầy đủ: [`reports/evaluation/STANDARDIZED_EVAL_REPORT_2026.md`](reports/evaluation/STANDARDIZED_EVAL_REPORT_2026.md) và [`reports/evaluation/adversarial_audit_80_results.json`](reports/evaluation/adversarial_audit_80_results.json).

---

## 2. Kiến Trúc Data Engineering & Single Source of Truth

Thay vì nhân bản hàng chục thư mục luật rời theo từng năm hay từng nhóm lao động, toàn bộ hệ thống vận hành theo kiến trúc **Bronze → Silver → Gold** kết hợp **Lọc Ngữ Cảnh Đa Chiều tại thời điểm truy vấn (Virtual Venn Slice)**:

```mermaid
flowchart LR
    A["Nguồn chính thống<br/>vanban.chinhphu.vn<br/>datafiles.chinhphu.vn<br/>phapluat.gov.vn"] --> B["Ingestion & Parsing<br/>HTML / PDF / RTF (TCVN3->NFC)<br/>Provenance SHA-256"]
    B --> C["Silver: Single Source of Truth<br/>provisions.jsonl (10.098)<br/>edges.jsonl (257)<br/>label_map.yaml · manifest.yaml"]
    C --> D["Incremental Atomic ONNX Embed<br/>pipeline_de.py<br/>chỉ mã hóa mục mới/sửa"]
    D --> E["Gold: legal.sqlite3 (54.12 MB)<br/>+ Hook ACRA_INDEX_URL<br/>cho lưu trữ ngoài >100 MB"]
    E --> F["Virtual Venn Router<br/>Time(as_of) ∩ (Core ∪ Specialized)<br/>Pool 2026 gọn 829 mục"]
```

- **Trích xuất nguyên văn tuyệt đối (Zero Fabrication):** Toàn bộ văn bản được lấy trực tiếp từ cổng chính thống (hỗ trợ cả giải mã `.rtf` bảng mã cũ TCVN3 `.VnTime` giai đoạn 1994–2006 sang Unicode NFC và kiểm chứng tiêu đề/checksum SHA-256).
- **Cập nhật vector tăng dần nguyên tử (`pipeline_de/pipeline_de.py`):** Khi nạp thêm văn bản luật mới, pipeline tái sử dụng toàn bộ vector cũ không đổi, chỉ ONNX-encode các điều khoản mới/sửa và tráo file SQLite nguyên tử (`SWAPPED`).
- **Tự động định tuyến thời kỳ & đối tượng (`pipeline_de/temporal.py`, `pipeline_de/context_router.py`):** Tự trích ngày ký/hiệu lực hợp đồng, phát hiện 28 mốc chuyển tiếp pháp lý (2006–2026) và 18 nhóm tín hiệu đặc thù (`fdi_enterprise`, `foreign_worker`, `female_maternity`, `minor_worker`, `hazardous`, `labor_leasing`, `domestic_worker`, `personal_income_tax`, `base_salary`, `trade_union`…).
- **Sẵn sàng tách lưu trữ ngoài khi vượt 100 MB:** Hiện `legal.sqlite3` = `54,12 MB` (chạy trực tiếp trên GitHub), đồng thời đã tích hợp sẵn cơ chế tải & kiểm chứng `ACRA_INDEX_URL` + `ACRA_INDEX_SHA256` để chuyển sang GitHub Releases / Hugging Face Dataset / Azure Blob khi mở rộng lên >20.000 điều khoản.

---

## 3. Bản Đồ Phủ Pháp Luật 20 Năm (2006–2026+)

| Nhóm pháp lý | Các văn bản tiêu biểu trong kho (103 văn bản) | Phạm vi hiệu lực |
|---|---|---|
| **3 thế hệ Bộ luật Lao động & Hướng dẫn lõi** | `BLLĐ 1994` (+ sửa đổi 2006), `NĐ 44/2003`, `NĐ 114/2002`, `NĐ 195/CP`, `NĐ 41/CP`; `BLLĐ 2012`, `NĐ 44/2013`, `NĐ 45/2013`, `NĐ 49/2013`, `NĐ 05/2015`, `TT 47/2015`, `TT 23/2015`; `BLLĐ 2019`, `NĐ 145/2020`, `TT 10/2020`, `NĐ 337/2025` | 1995 – 2027 |
| **Chuỗi Lương tối thiểu 22 năm (VN + FDI)** | Lương chung: `NĐ 118/2005`, `NĐ 94/2006`; **Tách DN VN vs DN FDI (2006–09/2011):** `NĐ 167/2007` vs `NĐ 168/2007`, `NĐ 110/2008` vs `NĐ 111/2008`, `NĐ 97/2009` vs `NĐ 98/2009`, `NĐ 108/2010` vs `NĐ 107/2010`, `NĐ 03/2006`; **Thống nhất từ 10/2011:** `NĐ 70/2011 → NĐ 103/2012 → NĐ 182/2013 → NĐ 103/2014 → NĐ 122/2015 → NĐ 153/2016 → NĐ 141/2017 → NĐ 157/2018 → NĐ 90/2019 → NĐ 38/2022 → NĐ 74/2024 → NĐ 293/2025 → NĐ 399/2026` | 10/2005 – 2027 |
| **BHXH · BHYT · BHTN & Lương cơ sở** | `Luật BHXH 2006`, `NĐ 152/2006`, `NĐ 127/2008` (khai sinh BHTN `01/01/2009`); `Luật BHXH 2014`, `NĐ 115/2015`, `Luật Việc làm 2013`, `NĐ 28/2015`, `TT 28/2015`; `Luật BHXH 2024`, `NĐ 158/2025`, `Luật BHYT 2008/2024`, `Luật Việc làm 2025`, `NĐ 374/2025`; Chuỗi lương cơ sở `NĐ 38/2019 → NĐ 24/2023 → NĐ 73/2024`; `NQ 05/2019/NQ-HĐTP` | 2007 – 2027 |
| **Lao động đặc thù & Ngành nghề** | Lao động nước ngoài (`NĐ 34/2008 → NĐ 102/2013 → NĐ 11/2016 → NĐ 152/2020 → NĐ 70/2023 → NĐ 219/2025`); Lao động nữ (`NĐ 85/2015`); Chưa thành niên (`TT 09/2020`); Nặng nhọc độc hại (`TT 11/2020`, `TT 06/2020`, `TT 25/2022`); Cho thuê lại (`NĐ 55/2013`, `NĐ 29/2019`); Giúp việc gia đình (`NĐ 27/2014`); Nghỉ hưu (`NĐ 135/2020`) | 2008 – 2027 |
| **Dữ liệu cá nhân · Thuế TNCN · Công đoàn · Xử phạt** | `BLDS 2005`, `BLDS 2015`, `NĐ 13/2023`, `Luật BVDLCN 2025`, `NĐ 356/2025`; `Luật Thuế TNCN 2007 & 2025`, `NĐ 253/2026`, `TT 87/2026`; `Luật Công đoàn 2012 & 2024`; Xử phạt `NĐ 113/2004 → NĐ 47/2010 → NĐ 95/2013 → NĐ 88/2015 → NĐ 28/2020 → NĐ 12/2022 → NĐ 283/2026` | 2004 – 2027 |

---

## 4. Cấu Trúc Thư Mục Chính

```text
├── data/
│   ├── legal_corpus_2018_2026/     # Single Source of Truth (103 docs / 10.098 provs / 257 edges / legal.sqlite3)
│   ├── processed/                  # Bộ dữ liệu điều khoản hợp đồng đã gán nhãn (D1/D2)
│   └── intake/                     # Nhật ký nguồn & kiểm duyệt dữ liệu
├── pipeline_de/
│   ├── pipeline_de.py              # Pipeline cập nhật vector ONNX tăng dần nguyên tử
│   ├── temporal.py                 # Trích xuất ngày ký/hiệu lực & 28 mốc chuyển tiếp 2006–2026
│   └── context_router.py           # Virtual Venn Filter & chuỗi thay thế văn bản 20 năm
├── scripts/
│   ├── ingest_2006_2017.py         # Nạp tự động văn bản lịch sử 2006–2017 (HTML/PDF/RTF TCVN3)
│   ├── fetch_2006_2017_all_remaining.py
│   ├── merge_2006_2017_corpus.py   # Hợp nhất corpus, Data Graph, manifest & incremental ONNX embed
│   ├── ingest_tier2_commercial.py  # Nạp Nghị định/Thông tư chuyên sâu & NQ HĐTP TANDTC
│   ├── fetch_tier2_verified.py
│   ├── merge_tier2_corpus.py
│   ├── adversarial_legal_audit_80.py   # Bộ kiểm định đối kháng 80 ca xuyên suốt 20 năm
│   └── run_standardized_eval_report.py # Sinh báo cáo F1 / Hit@K / MRR / NDCG chuẩn hóa
├── reports/evaluation/             # Báo cáo chấm điểm thực nghiệm mới nhất
└── docs/                           # Tài liệu Data Lead, taxonomy & lịch sử bàn giao (docs/README.md)
```

---

## 5. Chạy Kiểm Định Tái Lập (Reproducibility)

Khi chạy kèm backend ACRA và model ONNX `AITeamVN/Vietnamese_Embedding`:

```bash
# 1. Kiểm định đối kháng 80 tình huống suốt 20 năm (2006–2026)
python scripts/adversarial_legal_audit_80.py

# 2. Chạy toàn bộ bộ benchmark chuẩn hóa (Dev50, Test Unseen, 80 ca đối kháng, PII, Scope, Segmentation, Validator)
python scripts/run_standardized_eval_report.py
```

Tài liệu chi tiết Data Lead (giai đoạn chuẩn hóa D1/D2 ban đầu): [`docs/README.md`](docs/README.md).
