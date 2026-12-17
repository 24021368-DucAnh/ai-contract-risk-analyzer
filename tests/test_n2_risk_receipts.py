"""Synthetic receipt intake tests. Never read contract files."""

import csv
import hashlib
import json
from pathlib import Path

import pytest

from scripts.n2_risk_receipts import verify

TEMPLATE = (
    Path(__file__).parents[1] / "docs/n2_review_20261216/risk_receipt_template.csv"
)


def write_csv(folder, rows):
    path = folder / "index.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return path


@pytest.fixture
def packet(tmp_path):
    with TEMPLATE.open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    for row, status in zip(rows, ["OK", "EMPTY", "ERROR", "OK"], strict=True):
        row.update(
            case_id="demo",
            pipeline_sha="1" * 40,
            data_sha="2" * 40,
            corpus_sha="3" * 64,
            risk_prompt="risk_v2",
            status=status,
        )
        stem = f"{row['role']}_{row['graph']}"
        raw = json.dumps({"synthetic": stem}).encode()
        (tmp_path / f"{stem}.prediction.json").write_bytes(raw)
        row["prediction_file_sha"] = hashlib.sha256(raw).hexdigest()
        receipt = json.dumps(
            {k: v for k, v in row.items() if k != "receipt_sha"}
        ).encode()
        (tmp_path / f"{stem}.receipt.json").write_bytes(receipt)
        row["receipt_sha"] = hashlib.sha256(receipt).hexdigest()
    return rows


def test_not_run_is_not_evidence():
    with pytest.raises(ValueError):
        verify(TEMPLATE)


def test_report_counts_errors_without_exposing_case(tmp_path, packet):
    assert verify(write_csv(tmp_path, packet[::-1])) == {
        "OK": 2,
        "EMPTY": 1,
        "ERROR": 1,
    }


@pytest.mark.parametrize(
    "field,value",
    [
        ("case_id", "other"),
        ("pipeline_sha", "9" * 40),
        ("data_sha", "9" * 40),
        ("risk_prompt", "other"),
        ("corpus_sha", "9" * 64),
        ("status", "NOT_RUN"),
        ("graph", "ON"),
        ("role", "../EMPLOYEE"),
        ("receipt_sha", "f" * 64),
    ],
)
def test_reject_mixed_or_unbound(tmp_path, packet, field, value):
    packet[0][field] = value
    with pytest.raises(ValueError):
        verify(write_csv(tmp_path, packet))


@pytest.mark.parametrize("kind", ["prediction", "receipt"])
def test_reject_tampering(tmp_path, packet, kind):
    (tmp_path / f"EMPLOYEE_OFF.{kind}.json").write_bytes(b"{}")
    with pytest.raises(ValueError):
        verify(write_csv(tmp_path, packet))


def test_missing_pair(tmp_path, packet):
    with pytest.raises(ValueError):
        verify(write_csv(tmp_path, packet[:-1]))


def test_reject_receipt_with_swapped_role_even_if_rehashed(tmp_path, packet):
    path = tmp_path / "EMPLOYEE_OFF.receipt.json"
    raw = path.read_bytes().replace(b"EMPLOYEE", b"EMPLOYER")
    path.write_bytes(raw)
    packet[0]["receipt_sha"] = hashlib.sha256(raw).hexdigest()
    with pytest.raises(ValueError):
        verify(write_csv(tmp_path, packet))


@pytest.mark.parametrize("invalid", [b"", b"not-json", b'{"x":1,"x":2}'])
def test_invalid_output_even_with_matching_hashes(tmp_path, packet, invalid):
    (tmp_path / "EMPLOYEE_OFF.prediction.json").write_bytes(invalid)
    packet[0]["prediction_file_sha"] = hashlib.sha256(invalid).hexdigest()
    raw = json.dumps(
        {k: v for k, v in packet[0].items() if k != "receipt_sha"}
    ).encode()
    (tmp_path / "EMPLOYEE_OFF.receipt.json").write_bytes(raw)
    packet[0]["receipt_sha"] = hashlib.sha256(raw).hexdigest()
    with pytest.raises(ValueError):
        verify(write_csv(tmp_path, packet))
