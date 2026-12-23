"""Official 2006-2017 Historical Vietnamese Labor Law Downloader & Verbatim Parser.

Downloads verified verbatim statutory texts from official government portals:
  1. Cổng Thông tin điện tử Chính phủ (`vanban.chinhphu.vn` — HTML fulltext or text-layer PDF)
  2. CSDL Quốc gia về Văn bản pháp luật (`vbpl.vn` — Bộ Tư pháp HTML fulltext fallback)

Never fabricates statutory text. Saves provenance receipts (URL, SHA-256, char count)
and emits canonical ACRA JSONL files into `data/legal_corpus_2018_2026/ingested_2006_2017/`.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import fitz  # PyMuPDF
import requests
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from ingest_chinhphu import extract_html_fulltext, parse_provisions_from_text

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
OUT_DIR = ROOT / "data" / "legal_corpus_2018_2026" / "ingested_2006_2017"
RAW_DIR = ROOT / "data" / "legal_corpus_2018_2026" / "raw_sources"


@dataclass(frozen=True)
class HistoricalSpec:
    doc_id: str
    document_name: str
    version: str
    effective_from: str
    effective_to: str
    chinhphu_docid: int | None
    vbpl_keyword: str
    max_articles: int | None = None  # For huge codes like BLDS2005, keep labor/privacy/contract-relevant subset if specified
    article_whitelist: tuple[str, ...] | None = None


SPECS: list[HistoricalSpec] = [
    # --- Core Labor Code 1994-2013 & Implementing Decrees ---
    HistoricalSpec("BLLD1994", "Bộ luật Lao động năm 1994 (sửa đổi, bổ sung 2002, 2006, 2007)", "35-L/CTN", "1995-01-01", "2013-04-30", None, "35-L/CTN"),
    HistoricalSpec("BLLD2006_AMD", "Luật sửa đổi, bổ sung một số điều của Bộ luật Lao động số 74/2006/QH11", "74/2006/QH11", "2007-07-01", "2013-04-30", 30057, "74/2006/QH11"),
    HistoricalSpec("ND44_2003", "Nghị định số 44/2003/NĐ-CP", "44/2003/NĐ-CP", "2003-05-30", "2013-06-30", 87586, "44/2003/NĐ-CP"),
    HistoricalSpec("ND114_2002", "Nghị định số 114/2002/NĐ-CP", "114/2002/NĐ-CP", "2003-01-01", "2013-06-30", 77439, "114/2002/NĐ-CP"),
    HistoricalSpec("ND195_1994", "Nghị định số 195/CP (sửa đổi bởi NĐ 109/2002/NĐ-CP)", "195/CP", "1995-01-01", "2013-06-30", 163972, "109/2002/NĐ-CP"),
    HistoricalSpec("ND41_1995", "Nghị định số 41/CP", "41/CP", "1995-07-06", "2015-02-28", 14986, "41/CP"),
    HistoricalSpec("ND33_2003", "Nghị định số 33/2003/NĐ-CP", "33/2003/NĐ-CP", "2003-04-24", "2015-02-28", 12345, "33/2003/NĐ-CP"),
    # --- Social & Unemployment Insurance 2006-2015 ---
    HistoricalSpec("BHXH2006", "Luật Bảo hiểm xã hội số 71/2006/QH11", "71/2006/QH11", "2007-01-01", "2015-12-31", 28955, "71/2006/QH11"),
    HistoricalSpec("ND152_2006", "Nghị định số 152/2006/NĐ-CP", "152/2006/NĐ-CP", "2007-01-01", "2015-12-31", 92677, "152/2006/NĐ-CP"),
    HistoricalSpec("ND127_2008", "Nghị định số 127/2008/NĐ-CP", "127/2008/NĐ-CP", "2009-01-01", "2015-04-30", 171932, "127/2008/NĐ-CP"),
    # --- Domestic Regional Minimum Wage Chain (2006-2017) ---
    HistoricalSpec("ND94_2006", "Nghị định số 94/2006/NĐ-CP", "94/2006/NĐ-CP", "2006-10-01", "2007-12-31", 15777, "94/2006/NĐ-CP"),
    HistoricalSpec("ND167_2007", "Nghị định số 167/2007/NĐ-CP", "167/2007/NĐ-CP", "2008-01-01", "2008-12-31", 47338, "167/2007/NĐ-CP"),
    HistoricalSpec("ND110_2008", "Nghị định số 110/2008/NĐ-CP", "110/2008/NĐ-CP", "2009-01-01", "2009-12-31", 79260, "110/2008/NĐ-CP"),
    HistoricalSpec("ND97_2009", "Nghị định số 97/2009/NĐ-CP", "97/2009/NĐ-CP", "2010-01-01", "2010-12-31", 91335, "97/2009/NĐ-CP"),
    HistoricalSpec("ND108_2010", "Nghị định số 108/2010/NĐ-CP", "108/2010/NĐ-CP", "2011-01-01", "2011-09-30", 97584, "108/2010/NĐ-CP"),
    HistoricalSpec("ND70_2011", "Nghị định số 70/2011/NĐ-CP", "70/2011/NĐ-CP", "2011-10-01", "2012-12-31", 151322, "70/2011/NĐ-CP"),
    HistoricalSpec("ND103_2012", "Nghị định số 103/2012/NĐ-CP", "103/2012/NĐ-CP", "2013-01-01", "2013-12-31", 164786, "103/2012/NĐ-CP"),
    HistoricalSpec("ND182_2013", "Nghị định số 182/2013/NĐ-CP", "182/2013/NĐ-CP", "2014-01-01", "2014-12-31", 170930, "182/2013/NĐ-CP"),
    HistoricalSpec("ND103_2014", "Nghị định số 103/2014/NĐ-CP", "103/2014/NĐ-CP", "2015-01-01", "2015-12-31", 177427, "103/2014/NĐ-CP"),
    HistoricalSpec("ND122_2015", "Nghị định số 122/2015/NĐ-CP", "122/2015/NĐ-CP", "2016-01-01", "2016-12-31", 182151, "122/2015/NĐ-CP"),
    HistoricalSpec("ND153_2016", "Nghị định số 153/2016/NĐ-CP", "153/2016/NĐ-CP", "2017-01-01", "2017-12-31", 187189, "153/2016/NĐ-CP"),
    # --- FDI Regional Minimum Wage Chain (2008-2011 before Oct 2011 unification) ---
    HistoricalSpec("ND168_2007", "Nghị định số 168/2007/NĐ-CP", "168/2007/NĐ-CP", "2008-01-01", "2008-12-31", 47339, "168/2007/NĐ-CP"),
    HistoricalSpec("ND111_2008", "Nghị định số 111/2008/NĐ-CP", "111/2008/NĐ-CP", "2009-01-01", "2009-12-31", 79259, "111/2008/NĐ-CP"),
    HistoricalSpec("ND98_2009", "Nghị định số 98/2009/NĐ-CP", "98/2009/NĐ-CP", "2010-01-01", "2010-12-31", 91338, "98/2009/NĐ-CP"),
    HistoricalSpec("ND107_2010", "Nghị định số 107/2010/NĐ-CP", "107/2010/NĐ-CP", "2011-01-01", "2011-09-30", 97585, "107/2010/NĐ-CP"),
    # --- Foreign Workers, Sanctions & Civil Code (2006-2017) ---
    HistoricalSpec("ND34_2008", "Nghị định số 34/2008/NĐ-CP", "34/2008/NĐ-CP", "2008-04-14", "2013-10-31", 153863, "34/2008/NĐ-CP"),
    HistoricalSpec("ND102_2013", "Nghị định số 102/2013/NĐ-CP", "102/2013/NĐ-CP", "2013-11-01", "2016-03-31", 172701, "102/2013/NĐ-CP"),
    HistoricalSpec("ND11_2016", "Nghị định số 11/2016/NĐ-CP", "11/2016/NĐ-CP", "2016-04-01", "2021-02-14", 187972, "11/2016/NĐ-CP"),
    HistoricalSpec("ND113_2004", "Nghị định số 113/2004/NĐ-CP", "113/2004/NĐ-CP", "2004-05-12", "2010-06-24", 12770, "113/2004/NĐ-CP"),
    HistoricalSpec("ND47_2010", "Nghị định số 47/2010/NĐ-CP", "47/2010/NĐ-CP", "2010-06-25", "2013-10-09", 94583, "47/2010/NĐ-CP"),
    HistoricalSpec(
        "BLDS2005",
        "Bộ luật Dân sự số 33/2005/QH11",
        "33/2005/QH11",
        "2006-01-01",
        "2016-12-31",
        14754,
        "33/2005/QH11",
        article_whitelist=("31", "34", "38", "122", "128", "135", "388", "389", "401", "410", "422"),
    ),
]


def _extract_vbpl_text(page_html: str) -> str:
    doc = html.fromstring(page_html)
    nodes = (
        doc.xpath('//*[@id="toanvancontent"]')
        or doc.xpath('//*[contains(@class,"fulltext")]')
        or doc.xpath('//*[contains(@class,"toanvan")]')
    )
    if not nodes:
        return ""
    for bad in nodes[0].xpath(".//script|.//style"):
        bad.drop_tree()
    lines = []
    for p in nodes[0].xpath(".//p|.//div[not(.//p)]|.//li"):
        t = re.sub(r"\s+", " ", p.text_content()).strip()
        if t:
            lines.append(t)
    if len("\n".join(lines)) < 400:
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in nodes[0].text_content().splitlines() if ln.strip()]
    return unicodedata.normalize("NFC", "\n".join(lines))


def _fetch_vbpl(session: requests.Session, keyword: str) -> tuple[str, str] | None:
    search_url = "https://vbpl.vn/VBQPPL_UserControls/Publishing_22/TimKiem/p_KetQuaTimKiemVanBan.aspx"
    params = {
        "SearchIn": "Title,Title1",
        "DivID": "tabVB_lv1_01",
        "IsVietNamese": "True",
        "Keyword": keyword,
        "RowPerPage": "8",
        "Page": "1",
    }
    r = session.get(search_url, params=params, timeout=20, headers=HEADERS)
    if r.status_code != 200 or len(r.text) < 200:
        return None
    doc = html.fromstring(r.text)
    candidates: list[str] = []
    for a in doc.xpath("//a[contains(@href, 'ItemID=')]"):
        href = a.get("href", "")
        m = re.search(r"ItemID=(\d+)", href)
        if m and m.group(1) not in candidates:
            candidates.append(m.group(1))
    for item_id in candidates[:4]:
        u = f"https://vbpl.vn/TW/Pages/vbpq-toanvan.aspx?ItemID={item_id}"
        r2 = session.get(u, timeout=20, headers=HEADERS)
        if r2.status_code != 200:
            continue
        txt = _extract_vbpl_text(r2.text)
        if len(txt) >= 600 and re.search(r"Điều\s+1\b", txt):
            return u, txt
    return None


def _fetch_chinhphu(session: requests.Session, docid: int, doc_id: str) -> tuple[str, str] | None:
    url = f"https://vanban.chinhphu.vn/?pageid=27160&docid={docid}"
    r = session.get(url, timeout=25, headers=HEADERS)
    if r.status_code != 200:
        return None
    txt = extract_html_fulltext(r.text)
    if len(txt) >= 500 and re.search(r"Điều\s+1\b", txt):
        return url, txt
    # Try text-layer PDF on the same page
    doc = html.fromstring(r.text)
    for href in doc.xpath("//a/@href"):
        if ".pdf" not in href.lower():
            continue
        pdf_url = href if href.startswith("http") else "https://vanban.chinhphu.vn" + (href if href.startswith("/") else "/" + href)
        rp = session.get(pdf_url, timeout=30, headers=HEADERS)
        if rp.status_code == 200 and rp.content[:4] == b"%PDF":
            pdf_path = RAW_DIR / f"{doc_id}.pdf"
            pdf_path.write_bytes(rp.content)
            pdf = fitz.open(pdf_path)
            ptxt = unicodedata.normalize("NFC", "\n".join(pg.get_text("text") or "" for pg in pdf))
            pdf.close()
            if len(ptxt.strip()) >= 500 and re.search(r"Điều\s+1\b", ptxt):
                return pdf_url, ptxt
    return None


def _ingest_one(spec: HistoricalSpec) -> dict:
    s = requests.Session()
    source_url = ""
    text = ""
    source_kind = ""

    # 1) Try vanban.chinhphu.vn first when docid is known
    if spec.chinhphu_docid:
        try:
            got = _fetch_chinhphu(s, spec.chinhphu_docid, spec.doc_id)
            if got:
                source_url, text = got
                source_kind = "vanban.chinhphu.vn"
        except Exception:
            pass

    # 2) Fallback to vbpl.vn (official Ministry of Justice database)
    if not text:
        try:
            got = _fetch_vbpl(s, spec.vbpl_keyword)
            if got:
                source_url, text = got
                source_kind = "vbpl.vn"
        except Exception:
            pass

    if not text:
        return {"doc_id": spec.doc_id, "status": "MISSING", "provisions": 0, "url": ""}

    provs = parse_provisions_from_text(
        text,
        document_id=spec.doc_id,
        document_name=spec.document_name,
        version=spec.version,
        effective_from=spec.effective_from,
        effective_to=spec.effective_to,
    )
    if spec.article_whitelist:
        wl = set(spec.article_whitelist)
        provs = [p for p in provs if str(p["article"]) in wl]

    if not provs:
        return {"doc_id": spec.doc_id, "status": "PARSE_EMPTY", "provisions": 0, "url": source_url, "chars": len(text)}

    out_path = OUT_DIR / f"{spec.doc_id}.jsonl"
    out_path.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in provs) + "\n", encoding="utf-8")
    return {
        "doc_id": spec.doc_id,
        "status": "OK",
        "source": source_kind,
        "url": source_url,
        "chars": len(text),
        "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "provisions": len(provs),
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    results = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(_ingest_one, SPECS):
            results.append(res)
            print(
                f"  {res['doc_id']:14s} | {res['status']:11s} | provs={res['provisions']:4d} | {res.get('source',''):18s} | {res.get('url','')}",
                flush=True,
            )

    receipt_path = OUT_DIR / "receipts_2006_2017.json"
    receipt_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    ok = [r for r in results if r["status"] == "OK"]
    missing = [r for r in results if r["status"] != "OK"]
    print("=" * 84)
    print(f"INGESTED 2006-2017 SUMMARY: {len(ok)}/{len(results)} docs OK | Total new provisions: {sum(r['provisions'] for r in ok)}")
    if missing:
        print("Needs manual/alternate VBPL lookup:", [r["doc_id"] for r in missing])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
