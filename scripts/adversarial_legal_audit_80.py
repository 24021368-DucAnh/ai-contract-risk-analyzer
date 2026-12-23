"""80-Case Near-Tier 2 Commercial & 20-Year (2006-2026) Adversarial Legal Audit for ACRA.

Extends `adversarial_legal_audit_70.ALL_70` with 10 commercial & specialized Tier-2 cases:
  - Q71: ND44_2013 (multi-employer BHXH / invalid contract 2013-2015)
  - Q72: ND45_2013 (working time / rest breaks 2013-2021)
  - Q73: ND49_2013 (wage scales & pay tables 2013-2021)
  - Q74: ND85_2015 (female worker menstruation 30m / nursing 60m breaks 2015-2021)
  - Q75: ND29_2019 (labor leasing license & deposit 2019-2021, zero ND55_2013 leak)
  - Q76: ND27_2014 (domestic worker contract protections 2014-2021)
  - Q77: ND73_2024 (statutory base salary 2,340,000 VND from 01/07/2024, zero ND24_2023/ND38_2019 leak)
  - Q78: TT25_2022 (free PPE personal protective equipment 2023-2026+)
  - Q79: TT06_2020 (strict OSH job categories 2020-2026+)
  - Q80: NQ05_2019 (Supreme People's Court Resolution on BHXH/BHYT/BHTN evasion)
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

from adversarial_legal_audit_50 import AdversarialCase
from adversarial_legal_audit_70 import ALL_70
from app.core.config import Settings
from app.legal.context_router import build_contract_context, filter_corpus_venn
from app.legal.corpus_loader import load_corpus
from app.legal.data_graph import DataGraph, get_candidates
from app.legal.protected_retriever import ProtectedRetriever
from app.legal.topic_candidates import focus_topics

CORPUS_DIR = ROOT / "data" / "legal_corpus_2018_2026"
MODEL_DIR = Path(r"D:\ACRA17\Work\Tu_B_review\admin_ce2e1ed\runtime\ait-dea33aa1ab339f38d66ae0a40e6c40e0a9249568")

CASES_TIER2: list[AdversarialCase] = [
    AdversarialCase(
        "Q71", "Tier2-Commercial", "2014-06-01",
        "HĐLĐ vô hiệu & đóng BHXH khi giao kết nhiều HĐLĐ giai đoạn 2013-2015 (NĐ 44/2013)",
        "Người lao động giao kết hợp đồng lao động với nhiều người sử dụng lao động phải tham gia bảo hiểm xã hội bắt buộc theo hợp đồng đầu tiên và quy trình xử lý hợp đồng lao động vô hiệu.",
        "Hợp đồng lao động ký ngày 01/06/2014.",
        ("ND44_2013:",),
        ("ND05_2015:", "ND145_2020:"),
    ),
    AdversarialCase(
        "Q72", "Tier2-Commercial", "2017-06-01",
        "Thời giờ làm việc, thời giờ nghỉ ngơi giai đoạn 2013-2021 (NĐ 45/2013)",
        "Thời giờ làm việc bình thường, thời giờ nghỉ giải lao tính vào thời giờ làm việc và thời giờ làm thêm giờ theo Nghị định 45/2013.",
        "Hợp đồng lao động ký ngày 01/06/2017.",
        ("ND45_2013:",),
        ("ND145_2020:",),
    ),
    AdversarialCase(
        "Q73", "Tier2-Commercial", "2018-06-01",
        "Nguyên tắc xây dựng thang lương, bảng lương và định mức lao động (NĐ 49/2013)",
        "Doanh nghiệp xây dựng thang lương, bảng lương và định mức lao động phải bảo đảm khoảng cách giữa các bậc lương và tham khảo ý kiến công đoàn cơ sở.",
        "Hợp đồng lao động ký ngày 01/06/2018.",
        ("ND49_2013:",),
        ("ND145_2020:",),
    ),
    AdversarialCase(
        "Q74", "Tier2-Commercial", "2019-06-15",
        "Chính sách lao động nữ: nghỉ hành kinh 30 phút & nuôi con dưới 12 tháng 60 phút (NĐ 85/2015)",
        "Lao động nữ trong thời gian hành kinh không được nghỉ 30 phút mỗi ngày và khi nuôi con dưới 12 tháng tuổi không được nghỉ 60 phút hưởng nguyên lương.",
        "Hợp đồng lao động với lao động nữ ký ngày 15/06/2019.",
        ("ND85_2015:",),
        ("ND145_2020:",),
    ),
    AdversarialCase(
        "Q75", "Tier2-Commercial", "2020-03-01",
        "Điều kiện cấp phép & ký quỹ doanh nghiệp cho thuê lại lao động 2019-2021 (NĐ 29/2019)",
        "Doanh nghiệp cho thuê lại lao động hoạt động không cần giấy phép và không thực hiện ký quỹ 2 tỷ đồng tại ngân hàng thương mại.",
        "Hợp đồng cho thuê lại lao động ký ngày 01/03/2020.",
        ("ND29_2019:",),
        ("ND55_2013:", "ND145_2020:"),
    ),
    AdversarialCase(
        "Q76", "Tier2-Commercial", "2018-06-01",
        "Quyền và nghĩa vụ lao động giúp việc gia đình giai đoạn 2014-2021 (NĐ 27/2014)",
        "Hợp đồng lao động với người giúp việc gia đình không cần lập thành văn bản và không được trả thêm tiền bảo hiểm xã hội, bảo hiểm y tế vào lương.",
        "Hợp đồng lao động giúp việc gia đình ký ngày 01/06/2018.",
        ("ND27_2014:",),
        ("ND145_2020:",),
    ),
    AdversarialCase(
        "Q77", "Tier2-Commercial", "2026-03-01",
        "Mức lương cơ sở 2.340.000đ làm căn cứ trần đóng BHXH 20 lần (NĐ 73/2024)",
        "Mức lương cơ sở áp dụng từ ngày 01/07/2024 là 2.340.000 đồng/tháng để tính mức trần 20 lần lương cơ sở đóng bảo hiểm xã hội và trợ cấp một lần khi sinh con.",
        "Hợp đồng lao động ký ngày 01/03/2026 có điều khoản mức lương cơ sở và chế độ BHXH.",
        ("ND73_2024:",),
        ("ND24_2023:", "ND38_2019:"),
    ),
    AdversarialCase(
        "Q78", "Tier2-Commercial", "2026-03-01",
        "Chế độ trang cấp phương tiện bảo vệ cá nhân miễn phí theo TT 25/2022/TT-BLĐTBXH",
        "Người sử dụng lao động phải trang cấp phương tiện bảo vệ cá nhân đạt chuẩn, không được phát tiền thay cho hiện vật và không thu tiền của người lao động.",
        "Hợp đồng lao động ký ngày 01/03/2026 có điều khoản tai nạn lao động, khám sức khỏe định kỳ và phương tiện bảo vệ cá nhân.",
        ("TT25_2022:", "ATVSLD2015:art23"),
        (),
    ),
    AdversarialCase(
        "Q79", "Tier2-Commercial", "2026-03-01",
        "Danh mục công việc có yêu cầu nghiêm ngặt về ATVSLĐ theo TT 06/2020/TT-BLĐTBXH",
        "Người lao động làm công việc có yêu cầu nghiêm ngặt về an toàn, vệ sinh lao động trong không gian hạn chế hoặc vận hành thiết bị áp lực phải được huấn luyện và cấp thẻ an toàn.",
        "Hợp đồng lao động ký ngày 01/03/2026 làm việc trong môi trường độc hại, nguy hiểm và huấn luyện an toàn lao động.",
        ("TT06_2020:", "ATVSLD2015:art14"),
        (),
    ),
    AdversarialCase(
        "Q80", "Tier2-Commercial", "2026-03-01",
        "Trách nhiệm hình sự về tội gian lận, trốn đóng BHXH/BHYT/BHTN (NQ 05/2019/NQ-HĐTP)",
        "Doanh nghiệp cố tình trốn đóng bảo hiểm xã hội, bảo hiểm y tế, bảo hiểm thất nghiệp cho người lao động trong thời gian dài bằng thủ đoạn gian dối.",
        "Hợp đồng lao động ký ngày 01/03/2026 có điều khoản xử phạt vi phạm hành chính và trốn đóng bảo hiểm.",
        ("NQ05_2019:",),
        (),
    ),
]

ALL_80 = ALL_70 + CASES_TIER2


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
    hit1 = hit3 = hit8 = leak_count = 0

    for c in ALL_80:
        as_of = date.fromisoformat(c.era_date)
        full_text = f"{c.contract_hint}\n{c.clause_text}"
        profile = build_contract_context(full_text, fallback_date=as_of, override_date=as_of)
        venn_provs = filter_corpus_venn(corpus, profile)
        allowed_docs = frozenset({p.document_id for p in venn_provs})
        effective = {p.citation_id: p for p in venn_provs}

        rankers, _ = retriever.prepare([c.clause_text], as_of, allowed_doc_ids=allowed_docs)
        cands, _ = get_candidates(rankers[0], graph, c.clause_text, ["OTHER"], as_of, cfg, allowed_doc_ids=allowed_docs)
        cands = focus_topics(list(cands), c.clause_text, effective)
        top_ids = [p.citation_id for p in cands[:8]]

        first_rank = None
        for i, cid in enumerate(top_ids, start=1):
            if any(cid == exp or cid.startswith(exp) for exp in c.expected_prefixes):
                first_rank = i
                break

        leaks = [cid for cid in top_ids if any(cid.startswith(fp) for fp in c.forbidden_doc_prefixes)]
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
            "qid": c.qid, "category": c.domain, "as_of": c.era_date, "question": c.title,
            "passed": passed, "first_rank": first_rank, "leaks": leaks,
            "pool_size": len(venn_provs), "top3": top_ids[:3],
        })
        status = f"PASS (rank={first_rank})" if passed else f"FAIL (rank={first_rank}, leaks={leaks})"
        if c.qid >= "Q71" or not passed:
            print(f"  {c.qid} [{c.domain:16s}] {status:24s} | pool={len(venn_provs):4d} | top3={top_ids[:3]}", flush=True)

    n = len(ALL_80)
    print("=" * 100)
    print("80-CASE NEAR-TIER 2 & 20-YEAR (2006-2026) ADVERSARIAL AUDIT SUMMARY")
    print(f"  Corpus: {len({p.document_id for p in corpus.provisions})} docs | {len(corpus.provisions)} provisions | {len(corpus.edges)} edges")
    print(f"  PASS (Hit@8 & Zero Leakage): {hit8}/{n} ({hit8/n*100:.2f}%)")
    print(f"  Hit@1: {hit1}/{n} ({hit1/n*100:.2f}%) | Hit@3: {hit3}/{n} ({hit3/n*100:.2f}%) | MRR@8: {mrr_sum/n:.4f}")
    print(f"  Cross-Era Leakage Cases: {leak_count}/{n} ({leak_count/n*100:.2f}%)")
    for cat, flags in sorted(by_cat.items()):
        print(f"    - {cat:18s}: {sum(flags)}/{len(flags)} ({sum(flags)/len(flags)*100:.1f}%)")

    out_path = ROOT / "reports" / "evaluation" / "adversarial_audit_80_results.json"
    out_path.write_text(
        json.dumps({"total_cases": n, "pass_count": hit8, "hit1": hit1, "hit3": hit3, "hit8": hit8, "mrr8": round(mrr_sum / n, 4), "leak_count": leak_count, "cases": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved: {out_path}")
    return 0 if (hit8 == n and leak_count == 0) else 1


if __name__ == "__main__":
    raise SystemExit(run_audit())
