"""Synthetic fixtures only. No access to project worksheets."""

import pytest

from scripts import n2_wp2_review as v
from scripts.n2_wp2_review import (
    assess,
    classify,
    compare_review,
    header,
    locate,
    safe_join,
    validate_transition,
)


def test_missing_root():
    assert assess("A", ["B"], {"B"}) == ("BLOCKED_MISSING_IDS", ["A"])


def test_missing_dependency():
    assert assess("A", ["A", "B"], {"A"}) == ("BLOCKED_MISSING_IDS", ["B"])


def test_present():
    assert assess("A", ["B"], {"A", "B"}) == ("IDS_ONLY_PENDING_REVIEW", [])


def test_empty_evidence():
    assert assess("A", [], {"A"}) == ("NO_FIXTURE_EVIDENCE", [])


@pytest.mark.parametrize("value", [None, "BAD", [""], [None]])
def test_invalid_evidence(value):
    with pytest.raises(ValueError):
        assess("A", value, {"A"})


def test_across():
    assert (
        locate("A, B.", {1: header(1) + "A,", 2: header(2) + "B."}, [1, 2])
        == "CROSS_PAGE"
    )


def test_fold():
    assert locate("Á, 09.", {1: "A\u0301, \n09."}, [1]) == "DIRECT"


@pytest.mark.parametrize("other", ["A, B.", "Á B.", "Á, C.", "Á, b.", "Á, B!"])
def test_exact(other):
    assert locate("Á, B.", {1: other}, [1]) == "REVIEW"


def test_false_header():
    assert locate("A B", {1: "A", 2: header(3) + "B"}, [1, 2]) == "REVIEW"


def test_gap():
    with pytest.raises(ValueError):
        locate("A B", {1: "A", 3: "B"}, [1, 3])


def test_preserve():
    assert (
        validate_transition(
            "HOLD", "KEEP_CONDITIONAL_INTERNAL", "KEEP_CONDITIONAL_INTERNAL"
        )
        is None
    )


@pytest.mark.parametrize(
    "a,b,c",
    [
        ("HOLD", "KEEP_INTERNAL_MAPPING", "KEEP_INTERNAL_MAPPING"),
        ("HOLD", "HOLD", None),
        ("KEEP_INTERNAL_MAPPING", "HOLD", None),
        ("HOLD", "HOLD", "KEEP_CONDITIONAL_INTERNAL"),
        ("X", "X", None),
    ],
)
def test_reject(a, b, c):
    with pytest.raises(ValueError):
        validate_transition(a, b, c)


def test_empty():
    with pytest.raises(ValueError):
        safe_join([], 1)


def test_repeat():
    with pytest.raises(ValueError):
        safe_join([{"label": "a", "citation_id": "b"}] * 2, 2)


def test_no_alias():
    assert classify("A:1", "A:2", {"A:1", "A:2:a"}, set()) == "MISSING_ID"


def test_reverse():
    assert classify("A", "B", {"A", "B"}, {("B", "A")}) == "NO_DIRECT_EDGE"


def test_no_parent():
    assert classify("A", "B", {"B"}, set()) == "NO_ROOT"


def test_ok():
    assert classify("A", "B", {"A", "B"}, {("A", "B")}) == "DIRECT"


base = {
    "label": "A",
    "citation_id": "1",
    "n2_decision": "HOLD",
    "n3_decision": "",
    "n3_condition_or_reason": "",
    "release_mapping_decision": "PENDING",
}


def test_internal_scope_is_not_approval():
    result = v.compare_review(
        [base], [dict(base, n3_decision="SUPPORTED_INTERNAL_SCOPE")]
    )[0]
    assert result["n3_decision"] == "SUPPORTED_INTERNAL_SCOPE"
    assert (
        result["n2_decision"] == "HOLD"
        and result["release_mapping_decision"] == "PENDING"
    )


def test_public_projection():
    public = {k: base[k] for k in v.PUBLIC_FIELDS}
    assert (
        v.compare_public_review(
            [base], [public], [dict(public, n3_decision=" supported_internal_scope ")]
        )[0]["n3_decision"]
        == "SUPPORTED_INTERNAL_SCOPE"
    )


