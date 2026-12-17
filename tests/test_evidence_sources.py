import hashlib

import pytest

from scripts import audit_risk_evidence as audit


def test_source_revision_not_development_head(tmp_path):
    path = tmp_path / "one"
    path.write_bytes(b"fixture")
    digest = hashlib.sha256(b"fixture").hexdigest()
    audit.verify_source(path, digest)
    with pytest.raises(ValueError, match="hash"):
        audit.verify_source(path, "0" * 64)
    with pytest.raises(FileNotFoundError, match="missing"):
        audit.verify_source(tmp_path / "missing", digest)


@pytest.mark.parametrize("defect", ["missing", "double_link", "case", "promotion", "empty"])
def test_fail_closed(defect):
    records, groups = audit.read_vignettes()
    if defect == "missing":
        records.pop()
    elif defect == "double_link":
        groups[0]["prior_vignette_ids"] *= 2
    elif defect == "case":
        records[0]["case_id"] = records[1]["case_id"]
    elif defect == "promotion":
        records[0]["gold_label"] = "approval"
    else:
        records[0]["scenario"] = 123
    with pytest.raises(ValueError):
        audit.verify_vignettes(records, groups)
