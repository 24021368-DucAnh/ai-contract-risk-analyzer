"""Reproduce the Dec 17 coverage matrix from public Dev evidence only."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research"
PACKET = ROOT / "n2_review21_20261213"
PIPELINE = "b133c3a195999d6a98a847001346b822ecdcd0c7"
REPORT = ("reports/evaluation/d1_m7_offline_pr26_2026-11-09/"
          "m2_m2b_dev_label_scoped_v04_2026-11-13.json")


def verify_source(path, digest):
    """Validate a named input independently of the current branch."""
    if not path.is_file():
        raise FileNotFoundError(f"missing input: {path}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"source hash mismatch: {path.name}")


def read_vignettes():
    base = ROOT / "n2_coverage_20261210"
    raw = (base / "rules/SYNTHETIC_REVIEW_CASES.jsonl").read_bytes()
    with (base / "CONTRACT_SOURCE_REGISTER.csv").open(encoding="utf-8-sig", newline="") as f:
        source, = csv.DictReader(f)
    if hashlib.sha256(raw).hexdigest() != source["source_sha256"]:
        raise ValueError("vignette collection hash")
    return [json.loads(line) for line in raw.splitlines()], json.loads((PACKET / "risk21.json").read_bytes())


FACTS = {
    "N2P0-C02-HN": {
        "event": str, "emergency_article108_invoked": bool, "regular_hours_day": int,
        "overtime_hours_day": int, "overtime_hours_month": int, "overtime_hours_year": int,
        "overtime_consent_recorded": bool, "protected_group": str, "sector": str,
    },
    "N2P0-D02-HN": {
        "stoppage_cause": str, "stoppage_days": int, "contract_wage_paid_full_stoppage_days": int,
        "payroll_and_payment_records": str,
    },
}


def verify_vignettes(rows, groups):
    kinds = {"POS": "POTENTIAL_POSITIVE", "HN": "HARD_NEGATIVE", "MF": "MISSING_FACT", "EX": "EXCEPTION"}
    ids = set()
    schema = {"case_id", "rule_id", "scenario", "synthetic", "case_kind", "source_event_date", "proposed_review_behavior", "fact_completeness", "gold_label", "model_executed", "review_status"}
    scenarios = set()
    for row in rows:
        if row.get("case_id") in {"N2P0-C02-HN", "N2P0-D02-HN"}:
            facts = row.get("synthetic_facts")
            expected = FACTS[row["case_id"]]
            if not isinstance(facts, dict) or facts.keys() != expected.keys():
                raise ValueError("unexpected synthetic facts")
            for field, kind in expected.items():
                value = facts[field]
                if type(value) is not kind or (kind is int and value < 0):
                    raise ValueError("invalid synthetic fact")
                if kind is str and not re.fullmatch(r"[A-Z][A-Z0-9_]*", value):
                    raise ValueError("invalid fact code")
            row = {k: v for k, v in row.items() if k != "synthetic_facts"}
        if set(row) != schema or not isinstance(row.get("scenario"), str):
            raise ValueError("unknown vignette schema")
        text = unicodedata.normalize("NFC", row["scenario"])
        key = " ".join(text.casefold().split())
        if not any(c.isalnum() for c in key) or key in scenarios or any(unicodedata.category(ch) in {"Cf", "Cc"} for ch in text):
            raise ValueError("duplicate or invisible vignette")
        scenarios.add(key)
        case = row["case_id"]
        rule, suffix = case.rsplit("-", 1)
        if (case in ids or rule != row["rule_id"] or suffix not in kinds
                or row["case_kind"] != "SYNTHETIC_" + kinds[suffix] or not isinstance(row["scenario"], str)
                or not row["scenario"].strip()
                or row["gold_label"] is not None or row["synthetic"] is not True
                or row["model_executed"] is not False
                or row["review_status"] != "PENDING_HUMAN_LEGAL_REVIEW"):
            raise ValueError("invalid vignette or promotion")
        ids.add(case)
    linked = set()
    for group in groups:
        if len({q["id"] for q in group["questions"]}) != len(group["questions"]):
            raise ValueError("duplicate question")
        expected = {q["id"] + "-" + k for q in group["questions"]
                    if q["id"].startswith("N2P0-") for k in kinds}
        actual = group["prior_vignette_ids"]
        if set(actual) != expected or len(actual) != len(expected):
            raise ValueError("wrong vignette link")
        linked.update(expected)
    if len(ids) != 88 or ids != linked:
        raise ValueError("incomplete vignette set")


def count_examples():
    labels = json.loads((PACKET / "risk21.json").read_bytes())
    docs = json.loads((PACKET / "documents.json").read_bytes())
    groups = {r["label"]: r for r in labels}
    if len(groups) != len(labels) or len(groups) != 21:
        raise ValueError("unexpected review taxonomy")
    seen, hashes, counts = set(), set(), Counter()
    allowed = {
        ROOT / "n2_synthetic_fulltext_20261211/generated/documents",
        ROOT / "n2_syn_expansion_20261213/generated/documents",
        PACKET / "pairs",
    }
    if len({d["family_id"] for d in docs}) != 1:
        raise ValueError("reassess source families")
    # A contrast may target a different risk than its base document.
    bases = {d["document_id"] for d in docs if d["variant"] == "BASE"}
    for d in docs:
        parent = d["parent"]
        if d["variant"] == "BASE":
            if parent is not None:
                raise ValueError("base document cannot have a parent link")
        elif not isinstance(parent, str) or parent not in bases:
            raise ValueError("invalid parent link")
        key, label = d["document_id"], d["review_target"]
        if d["split"] != "UNASSIGNED_REVIEW_ONLY" or not d["family_id"]:
            raise ValueError("unexpected split or missing family")
        if key in seen or d["sha256"] in hashes:
            raise ValueError("duplicate example")
        if d["gold_label"] is not None or d["runtime_admission"] is not False:
            raise ValueError("expected review only")
        if d["question_id"] not in {q["id"] for q in groups[label]["questions"]}:
            raise ValueError("invalid question link")
        if groups[label]["matrix_id"] != d["matrix_id"] or key not in groups[label]["documents"]:
            raise ValueError("wrong target")
        if label == "OSH_OBLIGATION" and d["review"] != "STOP_HOLD_REPRODUCIBILITY":
            raise ValueError("OSH stop removed")
        path = (ROOT / d["source"]).resolve()
        if path.parent not in allowed or path.suffix != ".txt" or path.stem != key:
            raise ValueError("unexpected document path")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != d["sha256"]:
            raise ValueError(f"document hash mismatch: {key}")
        start, stop = d["focus"]
        text = raw.decode("utf-8")
        if not 0 <= start < stop <= len(text):
            raise ValueError("bad focus")
        if hashlib.sha256(text[start:stop].encode()).hexdigest() != d["focus_sha256"]:
            raise ValueError("bad focus hash")
        seen.add(key)
        hashes.add(d["sha256"])
        counts[label] += 1
    if set(counts) != set(groups) or len(seen) != 96:
        raise ValueError("incomplete review packet")
    for label, group in groups.items():
        if group["runtime_admission"] is not False or group["legal_acceptance"] is not False:
            raise ValueError("matrix promotion")
        if len(group["documents"]) != counts[label] or group["gold_label"] is not None:
            raise ValueError("invalid review links or status")
    return counts


def support(report, labels):
    values = {}
    for split in ("d1", "d2", "combined"):
        rows = report[split + "_dev"]["per_label"]
        if set(rows) != set(labels):
            raise ValueError("taxonomy mismatch")
        values[split] = {k: v["gold_support"] for k, v in rows.items()}
        if any(type(n) is not int or n < 0 for n in values[split].values()):
            raise ValueError("invalid support")
        total = report["gold_tuple_counts"][split]
        if type(total) is not int or sum(values[split].values()) != total:
            raise ValueError(f"wrong total for {split}")
    for label in labels:
        if values["d1"][label] + values["d2"][label] != values["combined"][label]:
            raise ValueError("combined count mismatch")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pipeline", type=Path)
    args = parser.parse_args()
    raw = subprocess.check_output(["git", "-C", str(args.pipeline), "cat-file",
                                   "blob", f"{PIPELINE}:{REPORT}"])
    verify_vignettes(*read_vignettes())
    examples = count_examples()
    totals = support(json.loads(raw), examples)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["risk_label", "D1_gold", "D2_gold", "review_only", "review_ids"])
    for row in json.loads((PACKET / "risk21.json").read_bytes()):
        key = row["label"]
        writer.writerow([key, totals["d1"][key], totals["d2"][key], examples[key],
                         " ".join(row["documents"])])


if __name__ == "__main__":
    main()
