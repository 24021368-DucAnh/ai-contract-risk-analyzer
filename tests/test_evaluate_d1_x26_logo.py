"""Offline unit tests for D1 M7 & X-26 similarity_group LOGO evaluation."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from scripts.evaluate_d1_x26_logo import (
    assert_no_text_fields,
    evaluate_x26_logo,
    load_similarity_groups,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
SCORER_INPUT = REPO_ROOT / "data/evaluation/d1_m7_scorer_input_2026-12-08.json"
METADATA_CSV = REPO_ROOT / "data/contracts_metadata.csv"
SAVED_REPORT = REPO_ROOT / "reports/evaluation/d1_m7_x26_ms3_2026-12-08.json"


def test_d1_m7_exact_reproduction_and_x26_logo() -> None:
    payload = json.loads(SCORER_INPUT.read_text(encoding="utf-8"))
    groups = load_similarity_groups(METADATA_CSV)
    assert groups == {
        "HDLD001": "SIM_A",
        "HDLD002": "SIM_A",
        "HDLD003": "SIM_B",
        "HDLD004": "SIM_C",
    }

    report = evaluate_x26_logo(
        payload, groups, bootstrap_iterations=1000, random_seed=0
    )
    agg = report["aggregate_m7"]
    assert agg["gold_total"] == 174
    assert agg["pred_total"] == 178
    assert agg["aligned_pairs"] == 137
    assert agg["micro"]["tp"] == 123
    assert agg["micro"]["fp"] == 71
    assert agg["micro"]["fn"] == 51
    assert agg["macro"]["f1"] == pytest.approx(0.6553485441850754)
    assert agg["micro"]["f1"] == pytest.approx(0.6684782608695652)
    assert agg["primary_accuracy"] == pytest.approx(121 / 174)

    folds = report["x26_logo"]["folds"]
    assert sorted(folds) == ["SIM_A", "SIM_B", "SIM_C"]
    assert folds["SIM_A"]["held_out_scopes"] == ["HDLD001", "HDLD002"]
    assert folds["SIM_B"]["held_out_scopes"] == ["HDLD003"]
    assert folds["SIM_C"]["held_out_scopes"] == ["HDLD004"]

    ci = report["cluster_bootstrap_95_ci"]
    for key in ("micro_f1", "macro_f1", "primary_accuracy"):
        assert ci[key]["cluster_count"] == 3
        assert ci[key]["valid_replicate_count"] == 1000
        assert 0.0 <= ci[key]["low"] <= ci[key]["high"] <= 1.0

    assert report["c5_status"]["status"] == "NOT_MEASURABLE"
    assert report["c5_status"]["first_attempt_raw_body_retained"] is False
    assert report["c6_status"] == "OPEN"


def test_rejects_non_d1_t1_or_t2_scopes() -> None:
    payload = json.loads(SCORER_INPUT.read_text(encoding="utf-8"))
    groups = load_similarity_groups(METADATA_CSV)

    leaked = copy.deepcopy(payload)
    leaked["scopes"].append({"scope_id": "HDLD005", "document_id": "HDLD005"})
    with pytest.raises(ValueError, match="Non-D1"):
        evaluate_x26_logo(leaked, {**groups, "HDLD005": "SIM_D"})

    leaked_t2 = copy.deepcopy(payload)
    leaked_t2["predictions"][0]["scope_id"] = "T2_CASE_01"
    with pytest.raises(ValueError, match="Non-D1"):
        evaluate_x26_logo(leaked_t2, groups)


def _assert_nested_approx(left: object, right: object) -> None:
    if isinstance(left, bool) or isinstance(right, bool):
        assert type(left) is type(right)
        assert left == right
    elif isinstance(left, float) and isinstance(right, float):
        assert left == pytest.approx(right, rel=1e-12, abs=1e-12)
    elif isinstance(left, dict) and isinstance(right, dict):
        assert set(left) == set(right)
        for key in left:
            _assert_nested_approx(left[key], right[key])
    elif isinstance(left, list) and isinstance(right, list):
        assert len(left) == len(right)
        for l_item, r_item in zip(left, right):
            _assert_nested_approx(l_item, r_item)
    else:
        assert type(left) is type(right)
        assert left == right


def test_saved_artifacts_are_text_free_and_match_recomputation() -> None:
    input_data = json.loads(SCORER_INPUT.read_text(encoding="utf-8"))
    report_data = json.loads(SAVED_REPORT.read_text(encoding="utf-8"))
    assert_no_text_fields(input_data)
    assert_no_text_fields(report_data)

    groups = load_similarity_groups(METADATA_CSV)
    fresh = evaluate_x26_logo(
        input_data, groups, bootstrap_iterations=1000, random_seed=0
    )
    _assert_nested_approx(report_data, fresh)
