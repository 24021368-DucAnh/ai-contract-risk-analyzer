"""Adversarial tests for review-only evidence. Never access held-out data."""

import copy
import json

import pytest

from scripts import audit_risk_evidence as audit


@pytest.mark.parametrize("field", ["runtime_admission", "legal_acceptance"])
def test_no_matrix_promotion(monkeypatch, tmp_path, field):
    for name in ("risk21.json", "documents.json"):
        rows = json.loads((audit.PACKET / name).read_bytes())
        if name == "risk21.json":
            rows[0][field] = True
        (tmp_path / name).write_text(json.dumps(rows), encoding="utf8")
    # Keep original allowed document paths and substitute just matrix contents.
    old = audit.Path.read_bytes
    monkeypatch.setattr(
        audit.Path,
        "read_bytes",
        lambda path: (
            old(tmp_path / path.name) if path.parent == audit.PACKET else old(path)
        ),
    )
    with pytest.raises(ValueError, match="promotion"):
        audit.count_examples()


def test_osh_stop(monkeypatch):
    old = audit.Path.read_bytes
    docs = json.loads((audit.PACKET / "documents.json").read_bytes())
    next(d for d in docs if d["review_target"] == "OSH_OBLIGATION")["review"] = "OK"
    monkeypatch.setattr(
        audit.Path,
        "read_bytes",
        lambda p: json.dumps(docs).encode() if p.name == "documents.json" else old(p),
    )
    with pytest.raises(ValueError, match="OSH"):
        audit.count_examples()


@pytest.mark.parametrize(
    "defect", ["link", "gold", "duplicate", "kind", "model", "unlinked"]
)
def test_vignette_join(defect):
    rows, groups = copy.deepcopy(audit.read_vignettes())
    audit.verify_vignettes(rows, groups)
    if defect == "link":
        rows[0]["rule_id"] = rows[4]["rule_id"]
    elif defect == "gold":
        rows[0]["gold_label"] = False
    elif defect == "duplicate":
        rows[0] = rows[1]
    elif defect == "kind":
        rows[0]["case_kind"] = rows[1]["case_kind"]
    elif defect == "model":
        rows[0]["model_executed"] = 0
    else:
        groups[0]["prior_vignette_ids"][0] = rows[4]["case_id"]
    with pytest.raises(ValueError):
        audit.verify_vignettes(rows, groups)