@pytest.mark.parametrize(
    "decision", ["HOLD", "SUPPORTED_CONDITIONAL", "approved", "SUPPORTED_PUBLIC_SCOPE"]
)
def test_invalid(decision):
    with pytest.raises(ValueError):
        v.compare_review([base], [dict(base, n3_decision=decision)])


def test_duplicate():
    with pytest.raises(ValueError):
        v.compare_review([base], [base, base])


def test_header():
    with pytest.raises(ValueError):
        v.rows(b"label,label\nA,A\n")


def test_missing_cell():
    with pytest.raises(ValueError):
        v.rows(b"label,citation_id\nA\n")


def test_modified_n2():
    public = {k: base[k] for k in v.PUBLIC_FIELDS}
    with pytest.raises(ValueError):
        v.compare_public_review(
            [base], [public], [dict(public, n2_decision="APPROVED")]
        )


@pytest.fixture
def worksheet():
    return {
        "label": "LEAVE",
        "citation_id": "BLLD2019:art111:cl3",
        "n2_decision": "HOLD",
        "release_mapping_decision": "PENDING",
        "n3_decision": "",
        "n3_condition_or_reason": "",
    }


def test_blank_sheet_has_no_review_submissions(worksheet):
    assert compare_review([worksheet], [worksheet]) == []


def test_review_preserves_existing_hold_even_if_reviewer_disagrees(worksheet):
    row = {**worksheet, "n3_decision": "Đủ liên quan"}
    report = compare_review([worksheet], [row])
    assert report[0]["n3_decision"] == "RELEVANT"
    assert report[0]["n2_decision"] == "HOLD"
    assert report[0]["release_mapping_decision"] == "PENDING"


def test_condition_requires_explanation(worksheet):
    with pytest.raises(ValueError, match="reason"):
        compare_review([worksheet], [{**worksheet, "n3_decision": "Có điều kiện"}])


def test_tampering_with_source_fields_fails(worksheet):
    with pytest.raises(ValueError, match="frozen"):
        compare_review(
            [worksheet], [{**worksheet, "release_mapping_decision": "APPROVED"}]
        )


def test_summary_preserves_scope_and_hides_notes(monkeypatch):
    head = b"label,citation_id,n2_decision,n3_decision,n3_condition_or_reason"
    base_csv = head + b",release_mapping_decision\nA,X,HOLD,,,PENDING\n"
    template = head + b"\nA,X,HOLD,,\n"
    monkeypatch.setattr(v, "WORKSHEET_SHA256", v.digest(base_csv))
    monkeypatch.setattr(v, "PUBLIC_WORKSHEET_SHA256", v.digest(template))
    summary = v.summarize(
        base_csv, template, head + b"\nA,X,HOLD,SUPPORTED_INTERNAL_SCOPE,private_note\n"
    )
    assert summary["decisions"] == {"SUPPORTED_INTERNAL_SCOPE": 1}
    assert "private_note" not in str(summary)
    assert summary["release_decisions_written"] == 0
    assert not summary["reviewer_identity_verified"]
    assert v.summarize(base_csv, template, template)["pending"] == 1


def test_reject_unpinned():
    with pytest.raises(ValueError, match="Frozen worksheet"):
        v.summarize(b"bad", b"", b"")


@pytest.mark.parametrize("decision", ["HOLD", "Có điều kiện"])
@pytest.mark.parametrize(
    "reason", ["\u200b", "\ufeff \ufe0f", "\u0301\t\u200d", "\x00"]
)
def test_invisible_reason_does_not_count_as_review(decision, reason):
    public = {k: base[k] for k in v.PUBLIC_FIELDS}
    row = dict(public, n3_decision=decision, n3_condition_or_reason=reason)
    with pytest.raises(ValueError, match="reason"):
        v.compare_public_review([base], [public], [row])


def test_multiline_reason_preserved():
    note = "Chờ xác nhận\nĐiều 29, khoản 4."
    row = dict(base, n3_decision="HOLD", n3_condition_or_reason=note)
    assert compare_review([base], [row])[0]["n3_condition_or_reason"] == note
