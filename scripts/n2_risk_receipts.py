"""Check a private four-way Risk index offline. No scoring or release decisions."""

import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

PINS = ("case_id", "pipeline_sha", "data_sha", "corpus_sha", "risk_prompt")
COLUMNS = {*PINS, "role", "graph", "prediction_file_sha", "receipt_sha", "status"}
PAIRS = {(r, g) for r in ("EMPLOYEE", "EMPLOYER") for g in ("OFF", "ON")}


def read_checked(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError("missing or linked evidence")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("file digest mismatch")
    return raw


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate receipt key")
    return obj


def invalid_number(_):
    raise ValueError("non-finite number")


def finite_float(token):
    # parse_constant handles NaN and Infinity, but not overflow such as 1e999.
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite number")
    return value


def read_json(path, expected):
    raw = read_checked(path, expected)
    return json.loads(
        raw.decode("utf-8-sig"),
        object_pairs_hook=unique_fields,
        parse_constant=invalid_number,
        parse_float=finite_float,
    )


def verify(index: Path):
    """Bind each sidecar to a single configuration and exact prediction bytes."""
    with index.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        if set(fields) != COLUMNS or len(fields) != len(COLUMNS):
            raise ValueError("unexpected CSV header")
        rows = list(reader)
    if len(rows) != 4 or {(r["role"], r["graph"]) for r in rows} != PAIRS:
        raise ValueError("expected one row per role and Graph combination")
    if len({tuple(r[k] for k in PINS) for r in rows}) != 1:
        raise ValueError("mixed case or versions")
    counts = dict.fromkeys(("OK", "EMPTY", "ERROR"), 0)
    for row in rows:
        if None in row or any(not v or v.strip() != v for v in row.values()):
            raise ValueError("missing or malformed value")
        if row["status"] not in counts:
            raise ValueError("unrun or unknown status")
        for field, width in (
            ("pipeline_sha", 40),
            ("data_sha", 40),
            ("corpus_sha", 64),
        ):
            if not re.fullmatch(rf"[0-9a-f]{{{width}}}", row[field]) or not row[
                field
            ].strip("0"):
                raise ValueError("invalid version hash")
        stem = index.parent / f"{row['role']}_{row['graph']}"
        receipt = read_json(stem.with_suffix(".receipt.json"), row["receipt_sha"])
        if not isinstance(receipt, dict) or any(
            receipt.get(k) != row[k] for k in COLUMNS - {"receipt_sha"}
        ):
            raise ValueError("receipt metadata mismatch")
        prediction = read_json(
            stem.with_suffix(".prediction.json"), row["prediction_file_sha"]
        )
        if not isinstance(prediction, (dict, list)) or (
            row["status"] == "OK" and not prediction
        ):
            raise ValueError("invalid prediction structure")
        counts[row["status"]] += 1
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    try:
        result = verify(parser.parse_args().index)
    except (ValueError, csv.Error, OSError):
        parser.exit(
            1,
            "Invalid or incomplete Risk evidence. Check the private index and files.\n",
        )
    print(json.dumps({"scope": "INTEGRITY_ONLY", "counts": result}))
