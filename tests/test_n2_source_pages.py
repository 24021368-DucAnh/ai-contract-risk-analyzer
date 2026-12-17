import json
from pathlib import Path

import pytest

from scripts.n2_source_pages import OUTPUT, audit, resolve
from scripts.n2_wp2_review import header


def test_page_break_is_not_a_single_page_match():
    pages = {12: "first", 13: header(13) + "last"}
    assert resolve("first last", pages) == [12, 13]
    assert resolve("last", pages) == [13]


@pytest.mark.parametrize(
    "pages", [{12: "first", 14: "last"}, {12: "first last", 13: "first last"}]
)
def test_missing_or_ambiguous_source_fails(pages):
    with pytest.raises(ValueError):
        resolve("first last", pages)


def test_evidence_is_reproducible():
    pytest.importorskip("pymupdf")
    report = audit()
    assert report == json.loads(Path(OUTPUT).read_bytes())
    assert report["COND_07"]["verified_pages"] == [12, 13]
    assert report["COND_08"]["verified_pages"] == [44]
    assert report["runtime_authorized"] is False
