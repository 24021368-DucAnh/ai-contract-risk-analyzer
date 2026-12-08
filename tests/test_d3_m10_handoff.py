"""Offline tests for the D3 synthetic M10 handoff dataset and verifier (X-27)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from scripts.evaluate_d3_m10_handoff import (
    DEFAULT_D3_DIR,
    DEFAULT_REPORT,
    evaluate_d3_handoff,
)

FORBIDDEN_TOKENS = (
    "HDLD005",
    "HDLD006",
    "HDLD007",
    "intake/restricted",
    "intake/private",
)


def _assert_nested_approx(actual: Any, expected: Any) -> None:
    if isinstance(expected, dict):
        assert isinstance(actual, dict)
        assert set(actual.keys()) == set(expected.keys())
        for key in expected:
            _assert_nested_approx(actual[key], expected[key])
    elif isinstance(expected, list):
        assert isinstance(actual, list)
        assert len(actual) == len(expected)
        for left, right in zip(actual, expected):
            _assert_nested_approx(left, right)
    elif isinstance(expected, float):
        assert actual == pytest.approx(expected, rel=1e-12, abs=1e-12)
    else:
        assert actual == expected


def test_d3_handoff_pack_is_clean_and_has_no_t1_t2_references() -> None:
    assert DEFAULT_D3_DIR.is_dir()
    for path in sorted(DEFAULT_D3_DIR.iterdir()):
        if path.is_file():
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                assert token not in content, f"Forbidden token {token} in {path.name}"


def test_evaluate_d3_handoff_matches_result_and_report() -> None:
    fresh = evaluate_d3_handoff(DEFAULT_D3_DIR)
    assert fresh["held_out_opened"] is False
    assert fresh["documents_count"] == 20
    assert fresh["contradictory_pairs"] == 10
    assert fresh["control_pairs"] == 10
    assert fresh["expected_locked_scorer_sha256_match"] is True

    for role in ("EMPLOYEE", "EMPLOYER"):
        off = fresh["m10_brd_primary"][role]["graph_off"]
        on = fresh["m10_brd_primary"][role]["graph_on"]
        assert off["detected"] == 0
        assert off["false_alarms"] == 0
        assert off["recall"] == pytest.approx(0.0)
        assert on["detected"] == 10
        assert on["false_alarms"] == 0
        assert on["recall"] == pytest.approx(1.0)
        assert on["false_alarm_rate"] == pytest.approx(0.0)

        strict_on = fresh["m10_fr32_ambiguous_only"][role]["graph_on"]
        assert strict_on["detected"] == 10
        assert strict_on["false_alarms"] == 0

    assert DEFAULT_REPORT.is_file()
    saved = json.loads(DEFAULT_REPORT.read_text(encoding="utf-8"))
    _assert_nested_approx(saved, fresh)


def test_evaluate_d3_handoff_rejects_tampered_sha256(tmp_path: Path) -> None:
    for path in DEFAULT_D3_DIR.iterdir():
        if path.is_file():
            (tmp_path / path.name).write_bytes(path.read_bytes())
    (tmp_path / "README.md").write_text("tampered\n", encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        evaluate_d3_handoff(tmp_path)
