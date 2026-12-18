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


@pytest.mark.parametrize(
    "field,value",
    [
        ("parent", "missing"),
        ("parent", "SYN12-0002"),
        ("parent", None),
        ("parent", "SYN12-0003"),
        ("question_id", "missing"),
        ("question_id", "N2P0-A01"),
    ],
)
def test_reject_broken_review_link(monkeypatch, field, value):
    import json
    from pathlib import Path

    from scripts.audit_risk_evidence import PACKET

    path = PACKET / "documents.json"
    docs = json.loads(path.read_bytes())
    child = next(d for d in docs if d["document_id"] == "SYN12-0002")
    child[field] = value
    read = Path.read_bytes
    monkeypatch.setattr(
        Path,
        "read_bytes",
        lambda p: json.dumps(docs).encode() if p == path else read(p),
    )
    with pytest.raises(ValueError, match="link"):
        count_examples()


@pytest.mark.parametrize("total", [True, 1.0])
def test_reject_non_integer_total(total):
    report = {
        f"{split}_dev": {"per_label": {"a": {"gold_support": n}}}
        for split, n in [("d1", 1), ("d2", 0), ("combined", 1)]
    }
    report["gold_tuple_counts"] = {"d1": total, "d2": 0, "combined": 1}
    with pytest.raises(ValueError, match="total"):
        support(report, {"a"})
