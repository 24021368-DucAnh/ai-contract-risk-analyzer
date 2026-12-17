"""Reproduce the Dec 17 coverage matrix from public Dev evidence only."""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research"
PACKET = ROOT / "n2_review21_20261213"
PIPELINE = "b133c3a195999d6a98a847001346b822ecdcd0c7"
REPORT = ("reports/evaluation/d1_m7_offline_pr26_2026-11-09/"
          "m2_m2b_dev_label_scoped_v04_2026-11-13.json")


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
    for d in docs:
        key, label = d["document_id"], d["review_target"]
        if d["split"] != "UNASSIGNED_REVIEW_ONLY" or not d["family_id"]:
            raise ValueError("unexpected split or missing family")
        if key in seen or d["sha256"] in hashes:
            raise ValueError("duplicate example")
        if d["gold_label"] is not None or d["runtime_admission"] is not False:
            raise ValueError("expected review only")
        if groups[label]["matrix_id"] != d["matrix_id"] or key not in groups[label]["documents"]:
            raise ValueError("wrong target")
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
        if sum(values[split].values()) != report["gold_tuple_counts"][split]:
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
