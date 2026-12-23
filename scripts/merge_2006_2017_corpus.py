"""Merge all 34 verified 2006-2017 official Vietnamese labor statutes into the ACRA Single Source of Truth.

Steps:
  1. Preserves all 7,576 existing 2018-2026 provisions untouched and appends deduplicated 2006-2017 provisions (NFC).
  2. Updates label_map.yaml using ONLY the 12 frozen CLAUSE_LABELS with crisp discriminative weights.
  3. Appends verified Data Graph REPLACES / GUIDES / AMENDS edges (strictly checking non-overlapping dates & existence).
  4. Updates registry.yaml and manifest.yaml SHA-256 checksums.
  5. Validates via `load_corpus` + `validate_corpus`.
  6. Runs `incremental_atomic_index_update` so `legal.sqlite3` encodes ONLY the newly added provisions via ONNX.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.clause.taxonomy import CLAUSE_LABELS
from app.legal.corpus_loader import load_corpus
from app.legal.corpus_validator import validate_corpus
from app.legal.pipeline_de import incremental_atomic_index_update
from app.legal.semantic import Encoder

CORPUS_DIR = ROOT / "data" / "legal_corpus_2018_2026"
INGESTED_DIR = CORPUS_DIR / "ingested_2006_2017"
MODEL_DIR = Path(r"D:\ACRA17\Work\Tu_B_review\admin_ce2e1ed\runtime\ait-dea33aa1ab339f38d66ae0a40e6c40e0a9249568")

ALLOWED_LABELS = set(CLAUSE_LABELS)

# Doc-level primary label routing for 2006-2017 statutes (strictly using the 12 frozen CLAUSE_LABELS)
DOC_DEFAULT_LABELS: dict[str, list[tuple[str, float]]] = {
    "ND118_2005": [("COMPENSATION_BENEFITS", 0.88)],
    "ND94_2006": [("COMPENSATION_BENEFITS", 0.88)],
    "ND03_2006": [("COMPENSATION_BENEFITS", 0.90)],
    "ND167_2007": [("COMPENSATION_BENEFITS", 0.90)],
    "ND168_2007": [("COMPENSATION_BENEFITS", 0.90)],
    "ND110_2008": [("COMPENSATION_BENEFITS", 0.90)],
    "ND111_2008": [("COMPENSATION_BENEFITS", 0.90)],
    "ND97_2009": [("COMPENSATION_BENEFITS", 0.90)],
    "ND98_2009": [("COMPENSATION_BENEFITS", 0.90)],
    "ND108_2010": [("COMPENSATION_BENEFITS", 0.90)],
    "ND107_2010": [("COMPENSATION_BENEFITS", 0.90)],
    "ND70_2011": [("COMPENSATION_BENEFITS", 0.90)],
    "ND103_2012": [("COMPENSATION_BENEFITS", 0.90)],
    "ND182_2013": [("COMPENSATION_BENEFITS", 0.90)],
    "ND103_2014": [("COMPENSATION_BENEFITS", 0.90)],
    "ND122_2015": [("COMPENSATION_BENEFITS", 0.90)],
    "ND153_2016": [("COMPENSATION_BENEFITS", 0.90)],
    "ND114_2002": [("COMPENSATION_BENEFITS", 0.82)],
    "ND195_1994": [("WORKING_TIME", 0.84), ("LEAVE", 0.80)],
    "ND109_2002": [("WORKING_TIME", 0.82), ("LEAVE", 0.78)],
    "ND41_1995": [("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.84)],
    "ND33_2003": [("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.82)],
    "BHXH2006": [("INSURANCE_SAFETY", 0.78)],
    "ND152_2006": [("INSURANCE_SAFETY", 0.76)],
    "ND127_2008": [("INSURANCE_SAFETY", 0.80), ("TERMINATION", 0.74)],
    "ND34_2008": [("JOB_INFO", 0.82), ("CONTRACT_TERM", 0.80)],
    "ND102_2013": [("JOB_INFO", 0.82), ("CONTRACT_TERM", 0.80)],
    "ND11_2016": [("JOB_INFO", 0.82), ("CONTRACT_TERM", 0.80)],
    "ND113_2004": [("EMPLOYER_RIGHTS_OBLIGATIONS", 0.76)],
    "ND47_2010": [("EMPLOYER_RIGHTS_OBLIGATIONS", 0.76)],
    "BLDS2005": [("EMPLOYER_RIGHTS_OBLIGATIONS", 0.78), ("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.74)],
    "BLLD2006_AMD": [("EMPLOYER_RIGHTS_OBLIGATIONS", 0.74)],
}

# Keyword-guided label boost rules for multi-topic laws (BLLD1994, ND44_2003, BHXH2006)
KEYWORD_LABELS: tuple[tuple[str, re.Pattern[str], float], ...] = (
    ("CONTRACT_TERM", re.compile(r"\b(?:hợp đồng lao động|loại hợp đồng|thử việc|làm thử|xác định thời hạn|mùa vụ|tạm hoãn)\b", re.I), 0.84),
    ("COMPENSATION_BENEFITS", re.compile(r"\b(?:tiền lương|mức lương|lương tối thiểu|làm thêm giờ|thưởng|trả lương|khấu trừ lương|làm việc ban đêm)\b", re.I), 0.84),
    ("WORKING_TIME", re.compile(r"\b(?:thời giờ làm việc|làm thêm giờ|giờ làm việc|ca đêm|nghỉ giữa ca|nghỉ hàng tuần)\b", re.I), 0.84),
    ("LEAVE", re.compile(r"\b(?:nghỉ hàng năm|nghỉ phép|nghỉ lễ|thai sản|nghỉ trước và sau khi sinh|nghỉ việc riêng|nghỉ không hưởng lương)\b", re.I), 0.86),
    ("INSURANCE_SAFETY", re.compile(r"\b(?:bảo hiểm xã hội|bảo hiểm thất nghiệp|bảo hiểm y tế|an toàn lao động|vệ sinh lao động|tai nạn lao động|bệnh nghề nghiệp|bảo hộ)\b", re.I), 0.84),
    ("TERMINATION", re.compile(r"\b(?:chấm dứt hợp đồng|đơn phương chấm dứt|báo trước|trợ cấp thôi việc|trợ cấp mất việc|sa thải)\b", re.I), 0.86),
    ("EMPLOYEE_OBLIGATIONS_DISCIPLINE", re.compile(r"\b(?:kỷ luật lao động|nội quy lao động|bồi thường thiệt hại|phạt tiền|cắt lương|trách nhiệm vật chất|bí mật)\b", re.I), 0.84),
    ("TRAINING", re.compile(r"\b(?:học nghề|đào tạo nghề|chi phí đào tạo|tập nghề)\b", re.I), 0.82),
    ("WORKING_CONDITIONS", re.compile(r"\b(?:lao động nữ|chưa thành niên|người tàn tật|lao động cao tuổi|nặng nhọc|độc hại|nguy hiểm|thai nghén|nuôi con nhỏ)\b", re.I), 0.82),
    ("JOB_INFO", re.compile(r"\b(?:công việc phải làm|địa điểm làm việc|giấy phép lao động|người nước ngoài|điều chuyển)\b", re.I), 0.80),
)

# High-precision curated boosts for critical 2006-2017 statutory articles
CURATED_BOOSTS: dict[str, list[tuple[str, float]]] = {
    # BLLD1994 key landmarks
    "BLLD1994:art27": [("CONTRACT_TERM", 0.94)],
    "BLLD1994:art29": [("JOB_INFO", 0.92), ("CONTRACT_TERM", 0.90)],
    "BLLD1994:art32": [("CONTRACT_TERM", 0.96), ("COMPENSATION_BENEFITS", 0.95)],  # Probation 70%!
    "BLLD1994:art34": [("JOB_INFO", 0.90), ("EMPLOYER_RIGHTS_OBLIGATIONS", 0.88)],
    "BLLD1994:art36": [("TERMINATION", 0.92)],
    "BLLD1994:art37": [("TERMINATION", 0.95)],
    "BLLD1994:art38": [("TERMINATION", 0.95)],
    "BLLD1994:art42": [("TERMINATION", 0.95), ("COMPENSATION_BENEFITS", 0.90)],  # Severance allowance
    "BLLD1994:art56": [("COMPENSATION_BENEFITS", 0.94)],  # Minimum wage principle
    "BLLD1994:art59": [("COMPENSATION_BENEFITS", 0.92)],
    "BLLD1994:art60": [("COMPENSATION_BENEFITS", 0.94), ("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.92)],  # Wage deduction 30%
    "BLLD1994:art61": [("COMPENSATION_BENEFITS", 0.94), ("WORKING_TIME", 0.92)],  # Overtime pay 150/200/300%
    "BLLD1994:art68": [("WORKING_TIME", 0.95)],  # 8h/day, 48h/week
    "BLLD1994:art69": [("WORKING_TIME", 0.95)],  # Overtime caps
    "BLLD1994:art74": [("LEAVE", 0.95)],  # Annual leave 12/14/16 days
    "BLLD1994:art84": [("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.95)],  # Discipline forms
    "BLLD1994:art85": [("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.94), ("TERMINATION", 0.92)],  # Dismissal grounds
    "BLLD1994:art111": [("WORKING_CONDITIONS", 0.94), ("TERMINATION", 0.92)],  # Pregnant worker protection
    "BLLD1994:art114": [("LEAVE", 0.96), ("WORKING_CONDITIONS", 0.95)],  # 4-month maternity leave!
    "BLLD1994:art115": [("WORKING_CONDITIONS", 0.92), ("LEAVE", 0.90)],
    "BLLD1994:art119": [("WORKING_CONDITIONS", 0.92)],  # Minor workers
    "BLLD1994:art120": [("WORKING_CONDITIONS", 0.92)],
    "BLLD1994:art123": [("WORKING_CONDITIONS", 0.92)],  # Elderly workers
    "BLLD1994:art133": [("JOB_INFO", 0.94), ("CONTRACT_TERM", 0.92)],  # Foreign workers work permit
    "BLLD1994:art141": [("INSURANCE_SAFETY", 0.94)],  # Social insurance
    # BHXH2006 key landmarks
    "BHXH2006:art2:cl1": [("INSURANCE_SAFETY", 0.94)],
    "BHXH2006:art31:cl1": [("LEAVE", 0.96), ("INSURANCE_SAFETY", 0.94)],  # 4-month maternity under BHXH 2006
    "BHXH2006:art80": [("INSURANCE_SAFETY", 0.94)],  # BHTN
    "BHXH2006:art81": [("INSURANCE_SAFETY", 0.94)],  # BHTN eligibility
    "BHXH2006:art91:cl1": [("INSURANCE_SAFETY", 0.92), ("COMPENSATION_BENEFITS", 0.90)],
    "BHXH2006:art92:cl1": [("INSURANCE_SAFETY", 0.92), ("COMPENSATION_BENEFITS", 0.90)],
    # BLDS2005 privacy
    "BLDS2005:art38:cl1": [("EMPLOYER_RIGHTS_OBLIGATIONS", 0.94), ("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.90)],
    "BLDS2005:art38:cl2": [("EMPLOYER_RIGHTS_OBLIGATIONS", 0.94)],
    # Key min-wage rate clauses (domestic + FDI + unified)
    "ND118_2005:art1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND94_2006:art1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND03_2006:art1:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND167_2007:art2:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND168_2007:art1:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND110_2008:art2:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND111_2008:art1:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND97_2009:art2:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND98_2009:art1:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND108_2010:art2:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND107_2010:art1:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND70_2011:art2:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND103_2012:art3:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND182_2013:art3:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND103_2014:art3:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND122_2015:art3:cl1": [("COMPENSATION_BENEFITS", 0.96)],
    "ND153_2016:art3:cl1": [("COMPENSATION_BENEFITS", 0.96)],
}

# Candidate verified Data Graph edges: (from_cid, to_cid, edge_type)
# Only emitted if BOTH endpoints exist AND (for REPLACES) target.effective_to < source.effective_from.
CANDIDATE_EDGES: list[tuple[str, str, str]] = [
    # BLLD2012 REPLACES BLLD1994 (core structural equivalence across eras)
    ("BLLD2012:art15", "BLLD1994:art26", "REPLACES"),
    ("BLLD2012:art22:cl1", "BLLD1994:art27", "REPLACES"),
    ("BLLD2012:art23:cl1", "BLLD1994:art29", "REPLACES"),
    ("BLLD2012:art27:cl1", "BLLD1994:art32", "REPLACES"),
    ("BLLD2012:art28", "BLLD1994:art32", "REPLACES"),
    ("BLLD2012:art31:cl1", "BLLD1994:art34", "REPLACES"),
    ("BLLD2012:art36:cl1", "BLLD1994:art36", "REPLACES"),
    ("BLLD2012:art37:cl1", "BLLD1994:art37", "REPLACES"),
    ("BLLD2012:art38:cl1", "BLLD1994:art38", "REPLACES"),
    ("BLLD2012:art48:cl1", "BLLD1994:art42", "REPLACES"),
    ("BLLD2012:art91:cl1", "BLLD1994:art56", "REPLACES"),
    ("BLLD2012:art97:cl1", "BLLD1994:art61", "REPLACES"),
    ("BLLD2012:art101:cl1", "BLLD1994:art60", "REPLACES"),
    ("BLLD2012:art104:cl1", "BLLD1994:art68", "REPLACES"),
    ("BLLD2012:art106:cl2", "BLLD1994:art69", "REPLACES"),
    ("BLLD2012:art111:cl1", "BLLD1994:art74", "REPLACES"),
    ("BLLD2012:art125", "BLLD1994:art84", "REPLACES"),
    ("BLLD2012:art126", "BLLD1994:art85", "REPLACES"),
    ("BLLD2012:art155:cl1", "BLLD1994:art111", "REPLACES"),
    ("BLLD2012:art157:cl1", "BLLD1994:art114", "REPLACES"),
    ("BLLD2012:art163:cl1", "BLLD1994:art119", "REPLACES"),
    ("BLLD2012:art166:cl1", "BLLD1994:art123", "REPLACES"),
    ("BLLD2012:art169:cl1", "BLLD1994:art133", "REPLACES"),
    # BHXH2014 REPLACES BHXH2006
    ("BHXH2014:art2:cl1", "BHXH2006:art2:cl1", "REPLACES"),
    ("BHXH2014:art34:cl1", "BHXH2006:art31:cl1", "REPLACES"),
    ("BHXH2014:art85:cl1", "BHXH2006:art91:cl1", "REPLACES"),
    ("BHXH2014:art86:cl1", "BHXH2006:art92:cl1", "REPLACES"),
    # BLDS2015 REPLACES BLDS2005
    ("BLDS2015:art38:cl2", "BLDS2005:art38:cl1", "REPLACES"),
    # Domestic & Unified Minimum Wage REPLACES chain (2005 -> 2018)
    ("ND141_2017:art3:cl1", "ND153_2016:art3:cl1", "REPLACES"),
    ("ND153_2016:art3:cl1", "ND122_2015:art3:cl1", "REPLACES"),
    ("ND122_2015:art3:cl1", "ND103_2014:art3:cl1", "REPLACES"),
    ("ND103_2014:art3:cl1", "ND182_2013:art3:cl1", "REPLACES"),
    ("ND182_2013:art3:cl1", "ND103_2012:art3:cl1", "REPLACES"),
    ("ND103_2012:art3:cl1", "ND70_2011:art2:cl1", "REPLACES"),
    ("ND70_2011:art2:cl1", "ND108_2010:art2:cl1", "REPLACES"),
    ("ND108_2010:art2:cl1", "ND97_2009:art2:cl1", "REPLACES"),
    ("ND97_2009:art2:cl1", "ND110_2008:art2:cl1", "REPLACES"),
    ("ND110_2008:art2:cl1", "ND167_2007:art2:cl1", "REPLACES"),
    ("ND167_2007:art2:cl1", "ND94_2006:art1", "REPLACES"),
    ("ND94_2006:art1", "ND118_2005:art1", "REPLACES"),
    # FDI Minimum Wage REPLACES chain (2006 -> 2011 unification into ND70_2011)
    ("ND70_2011:art2:cl1", "ND107_2010:art1:cl1", "REPLACES"),
    ("ND107_2010:art1:cl1", "ND98_2009:art1:cl1", "REPLACES"),
    ("ND98_2009:art1:cl1", "ND111_2008:art1:cl1", "REPLACES"),
    ("ND111_2008:art1:cl1", "ND168_2007:art1:cl1", "REPLACES"),
    ("ND168_2007:art1:cl1", "ND03_2006:art1:cl1", "REPLACES"),
    # Foreign workers REPLACES chain (2008 -> 2021)
    ("ND152_2020:art1", "ND11_2016:art1", "REPLACES"),
    ("ND11_2016:art1", "ND102_2013:art1", "REPLACES"),
    ("ND102_2013:art1", "ND34_2008:art1:cl1", "REPLACES"),
    # Sanctions REPLACES chain (2004 -> 2013)
    ("ND95_2013:art13:cl2", "ND47_2010:art1:cl1", "REPLACES"),
    ("ND47_2010:art1:cl1", "ND113_2004:art1:cl1", "REPLACES"),
    # Insurance & Discipline implementing decrees REPLACES
    ("ND115_2015:art1", "ND152_2006:art1", "REPLACES"),
    ("ND28_2015:art1", "ND127_2008:art1", "REPLACES"),
    ("ND05_2015:art1", "ND41_1995:art1:cl1", "REPLACES"),
    # Intra-era GUIDES edges (activate helpful companion decrees via 1-hop Data Graph!)
    ("ND44_2003:art1", "BLLD1994:art27", "GUIDES"),
    ("ND44_2003:art7:cl1", "BLLD1994:art32", "GUIDES"),
    ("ND44_2003:art14:cl1", "BLLD1994:art42", "GUIDES"),
    ("ND114_2002:art1", "BLLD1994:art56", "GUIDES"),
    ("ND114_2002:art10:cl1", "BLLD1994:art61", "GUIDES"),
    ("ND195_1994:art1", "BLLD1994:art68", "GUIDES"),
    ("ND195_1994:art6:cl1", "BLLD1994:art74", "GUIDES"),
    ("ND41_1995:art1:cl1", "BLLD1994:art84", "GUIDES"),
    ("ND152_2006:art1", "BHXH2006:art2:cl1", "GUIDES"),
    ("ND127_2008:art1", "BHXH2006:art80", "GUIDES"),
    ("ND34_2008:art1:cl1", "BLLD1994:art133", "GUIDES"),
    ("ND102_2013:art1", "BLLD2012:art169:cl1", "GUIDES"),
    ("ND11_2016:art1", "BLLD2012:art169:cl1", "GUIDES"),
    ("ND109_2002:art1:cl1", "ND195_1994:art1", "AMENDS"),
    ("ND33_2003:art1:cl1", "ND41_1995:art1:cl1", "AMENDS"),
    ("BLLD2006_AMD:art1:cl1", "BLLD1994:art157", "AMENDS"),
]


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    prov_path = CORPUS_DIR / "provisions.jsonl"
    edges_path = CORPUS_DIR / "edges.jsonl"
    label_path = CORPUS_DIR / "label_map.yaml"
    manifest_path = CORPUS_DIR / "manifest.yaml"
    registry_path = CORPUS_DIR / "registry.yaml"

    # 1. Load existing provisions untouched
    existing_lines = [ln for ln in prov_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    existing_rows = [json.loads(ln) for ln in existing_lines]
    by_cid: dict[str, dict] = {r["citation_id"]: r for r in existing_rows}
    initial_count = len(existing_rows)

    # Load all 34 new 2006-2017 JSONL files
    new_rows: list[dict] = []
    new_doc_counts: dict[str, int] = {}
    for f in sorted(INGESTED_DIR.glob("*.jsonl")):
        for raw_ln in f.read_text(encoding="utf-8").splitlines():
            if not raw_ln.strip():
                continue
            row = json.loads(raw_ln)
            row["content"] = unicodedata.normalize("NFC", str(row["content"])).strip()
            row["document_name"] = unicodedata.normalize("NFC", str(row["document_name"])).strip()
            cid = row["citation_id"]
            if cid in by_cid:
                continue
            by_cid[cid] = row
            new_rows.append(row)
            new_doc_counts[row["document_id"]] = new_doc_counts.get(row["document_id"], 0) + 1

    print(f"[1/6] Existing provisions: {initial_count} | Appending {len(new_rows)} new 2006-2017 provisions across {len(new_doc_counts)} docs.")
    if new_rows:
        with prov_path.open("a", encoding="utf-8", newline="\n") as fh:
            for r in new_rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 2. Update label_map.yaml (ONLY the 12 frozen CLAUSE_LABELS)
    label_map: dict[str, dict[str, float]] = yaml.safe_load(label_path.read_text(encoding="utf-8")) or {}
    added_label_entries = 0

    def _add_lbl(lbl: str, cid: str, w: float) -> None:
        nonlocal added_label_entries
        assert lbl in ALLOWED_LABELS, f"Invalid label: {lbl}"
        bucket = label_map.setdefault(lbl, {})
        if cid not in bucket or w > bucket[cid]:
            if cid not in bucket:
                added_label_entries += 1
            bucket[cid] = round(float(w), 2)

    for r in new_rows:
        cid = r["citation_id"]
        did = r["document_id"]
        txt = r["content"]
        # Default doc labels
        for lbl, w in DOC_DEFAULT_LABELS.get(did, ()):
            _add_lbl(lbl, cid, w)
        # Keyword routing for multi-topic statutes (BLLD1994, ND44_2003, BHXH2006, ND152_2006, ND113_2004, ND47_2010)
        if did in ("BLLD1994", "ND44_2003", "BHXH2006", "ND152_2006", "ND113_2004", "ND47_2010"):
            matched_any = False
            for lbl, pat, w in KEYWORD_LABELS:
                if pat.search(txt):
                    _add_lbl(lbl, cid, w)
                    matched_any = True
            if not matched_any and did == "BLLD1994":
                _add_lbl("EMPLOYER_RIGHTS_OBLIGATIONS", cid, 0.72)

    # Apply high-precision curated boosts
    for cid, pairs in CURATED_BOOSTS.items():
        if cid in by_cid:
            for lbl, w in pairs:
                _add_lbl(lbl, cid, w)

    label_path.write_text(
        yaml.safe_dump(label_map, allow_unicode=True, sort_keys=True),
        encoding="utf-8",
    )
    print(f"[2/6] Updated label_map.yaml (+{added_label_entries} entries, labels={len(label_map)}).")

    # 3. Append verified Data Graph edges
    existing_edges = [json.loads(ln) for ln in edges_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    edge_keys = {(e["from_citation_id"], e["to_citation_id"], e["edge_type"]) for e in existing_edges}
    added_edges = 0
    skipped_edges = []
    for frm, to, etype in CANDIDATE_EDGES:
        if (frm, to, etype) in edge_keys:
            continue
        if frm not in by_cid or to not in by_cid:
            skipped_edges.append((frm, to, etype, "missing_endpoint"))
            continue
        if etype == "REPLACES":
            p_src, p_tgt = by_cid[frm], by_cid[to]
            src_from = date.fromisoformat(p_src["effective_from"])
            tgt_to = date.fromisoformat(p_tgt["effective_to"]) if p_tgt.get("effective_to") else None
            if tgt_to is None or tgt_to >= src_from:
                skipped_edges.append((frm, to, etype, f"overlap tgt_to={tgt_to} vs src_from={src_from}"))
                continue
        existing_edges.append({
            "from_citation_id": frm,
            "to_citation_id": to,
            "edge_type": etype,
            "origin": "MANUAL",
        })
        edge_keys.add((frm, to, etype))
        added_edges += 1

    edges_path.write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in existing_edges) + "\n",
        encoding="utf-8",
    )
    print(f"[3/6] Updated edges.jsonl: +{added_edges} edges (total={len(existing_edges)}). Skipped: {len(skipped_edges)}")
    if skipped_edges:
        for s_item in skipped_edges[:10]:
            print("    skipped:", s_item)

    # 4. Update registry.yaml with era_2006_2017_historical cluster
    reg = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    reg_existing_ids = {d["document_id"] for cl in reg.get("clusters", []) for d in cl.get("documents", [])}
    new_reg_docs = []
    for did in sorted(new_doc_counts):
        if did in reg_existing_ids:
            continue
        sample_row = next(r for r in by_cid.values() if r["document_id"] == did)
        new_reg_docs.append({
            "document_id": did,
            "official_number": sample_row["version"],
            "document_name": sample_row["document_name"],
            "effective_from": sample_row["effective_from"],
            "effective_to": sample_row["effective_to"],
            "status": "ingested",
            "provisions_count": new_doc_counts[did],
        })
    if new_reg_docs:
        reg["clusters"].append({
            "cluster_id": "era_2006_2017_historical",
            "title": "Khung pháp luật lao động giai đoạn lịch sử 2006–2017 (BLLĐ 1994, BHXH 2006, chuỗi LTT vùng VN/FDI, LĐNN & Xử phạt)",
            "documents": new_reg_docs,
        })
        reg["coverage_period"] = "2006-01-01 to 2027-02-28 (20-year multi-era)"
        registry_path.write_text(yaml.safe_dump(reg, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"[4/6] Updated registry.yaml (+{len(new_reg_docs)} historical documents).")

    # Update manifest.yaml checksums (preserve corpus_version & graph_version compatibility)
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    manifest["checksums"] = {
        "edges.jsonl": _sha256_file(edges_path),
        "label_map.yaml": _sha256_file(label_path),
        "provisions.jsonl": _sha256_file(prov_path),
    }
    manifest_path.write_text(yaml.safe_dump(manifest, allow_unicode=True, sort_keys=True), encoding="utf-8")
    print("[4/6] Synced manifest.yaml SHA-256 checksums.")

    # 5. Full corpus validation
    corpus = load_corpus(CORPUS_DIR, allow_draft=True)
    validate_corpus(corpus)
    all_docs = {p.document_id for p in corpus.provisions}
    print(f"[5/6] VALIDATED CORPUS: {len(all_docs)} documents | {len(corpus.provisions)} provisions | {len(corpus.edges)} edges!")

    # 6. Incremental atomic ONNX vector index update
    print(f"[6/6] Running incremental ONNX vector update on {CORPUS_DIR / 'legal.sqlite3'} ...", flush=True)
    enc = Encoder(MODEL_DIR, cuda=False)
    stats = incremental_atomic_index_update(CORPUS_DIR, CORPUS_DIR / "legal.sqlite3", enc)
    db_mb = (CORPUS_DIR / "legal.sqlite3").stat().st_size / (1024 * 1024)
    print(f"[6/6] SQLite ONNX index synced! stats={stats} | size={db_mb:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
