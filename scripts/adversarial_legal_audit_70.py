"""70-Case 20-Year (2006-2026) Adversarial Legal Coverage Audit for ACRA.

Combines all 50 deep legal cases from `adversarial_legal_audit_50.py` (2018-2026)
with 20 rigorous historical 2006-2017 cases covering:
  - BLLD 1994 (probation 70%, 4-month maternity, contract types, severance, discipline, deductions, overtime, annual leave)
  - BHXH 2006 & ND 152/2006 & ND 127/2008 (BHTN start 01/01/2009 vs pre-2009 severance)
  - 2006-2011 Domestic vs FDI minimum wage split (ND94_2006, ND03_2006, ND167/168_2007, ND110/111_2008, ND97/98_2009, ND108/107_2010)
  - 2011-2017 Unified minimum wage chain (ND70_2011, ND103_2012, ND182_2013, ND103_2014, ND122_2015, ND153_2016)
  - BLLD 2012 transition (May 2013 probation 85% & maternity 6m)
  - Historical Foreign Workers (ND34_2008, ND102_2013, ND11_2016)
  - Historical Sanctions (ND113_2004, ND47_2010) & BLDS 2005 privacy
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from adversarial_legal_audit_50 import CASES as CASES_50, AdversarialCase
from app.core.config import Settings
from app.legal.context_router import build_contract_context, filter_corpus_venn
from app.legal.corpus_loader import load_corpus
from app.legal.data_graph import DataGraph, get_candidates
from app.legal.protected_retriever import ProtectedRetriever
from app.legal.topic_candidates import focus_topics
from app.risk.citation_validator import effective_provisions

CORPUS_DIR = ROOT / "data" / "legal_corpus_2018_2026"
MODEL_DIR = Path(r"D:\ACRA17\Work\Tu_B_review\admin_ce2e1ed\runtime\ait-dea33aa1ab339f38d66ae0a40e6c40e0a9249568")

CASES_2006_2017: list[AdversarialCase] = [
    AdversarialCase(
        "Q51", "Era-2006-2013", "2010-06-15",
        "Lương thử việc tối thiểu 70% & thời gian thử việc dưới BLLD 1994 (Đ32)",
        "Thời gian thử việc 60 ngày đối với kỹ sư đại học và tiền lương trong thời gian thử việc bằng 70% mức lương cấp bậc của công việc.",
        "Hợp đồng lao động ký ngày 15/06/2010.",
        ("BLLD1994:art32", "ND44_2003:art7"),
        ("BLLD2012:", "BLLD2019:"),
    ),
    AdversarialCase(
        "Q52", "Era-2006-2013", "2010-06-15",
        "Nghỉ thai sản 4 tháng điều kiện bình thường dưới BLLD 1994 Đ114 & BHXH 2006 Đ31",
        "Lao động nữ sinh con trong điều kiện lao động bình thường được nghỉ thai sản trước và sau khi sinh cộng lại là 4 tháng.",
        "Hợp đồng lao động ký ngày 15/06/2010.",
        ("BLLD1994:art114", "BHXH2006:art31"),
        ("BLLD2012:", "BLLD2019:", "BHXH2014:", "BHXH2024:"),
    ),
    AdversarialCase(
        "Q53", "Era-2006-2013", "2008-05-01",
        "Hợp đồng 2008 trước mốc BHTN 01/01/2009: áp dụng trợ cấp thôi việc (BLLD 1994 Đ42), chưa có NĐ 127/2008",
        "Khi chấm dứt hợp đồng lao động năm 2008, người sử dụng lao động có trách nhiệm trả trợ cấp thôi việc mỗi năm làm việc nửa tháng lương.",
        "Hợp đồng lao động ký ngày 01/05/2008.",
        ("BLLD1994:art42", "ND44_2003:art14"),
        ("ND127_2008:", "VL2013:", "VL2025:", "BLLD2012:", "BLLD2019:"),
    ),
    AdversarialCase(
        "Q54", "Era-2006-2013", "2010-03-01",
        "Bảo hiểm thất nghiệp bắt buộc giai đoạn 2009-2014 (BHXH 2006 Đ80-81 & NĐ 127/2008)",
        "Hai bên tham gia đóng bảo hiểm thất nghiệp bắt buộc theo quy định để hưởng trợ cấp thất nghiệp khi mất việc.",
        "Hợp đồng lao động ký ngày 01/03/2010 có điều khoản bảo hiểm thất nghiệp.",
        ("BHXH2006:art80", "BHXH2006:art81", "ND127_2008:art1", "ND127_2008:art2"),
        ("VL2013:", "VL2025:", "ND374_2025:"),
    ),
    AdversarialCase(
        "Q55", "Era-2006-2013", "2006-11-15",
        "Lương tối thiểu chung 450.000đ cuối 2006 (NĐ 94/2006/NĐ-CP)",
        "Mức lương tối thiểu chung áp dụng từ ngày 01/10/2006 là 450.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 15/11/2006 tại doanh nghiệp trong nước.",
        ("ND94_2006:art1",),
        ("ND118_2005:", "ND167_2007:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q56", "Era-2006-2013", "2006-05-15",
        "Lương tối thiểu DN FDI năm 2006: 870.000đ (NĐ 03/2006/NĐ-CP) & DN trong nước 350.000đ (NĐ 118/2005)",
        "Mức lương tối thiểu áp dụng cho doanh nghiệp có vốn đầu tư nước ngoài tại Hà Nội năm 2006 là 870.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 15/05/2006 tại Công ty 100% vốn đầu tư nước ngoài (FDI).",
        ("ND03_2006:art1",),
        ("ND168_2007:", "ND70_2011:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q57", "Era-2006-2013", "2008-06-01",
        "Tách biệt lương tối thiểu vùng 2008: DN trong nước NĐ 167/2007 (không lẫn FDI NĐ 168/2007)",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp trong nước hoạt động tại địa bàn vùng I năm 2008 là 620.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 01/06/2008 tại Công ty TNHH Việt Nam.",
        ("ND167_2007:art2",),
        ("ND168_2007:", "ND110_2008:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q58", "Era-2006-2013", "2010-06-15",
        "Tách biệt lương tối thiểu vùng 2010: DN FDI kích hoạt NĐ 98/2009 (1.340.000đ Vùng I)",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp có vốn đầu tư nước ngoài hoạt động tại địa bàn vùng I là 1.340.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 15/06/2010 tại Doanh nghiệp 100% vốn đầu tư nước ngoài (FDI).",
        ("ND98_2009:art1",),
        ("ND107_2010:", "ND70_2011:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q59", "Era-2006-2013", "2010-06-15",
        "Tách biệt lương tối thiểu vùng 2010: DN trong nước áp dụng NĐ 97/2009 (980.000đ), KHÔNG kích hoạt FDI NĐ 98/2009",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp trong nước hoạt động trên địa bàn thuộc vùng I là 980.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 15/06/2010 tại Công ty Cổ phần Thương mại Việt Nam.",
        ("ND97_2009:art2",),
        ("ND98_2009:", "ND108_2010:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q60", "Era-2006-2013", "2012-03-01",
        "Thống nhất lương tối thiểu vùng DN trong nước & FDI từ 01/10/2011 (NĐ 70/2011/NĐ-CP)",
        "Mức lương tối thiểu vùng áp dụng thống nhất đối với doanh nghiệp hoạt động trên địa bàn vùng I là 2.000.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 01/03/2012 tại Công ty liên doanh vốn đầu tư nước ngoài.",
        ("ND70_2011:art2",),
        ("ND107_2010:", "ND108_2010:", "ND103_2012:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q61", "Era-2013-2017", "2014-05-01",
        "Lương tối thiểu vùng năm 2014 (NĐ 182/2013/NĐ-CP) — 2.700.000đ Vùng I",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp hoạt động trên địa bàn vùng I năm 2014 là 2.700.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 01/05/2014.",
        ("ND182_2013:art3",),
        ("ND103_2012:", "ND103_2014:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q62", "Era-2013-2017", "2015-07-01",
        "Lương tối thiểu vùng năm 2015 (NĐ 103/2014/NĐ-CP) — 3.100.000đ Vùng I",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp hoạt động trên địa bàn thuộc vùng I năm 2015 là 3.100.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 01/07/2015.",
        ("ND103_2014:art3",),
        ("ND182_2013:", "ND122_2015:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q63", "Era-2013-2017", "2016-06-01",
        "Lương tối thiểu vùng năm 2016 (NĐ 122/2015/NĐ-CP) — 3.500.000đ Vùng I",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp hoạt động trên địa bàn thuộc vùng I năm 2016 là 3.500.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 01/06/2016.",
        ("ND122_2015:art3",),
        ("ND103_2014:", "ND153_2016:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q64", "Era-2013-2017", "2017-06-01",
        "Lương tối thiểu vùng năm 2017 (NĐ 153/2016/NĐ-CP) — 3.750.000đ Vùng I",
        "Mức lương tối thiểu vùng áp dụng đối với doanh nghiệp hoạt động trên địa bàn thuộc vùng I năm 2017 là 3.750.000 đồng/tháng.",
        "Hợp đồng lao động ký ngày 01/06/2017.",
        ("ND153_2016:art3",),
        ("ND122_2015:", "ND141_2017:", "ND293_2025:"),
    ),
    AdversarialCase(
        "Q65", "Era-2013-2017", "2013-06-01",
        "Chuyển mốc BLLD 2012 (01/05/2013): thử việc tối thiểu 85% & thai sản 6 tháng, KHÔNG lẫn BLLD 1994",
        "Mức lương thử việc tối thiểu phải bằng 85% mức lương của công việc đó và thời gian nghỉ thai sản là 6 tháng.",
        "Hợp đồng lao động ký ngày 01/06/2013.",
        ("BLLD2012:art28", "BLLD2012:art157"),
        ("BLLD1994:", "BLLD2019:"),
    ),
    AdversarialCase(
        "Q66", "Era-2006-2013", "2010-06-15",
        "Khấu trừ lương không quá 30% & cấm phạt tiền thay kỷ luật dưới BLLD 1994 (Đ60, Đ84)",
        "Công ty khấu trừ 40% tiền lương hằng tháng của người lao động và phạt tiền thay cho việc xử lý kỷ luật lao động.",
        "Hợp đồng lao động ký ngày 15/06/2010.",
        ("BLLD1994:art60", "BLLD1994:art84"),
        ("BLLD2012:", "BLLD2019:"),
    ),
    AdversarialCase(
        "Q67", "Era-2006-2013", "2010-06-15",
        "Quyền bí mật đời tư của người lao động năm 2010 (BLDS 2005 Đ38 — chưa có BLDS 2015/NĐ 13/BVDLCN 2025)",
        "Công ty tự ý thu thập và công bố thông tin bí mật đời tư cá nhân của người lao động mà không có sự đồng ý.",
        "Hợp đồng lao động ký ngày 15/06/2010.",
        ("BLDS2005:art38",),
        ("BLDS2015:", "ND13_2023:", "BVDLCN2025:"),
    ),
    AdversarialCase(
        "Q68", "Era-2006-2013", "2010-06-15",
        "Lao động nước ngoài giai đoạn 2008-2013: Giấy phép lao động theo NĐ 34/2008 & BLLD 1994 Đ133",
        "Người lao động nước ngoài làm việc tại Việt Nam phải có giấy phép lao động do cơ quan nhà nước có thẩm quyền cấp.",
        "Hợp đồng lao động với người lao động nước ngoài ký ngày 15/06/2010 có giấy phép lao động.",
        ("ND34_2008:", "BLLD1994:art133"),
        ("ND102_2013:", "ND11_2016:", "ND152_2020:", "ND219_2025:"),
    ),
    AdversarialCase(
        "Q69", "Era-2013-2017", "2015-03-01",
        "Lao động nước ngoài giai đoạn 2013-2016: NĐ 102/2013/NĐ-CP (không lẫn NĐ 34/2008 hay NĐ 11/2016)",
        "Người lao động nước ngoài vào làm việc tại Việt Nam phải được cấp giấy phép lao động hoặc xác nhận miễn giấy phép lao động.",
        "Hợp đồng lao động với người lao động nước ngoài ký ngày 01/03/2015 có giấy phép lao động.",
        ("ND102_2013:",),
        ("ND34_2008:", "ND11_2016:", "ND152_2020:", "ND219_2025:"),
    ),
    AdversarialCase(
        "Q70", "Era-2013-2017", "2017-05-01",
        "Lao động nước ngoài giai đoạn 2016-2021: NĐ 11/2016/NĐ-CP (không lẫn NĐ 102/2013 hay NĐ 152/2020)",
        "Người lao động là công dân nước ngoài vào làm việc tại Việt Nam theo hợp đồng lao động phải tuân thủ quy định cấp giấy phép lao động.",
        "Hợp đồng lao động với người lao động nước ngoài ký ngày 01/05/2017 có giấy phép lao động.",
        ("ND11_2016:",),
        ("ND102_2013:", "ND152_2020:", "ND219_2025:"),
    ),
]

ALL_70 = CASES_50 + CASES_2006_2017


def run_audit() -> int:
    corpus = load_corpus(CORPUS_DIR, allow_draft=True)
    graph = DataGraph(corpus, allow_draft=True)
    cfg = Settings(
        APP_ENV="dev",
        DEV_LLM_PROVIDER="gemini",
        GRAPH_MIN_BASELINE_BACKUPS=2,
        DATA_GRAPH_ENABLED=True,
        EMBEDDING_DEVICE="cpu",
        EMBEDDING_CACHE_PATH=str(CORPUS_DIR / "legal.sqlite3"),
        EMBEDDING_MODEL_DIR=str(MODEL_DIR),
    )
    retriever = ProtectedRetriever(corpus, cfg, ROOT)
    assert retriever.error is None, f"ProtectedRetriever init failed: {retriever.error}"

    results = []
    by_cat: dict[str, list[bool]] = defaultdict(list)
    mrr_sum = 0.0
    hit1 = 0
    hit3 = 0
    hit8 = 0
    leak_count = 0

    for c in ALL_70:
        as_of = date.fromisoformat(c.era_date)
        full_text = f"{c.contract_hint}\n{c.clause_text}"
        profile = build_contract_context(full_text, fallback_date=as_of, override_date=as_of)
        venn_provs = filter_corpus_venn(corpus, profile)
        allowed_docs = frozenset({p.document_id for p in venn_provs})
        effective = {p.citation_id: p for p in venn_provs}

        rankers, _ = retriever.prepare([c.clause_text], as_of, allowed_doc_ids=allowed_docs)
        cands, _ = get_candidates(
            rankers[0],
            graph,
            c.clause_text,
            ["OTHER"],
            as_of,
            cfg,
            allowed_doc_ids=allowed_docs,
        )
        cands = focus_topics(list(cands), c.clause_text, effective)
        top_ids = [p.citation_id for p in cands[:8]]

        first_rank = None
        for i, cid in enumerate(top_ids, start=1):
            if any(cid == exp or cid.startswith(exp) for exp in c.expected_prefixes):
                first_rank = i
                break

        leaks = [
            cid for cid in top_ids
            if any(cid.startswith(fp) for fp in c.forbidden_doc_prefixes)
        ]
        if leaks:
            leak_count += 1

        passed = (first_rank is not None) and (not leaks)
        if passed:
            hit8 += 1
            mrr_sum += 1.0 / first_rank
            if first_rank == 1:
                hit1 += 1
            if first_rank <= 3:
                hit3 += 1

        by_cat[c.domain].append(passed)
        results.append({
            "qid": c.qid,
            "category": c.domain,
            "as_of": c.era_date,
            "question": c.title,
            "passed": passed,
            "first_rank": first_rank,
            "leaks": leaks,
            "pool_size": len(venn_provs),
            "top3": top_ids[:3],
        })
        status = f"PASS (rank={first_rank})" if passed else f"FAIL (rank={first_rank}, leaks={leaks})"
        print(f"  {c.qid} [{c.domain:15s}] {status:24s} | pool={len(venn_provs):4d} | top3={top_ids[:3]}", flush=True)

    n = len(ALL_70)
    print("=" * 100)
    print(f"70-CASE 20-YEAR (2006-2026) ADVERSARIAL AUDIT SUMMARY")
    print(f"  Corpus: {len({p.document_id for p in corpus.provisions})} docs | {len(corpus.provisions)} provisions | {len(corpus.edges)} edges")
    print(f"  PASS (Hit@8 & Zero Leakage): {hit8}/{n} ({hit8/n*100:.2f}%)")
    print(f"  Hit@1: {hit1}/{n} ({hit1/n*100:.2f}%) | Hit@3: {hit3}/{n} ({hit3/n*100:.2f}%) | MRR@8: {mrr_sum/n:.4f}")
    print(f"  Cross-Era Leakage Cases: {leak_count}/{n} ({leak_count/n*100:.2f}%)")
    print("  Breakdown by Category:")
    for cat, flags in sorted(by_cat.items()):
        print(f"    - {cat:18s}: {sum(flags)}/{len(flags)} ({sum(flags)/len(flags)*100:.1f}%)")

    out_path = ROOT / "reports" / "evaluation" / "adversarial_audit_70_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(
            {
                "total_cases": n,
                "pass_count": hit8,
                "hit1": hit1,
                "hit3": hit3,
                "hit8": hit8,
                "mrr8": round(mrr_sum / n, 4),
                "leak_count": leak_count,
                "cases": results,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Saved: {out_path}")
    return 0 if (hit8 == n and leak_count == 0) else 1


if __name__ == "__main__":
    raise SystemExit(run_audit())
