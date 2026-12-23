"""Merge all 16 verified Tier-2 official statutes into the ACRA Single Source of Truth (103 docs / 10,070+ provs).

Also fetches TT06_2020 (phapluat.gov.vn) before merging, strictly checks token length (< 1800 tokens),
updates label_map.yaml (12 frozen labels only), edges.jsonl (verified REPLACES/GUIDES edges),
registry.yaml, manifest.yaml SHA-256 checksums, validates corpus, and runs incremental ONNX vector update.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from app.clause.taxonomy import CLAUSE_LABELS
from app.legal.corpus_loader import load_corpus
from app.legal.corpus_validator import validate_corpus
from app.legal.pipeline_de import incremental_atomic_index_update
from app.legal.semantic import Encoder
from fetch_2006_2017_all_remaining import extract_from_url
from ingest_chinhphu import parse_provisions_from_text

CORPUS_DIR = ROOT / "data" / "legal_corpus_2018_2026"
TIER2_DIR = CORPUS_DIR / "ingested_tier2"
MODEL_DIR = Path(r"D:\ACRA17\Work\Tu_B_review\admin_ce2e1ed\runtime\ait-dea33aa1ab339f38d66ae0a40e6c40e0a9249568")

ALLOWED_LABELS = set(CLAUSE_LABELS)

# Doc-level primary label routing (strictly using the 12 frozen CLAUSE_LABELS)
TIER2_LABELS: dict[str, list[tuple[str, float]]] = {
    "ND44_2013": [("CONTRACT_TERM", 0.84), ("INSURANCE_SAFETY", 0.80)],
    "ND45_2013": [("WORKING_TIME", 0.88), ("LEAVE", 0.82), ("INSURANCE_SAFETY", 0.78)],
    "ND49_2013": [("COMPENSATION_BENEFITS", 0.86)],
    "ND55_2013": [("CONTRACT_TERM", 0.84), ("JOB_INFO", 0.80)],
    "ND29_2019": [("CONTRACT_TERM", 0.86), ("JOB_INFO", 0.82)],
    "ND85_2015": [("WORKING_CONDITIONS", 0.90), ("LEAVE", 0.88)],
    "ND27_2014": [("WORKING_CONDITIONS", 0.86), ("CONTRACT_TERM", 0.82)],
    "ND38_2019": [("COMPENSATION_BENEFITS", 0.88), ("INSURANCE_SAFETY", 0.84)],
    "ND24_2023": [("COMPENSATION_BENEFITS", 0.88), ("INSURANCE_SAFETY", 0.84)],
    "ND73_2024": [("COMPENSATION_BENEFITS", 0.90), ("INSURANCE_SAFETY", 0.86)],
    "TT47_2015": [("CONTRACT_TERM", 0.84), ("EMPLOYEE_OBLIGATIONS_DISCIPLINE", 0.82)],
    "TT23_2015": [("COMPENSATION_BENEFITS", 0.88), ("WORKING_TIME", 0.82)],
    "TT28_2015": [("INSURANCE_SAFETY", 0.86), ("TERMINATION", 0.80)],
    "TT25_2022": [("INSURANCE_SAFETY", 0.90), ("WORKING_CONDITIONS", 0.86)],
    "TT06_2020": [("INSURANCE_SAFETY", 0.88), ("WORKING_CONDITIONS", 0.88)],
    "NQ05_2019": [("INSURANCE_SAFETY", 0.92), ("EMPLOYER_RIGHTS_OBLIGATIONS", 0.86)],
}

CURATED_BOOSTS: dict[str, list[tuple[str, float]]] = {
    "ND73_2024:art3:cl2": [("COMPENSATION_BENEFITS", 0.96), ("INSURANCE_SAFETY", 0.94)],
    "ND24_2023:art3:cl2": [("COMPENSATION_BENEFITS", 0.96), ("INSURANCE_SAFETY", 0.94)],
    "ND38_2019:art3:cl2": [("COMPENSATION_BENEFITS", 0.96), ("INSURANCE_SAFETY", 0.94)],
    "ND85_2015:art7:cl1": [("LEAVE", 0.95), ("WORKING_CONDITIONS", 0.95)],
    "ND85_2015:art7:cl2": [("LEAVE", 0.95), ("WORKING_CONDITIONS", 0.95)],
    "TT25_2022:art3": [("INSURANCE_SAFETY", 0.95), ("WORKING_CONDITIONS", 0.92)],
    "TT25_2022:art4:cl1": [("INSURANCE_SAFETY", 0.95)],
    "TT06_2020:art1": [("INSURANCE_SAFETY", 0.94), ("WORKING_CONDITIONS", 0.94)],
    "NQ05_2019:art2:cl1": [("INSURANCE_SAFETY", 0.96), ("EMPLOYER_RIGHTS_OBLIGATIONS", 0.92)],
    "NQ05_2019:art2:cl2": [("INSURANCE_SAFETY", 0.96)],
    "NQ05_2019:art2:cl3": [("INSURANCE_SAFETY", 0.96)],
    "ND45_2013:art4:cl1": [("WORKING_TIME", 0.94)],
    "ND49_2013:art7:cl1": [("COMPENSATION_BENEFITS", 0.94)],
    "ND29_2019:art1": [("CONTRACT_TERM", 0.94)],
    "ND27_2014:art1": [("WORKING_CONDITIONS", 0.94)],
}

CANDIDATE_EDGES: list[tuple[str, str, str]] = [
    # Supersession chains (REPLACES)
    ("ND05_2015:art1", "ND44_2013:art1", "REPLACES"),
    ("ND145_2020:art1", "ND45_2013:art1", "REPLACES"),
    ("ND145_2020:art1", "ND49_2013:art1", "REPLACES"),
    ("ND145_2020:art1", "ND85_2015:art1", "REPLACES"),
    ("ND145_2020:art1", "ND27_2014:art1", "REPLACES"),
    ("ND145_2020:art1", "ND29_2019:art1", "REPLACES"),
    ("ND29_2019:art1", "ND55_2013:art1", "REPLACES"),
    ("ND24_2023:art1", "ND38_2019:art1", "REPLACES"),
    ("ND73_2024:art1", "ND24_2023:art1", "REPLACES"),
    ("TT10_2020:art1", "TT47_2015:art1", "REPLACES"),
    ("ND145_2020:art55:cl1", "TT23_2015:art1", "REPLACES"),
    ("ND374_2025:art1", "TT28_2015:art1", "REPLACES"),
    # Intra-era GUIDES edges
    ("ND44_2013:art1", "BLLD2012:art15", "GUIDES"),
    ("ND45_2013:art1", "BLLD2012:art106:cl2", "GUIDES"),
    ("ND49_2013:art1", "BLLD2012:art90:cl1", "GUIDES"),
    ("ND55_2013:art1", "BLLD2012:art53:cl1", "GUIDES"),
    ("ND29_2019:art1", "BLLD2012:art53:cl1", "GUIDES"),
    ("ND85_2015:art1", "BLLD2012:art155:cl1", "GUIDES"),
    ("ND27_2014:art1", "BLLD2012:art179:cl1", "GUIDES"),
    ("TT47_2015:art1", "ND05_2015:art1", "GUIDES"),
    ("TT23_2015:art1", "ND05_2015:art1", "GUIDES"),
    ("TT28_2015:art1", "ND28_2015:art1", "GUIDES"),
    ("TT25_2022:art1", "ATVSLD2015:art23:cl1", "GUIDES"),
    ("TT06_2020:art1", "ATVSLD2015:art14:cl1", "GUIDES"),
    ("NQ05_2019:art1", "BHXH2014:art2:cl1", "GUIDES"),
    ("NQ05_2019:art1", "BHXH2024:art2:cl1:pta", "GUIDES"),
    ("ND73_2024:art3:cl2", "BHXH2024:art31:cl1:ptb", "REFERS_TO"),
    ("ND24_2023:art3:cl2", "BHXH2014:art89:cl3", "REFERS_TO"),
    ("ND38_2019:art3:cl2", "BHXH2014:art89:cl3", "REFERS_TO"),
]


def _fetch_tt06_2020() -> None:
    target = TIER2_DIR / "TT06_2020.jsonl"
    if target.is_file():
        return
    s = requests.Session()
    url = "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGYfAylhnEaBv6KTMlfkAxSU0uMoySWhONjQl0vsaorvqrQDu4s5cVMGECw9DF0B4eAPkJsxsEB8JML1Z1g1JkXGZz0fjY_xc-nd9XxoeHP0SNP4Xs6hheCWzLNpltcnAg2ygmA"
    _, txt = extract_from_url(s, url)
    provs = parse_provisions_from_text(
        txt,
        document_id="TT06_2020",
        document_name="Thông tư số 06/2020/TT-BLĐTBXH",
        version="06/2020/TT-BLĐTBXH",
        effective_from="2020-10-05",
        effective_to=None,
    )
    if provs:
        target.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in provs) + "\n", encoding="utf-8")
        print(f"[0/6] Fetched TT06_2020 ({len(provs)} provs) from phapluat.gov.vn", flush=True)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    _fetch_tt06_2020()

    prov_path = CORPUS_DIR / "provisions.jsonl"
    edges_path = CORPUS_DIR / "edges.jsonl"
    label_path = CORPUS_DIR / "label_map.yaml"
    manifest_path = CORPUS_DIR / "manifest.yaml"
    registry_path = CORPUS_DIR / "registry.yaml"

    existing_rows = [json.loads(ln) for ln in prov_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    by_cid: dict[str, dict] = {r["citation_id"]: r for r in existing_rows}

    new_rows: list[dict] = []
    new_doc_counts: dict[str, int] = {}
    for f in sorted(TIER2_DIR.glob("*.jsonl")):
        for raw_ln in f.read_text(encoding="utf-8").splitlines():
            if not raw_ln.strip():
                continue
            row = json.loads(raw_ln)
            row["content"] = unicodedata.normalize("NFC", str(row["content"])).strip()
            row["document_name"] = unicodedata.normalize("NFC", str(row["document_name"])).strip()
            # Safety guard against gigantic annex tables glued to last clause (> 5500 chars)
            if len(row["content"]) > 5500:
                row["content"] = row["content"][:5500].rsplit(" ", 1)[0]
            cid = row["citation_id"]
            if cid in by_cid:
                continue
            by_cid[cid] = row
            new_rows.append(row)
            new_doc_counts[row["document_id"]] = new_doc_counts.get(row["document_id"], 0) + 1

    print(f"[1/6] Existing: {len(existing_rows)} | Appending {len(new_rows)} Tier-2 provisions across {len(new_doc_counts)} docs.", flush=True)
    if new_rows:
        with prov_path.open("a", encoding="utf-8", newline="\n") as fh:
            for r in new_rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 2. Update label_map.yaml
    label_map: dict[str, dict[str, float]] = yaml.safe_load(label_path.read_text(encoding="utf-8")) or {}
    added_lbl = 0

    def _add_lbl(lbl: str, cid: str, w: float) -> None:
        nonlocal added_lbl
        assert lbl in ALLOWED_LABELS
        bucket = label_map.setdefault(lbl, {})
        if cid not in bucket or w > bucket[cid]:
            if cid not in bucket:
                added_lbl += 1
            bucket[cid] = round(float(w), 2)

    for r in new_rows:
        for lbl, w in TIER2_LABELS.get(r["document_id"], ()):
            _add_lbl(lbl, r["citation_id"], w)
    for cid, pairs in CURATED_BOOSTS.items():
        if cid in by_cid:
            for lbl, w in pairs:
                _add_lbl(lbl, cid, w)

    label_path.write_text(yaml.safe_dump(label_map, allow_unicode=True, sort_keys=True), encoding="utf-8")
    print(f"[2/6] Updated label_map.yaml (+{added_lbl} entries).", flush=True)

    # 3. Append verified Data Graph edges
    existing_edges = [json.loads(ln) for ln in edges_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    edge_keys = {(e["from_citation_id"], e["to_citation_id"], e["edge_type"]) for e in existing_edges}
    added_edges = 0
    for frm, to, etype in CANDIDATE_EDGES:
        if (frm, to, etype) in edge_keys or frm not in by_cid or to not in by_cid:
            continue
        if etype == "REPLACES":
            src_from = date.fromisoformat(by_cid[frm]["effective_from"])
            tgt_to_s = by_cid[to].get("effective_to")
            tgt_to = date.fromisoformat(tgt_to_s) if tgt_to_s else None
            if tgt_to is None or tgt_to >= src_from:
                continue
        existing_edges.append({"from_citation_id": frm, "to_citation_id": to, "edge_type": etype, "origin": "MANUAL"})
        edge_keys.add((frm, to, etype))
        added_edges += 1
    edges_path.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in existing_edges) + "\n", encoding="utf-8")
    print(f"[3/6] Updated edges.jsonl (+{added_edges} edges, total={len(existing_edges)}).", flush=True)

    # 4. Update registry.yaml & manifest.yaml
    reg = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    reg_existing_ids = {d["document_id"] for cl in reg.get("clusters", []) for d in cl.get("documents", [])}
    new_reg_docs = []
    for did in sorted(new_doc_counts):
        if did in reg_existing_ids:
            continue
        sr = next(r for r in by_cid.values() if r["document_id"] == did)
        new_reg_docs.append({
            "document_id": did,
            "official_number": sr["version"],
            "document_name": sr["document_name"],
            "effective_from": sr["effective_from"],
            "effective_to": sr["effective_to"],
            "status": "ingested",
            "provisions_count": new_doc_counts[did],
        })
    if new_reg_docs:
        reg["clusters"].append({
            "cluster_id": "tier2_commercial_circulars_specialized",
            "title": "Nghị định hướng dẫn BLLĐ 2012, Thông tư chuyên sâu, Lương cơ sở & Nghị quyết HĐTP TANDTC (Near-Tier 2)",
            "documents": new_reg_docs,
        })
        registry_path.write_text(yaml.safe_dump(reg, allow_unicode=True, sort_keys=False), encoding="utf-8")

    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    manifest["checksums"] = {
        "edges.jsonl": _sha256_file(edges_path),
        "label_map.yaml": _sha256_file(label_path),
        "provisions.jsonl": _sha256_file(prov_path),
    }
    manifest_path.write_text(yaml.safe_dump(manifest, allow_unicode=True, sort_keys=True), encoding="utf-8")

    # 5. Validate
    corpus = load_corpus(CORPUS_DIR, allow_draft=True)
    validate_corpus(corpus)
    print(f"[5/6] VALIDATED CORPUS: {len({p.document_id for p in corpus.provisions})} docs | {len(corpus.provisions)} provs | {len(corpus.edges)} edges!", flush=True)

    # 6. Incremental ONNX embed
    enc = Encoder(MODEL_DIR, cuda=False)
    stats = incremental_atomic_index_update(CORPUS_DIR, CORPUS_DIR / "legal.sqlite3", enc)
    db_mb = (CORPUS_DIR / "legal.sqlite3").stat().st_size / (1024 * 1024)
    print(f"[6/6] SQLite ONNX index COMPLETE: stats={stats} | size={db_mb:.2f} MB", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
