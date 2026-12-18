"""Check the public metadata register offline. Never download source documents."""

import csv
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "docs/n2_source_leads_20261218.csv"
TAXONOMY = ROOT / "research/n2_review21_20261213/risk21.json"
FIELDS = [
    "candidate_id",
    "publisher",
    "source_page",
    "accessed",
    "format",
    "locator",
    "risk",
    "family_hint",
    "decision",
    "allowed_use",
    "source_sha256",
    "reason",
]


def test_public_leads_are_metadata_only():
    labels = {item["label"] for item in json.loads(TAXONOMY.read_bytes())}
    with REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        assert reader.fieldnames == FIELDS
        rows = list(reader)
    assert rows and len({row["candidate_id"] for row in rows}) == len(rows)
    for row in rows:
        assert None not in row and all(v and v.strip() for v in row.values())
        assert row["allowed_use"] == "METADATA_ONLY"
        assert row["decision"] in {
            "BLOCKED_CONTENT",
            "BLOCKED_RIGHTS",
            "EXCLUDE_HISTORICAL",
            "REFERENCE_ONLY",
            "SPECIAL_SCOPE",
        }
        assert set(row["risk"].split("|")) <= labels
        url = urlsplit(row["source_page"])
        assert url.scheme == "https" and url.hostname and url.username is None
        assert date.fromisoformat(row["accessed"]).isoformat() == row["accessed"]
        digest = row["source_sha256"]
        if digest == "UNKNOWN":
            assert row["decision"] in {
                "BLOCKED_RIGHTS",
                "BLOCKED_CONTENT",
                "EXCLUDE_HISTORICAL",
                "SPECIAL_SCOPE",
            }
        else:
            assert re.fullmatch("[0-9a-f]{64}", digest) and digest != "0" * 64
