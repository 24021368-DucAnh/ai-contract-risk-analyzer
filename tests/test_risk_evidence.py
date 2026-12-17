import pytest

from scripts.audit_risk_evidence import count_examples, support


def test_review_examples_are_not_gold():
    rows = count_examples()
    assert len(rows) == 21
    assert sum(rows.values()) == 96
    assert rows["PROBATION"] == 6


def test_reject_missing_and_inconsistent_support():
    row = {"a": {"gold_support": 2}}
    report = {k: {"per_label": row} for k in ("d1_dev", "d2_dev", "combined_dev")}
    report["gold_tuple_counts"] = {"d1": 2, "d2": 2, "combined": 4}
    with pytest.raises(ValueError, match="combined"):
        support(report, {"a"})
    with pytest.raises(ValueError, match="taxonomy"):
        support(report, {"a", "b"})
