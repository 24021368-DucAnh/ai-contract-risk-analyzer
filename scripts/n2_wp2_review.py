"""Offline WP2 intake and evidence checks. No runtime or dataset writes."""

import argparse
import csv
import hashlib
import io
import json
import unicodedata
from collections import Counter
from pathlib import Path


def digest(content):
    return hashlib.sha256(content).hexdigest()


def key(row):
    return row["label"], row["citation_id"]


WORKSHEET_SHA256 = "6ea0e957dd1b700e1039311624e589455ac27b5d782f0cb26ec4ef407cd6be67"
PUBLIC_WORKSHEET_SHA256 = (
    "06b4242026780e37d76abf23680934d659225f11d7013f2fa0b3afa466aab1de"
)
PUBLIC_FIELDS = {
    "label",
    "citation_id",
    "n2_decision",
    "n3_decision",
    "n3_condition_or_reason",
}
REVIEW_FIELDS = {"n3_decision", "n3_condition_or_reason"}
DECISIONS = {
    "supported_internal_scope": "SUPPORTED_INTERNAL_SCOPE",
    "đủ liên quan": "RELEVANT",
    "relevant": "RELEVANT",
    "có điều kiện": "CONDITIONAL",
    "conditional": "CONDITIONAL",
    "supported_conditional": "CONDITIONAL",
    "hold": "HOLD",
}


def index(rows):
    result = {key(row): row for row in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate mapping key")
    return result


def compare_review(baseline, returned):
    frozen, response = index(baseline), index(returned)
    if frozen.keys() != response.keys():
        raise ValueError("Review and frozen worksheet have different mapping keys")
    reviewed = []
    for pair, before in frozen.items():
        row = response[pair]
        if before.keys() != row.keys() or any(
            before[field] != row[field] for field in before.keys() - REVIEW_FIELDS
        ):
            raise ValueError(f"Reviewer changed a frozen field for {pair}")
        decision = unicodedata.normalize("NFC", row["n3_decision"].strip()).casefold()
        reason = row["n3_condition_or_reason"].strip()
        if not decision and not reason:
            continue
        if decision not in DECISIONS:
            raise ValueError(f"Unrecognized or missing review decision for {pair}")
        decision = DECISIONS[decision]
        # Whitespace, control codes and isolated combining marks cannot explain a decision.
        if decision in {"CONDITIONAL", "HOLD"} and not any(
            unicodedata.category(ch)[0] in "LNPS" for ch in reason
        ):
            raise ValueError(f"Missing condition or reason for {pair}")
        reviewed.append(
            {
                "label": pair[0],
                "citation_id": pair[1],
                "n3_decision": decision,
                "n3_condition_or_reason": reason,
                "n2_decision": before["n2_decision"],
                "release_mapping_decision": before["release_mapping_decision"],
            }
        )
    return reviewed


def compare_public_review(baseline, published, returned):
    projection = [{field: row[field] for field in PUBLIC_FIELDS} for row in baseline]
    if index(projection) != index(published):
        raise ValueError("Published worksheet does not match the internal baseline")
    public_review = index(returned)
    if public_review.keys() != index(published).keys():
        raise ValueError("Public response has different mapping keys")
    frozen_fields = PUBLIC_FIELDS - REVIEW_FIELDS
    for before in published:
        after = public_review[key(before)]
        if after.keys() != PUBLIC_FIELDS or any(
            before[field] != after[field] for field in frozen_fields
        ):
            raise ValueError(
                f"Reviewer changed a frozen public field for {key(before)}"
            )
    response = [
        {**row, **{field: public_review[key(row)][field] for field in REVIEW_FIELDS}}
        for row in baseline
    ]
    return compare_review(baseline, response)


def rows(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
    columns = reader.fieldnames
    if not columns or len(columns) != len(set(columns)) or not all(columns):
        raise ValueError("Invalid or duplicate header")
    data = list(reader)
    if any(None in row or None in row.values() for row in data):
        raise ValueError("Inconsistent CSV width")
    return data


INTERNAL = "KEEP_INTERNAL_MAPPING"
CONDITIONAL = "KEEP_CONDITIONAL_INTERNAL"
HOLD = "HOLD"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def safe_join(rows, n):
    out = index(rows)
    check(n == len(out), "wrong count")
    return out


def validate_transition(old, new, adj):
    check(old in (INTERNAL, CONDITIONAL, HOLD), "unknown disposition")
    if old == HOLD:
        check(adj in (CONDITIONAL, HOLD) and new == adj, "adjudication required")
    else:
        check(adj is None and new == old, "unreviewed change")


def classify(root, target, ids, edges):
    if root not in ids:
        return "NO_ROOT"
    if target not in ids:
        return "MISSING_ID"
    return "DIRECT" if (root, target) in edges else "NO_DIRECT_EDGE"


def assess(root, references, available):
    if not isinstance(references, list) or not all(
        isinstance(x, str) and x.strip() for x in [root, *references]
    ):
        raise ValueError("Expected nonempty reference IDs")
    missing = sorted(({root} | set(references)) - available)
    if missing:
        return "BLOCKED_MISSING_IDS", missing
    if not references:
        return "NO_FIXTURE_EVIDENCE", []
    return "IDS_ONLY_PENDING_REVIEW", []


def header(i):
    return f"CÔNG BÁO/Số 131/Ngày 28-02-2026 \n{i + 21}\n"


def norm(s):
    return " ".join(unicodedata.normalize("NFC", s).split())


def locate(content, pages, ids):
    check(
        ids and ids == list(range(ids[0], ids[-1] + 1)) and norm(content),
        "bad sequence",
    )
    needle = norm(content)
    if any(needle in norm(pages[i]) for i in ids):
        return "DIRECT"
    text = " ".join(pages[i].removeprefix(header(i)) for i in ids)
    return "CROSS_PAGE" if len(ids) > 1 and needle in norm(text) else "REVIEW"


def summarize(baseline_raw, public_raw, response_raw):
    """Return counts only. Keep identity, approval and release decisions separate."""
    check(digest(baseline_raw) == WORKSHEET_SHA256, "Frozen worksheet changed")
    check(digest(public_raw) == PUBLIC_WORKSHEET_SHA256, "Public template changed")
    baseline = rows(baseline_raw)
    response = rows(response_raw)
    reviewed = compare_public_review(baseline, rows(public_raw), response)
    return {
        "total": len(baseline),
        "reviewed": len(reviewed),
        "pending": len(baseline) - len(reviewed),
        "decisions": dict(Counter(row["n3_decision"] for row in reviewed)),
        "response_sha256": digest(response_raw),
        "reviewer_identity_verified": False,
        "release_decisions_written": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("baseline", "public_template", "response"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    try:
        summary = summarize(
            args.baseline.read_bytes(),
            args.public_template.read_bytes(),
            args.response.read_bytes(),
        )
    except (OSError, ValueError, csv.Error, KeyError) as exc:
        parser.error(
            "Check input files, worksheet pins, schema and decisions ("
            + type(exc).__name__
            + ")"
        )
    print(json.dumps(summary, sort_keys=True))
    return 1 if summary["pending"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
