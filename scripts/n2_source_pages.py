"""Recheck WP2 source pages offline without modifying frozen source packs."""

import json
from pathlib import Path

from scripts.n2_wp2_review import check, digest, locate, norm

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/n2_review_20261216/verified_pages_20261217.json"
PDF = ROOT / "research/n2_coverage_20261210/source_packs/BLLD18_VBHN_SOURCE.pdf"
SHA = "9f0ead44c45112ca46882b01036179c23772d1494f7af32024c07f2366a62d27"


def resolve(text, pages):
    hits = []
    for i in sorted(pages):
        if locate(text, pages, [i]) == "DIRECT":
            hits.append([i])
        if i + 1 in pages and locate(text, pages, [i, i + 1]) == "CROSS_PAGE":
            hits.append([i, i + 1])
    if len(hits) != 1:
        raise ValueError("Expected one unambiguous span")
    return hits[0]


def audit():
    import pymupdf

    check(digest(PDF.read_bytes()) == SHA, "Source PDF changed")
    with pymupdf.open(PDF) as doc:
        pages = {p.number + 1: p.get_text() for p in doc}
    result = {"pdf_sha256": SHA, "runtime_authorized": False, "scope": "LOCATORS_ONLY"}
    for key, file, cid, article, page in (
        (
            "COND_07",
            "n2_synthetic_fulltext_20261211/legal_delta/PROVISIONS.jsonl",
            "BLLD2019:art29:cl4",
            99,
            40,
        ),
        (
            "COND_08",
            "n2_corpus_granularity_20261211/generated/units.jsonl",
            "BLLD2019:art111:cl3",
            112,
            44,
        ),
    ):
        rows = (ROOT / "research" / file).read_text(encoding="utf8").splitlines()
        (row,) = [
            r
            for r in map(json.loads, rows)
            if r.get("citation_id", r.get("citation_candidate")) == cid
        ]
        text = row.get("content", row.get("display_text"))
        sha = digest(text.encode())
        check(
            row.get("source_hash", row.get("source_pdf_sha256")) == SHA,
            "Source mismatch",
        )
        check(
            sha == row.get("content_sha256", row.get("display_sha256")),
            "Content mismatch",
        )
        check(f"Điều {article}" in norm(text), "Missing reference")
        heading = f"Điều {article}."
        check(
            any(line.startswith(heading) for line in pages[page].splitlines()),
            "Missing heading",
        )
        result[key] = {
            "citation_id": cid,
            "source_file": file,
            "text_sha256": sha,
            "recorded_pages": row.get(
                "original_pdf_pages_1based", row.get("source_article_pdf_pages_1based")
            ),
            "verified_pages": resolve(text, pages),
            "referenced_article": article,
            "heading_page": page,
        }
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
