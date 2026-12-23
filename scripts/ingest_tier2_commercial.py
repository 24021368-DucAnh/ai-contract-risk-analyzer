"""Tier-2 Commercial Vietnamese Labor Law Downloader & Verbatim Parser (ACRA Near-Tier 2).

Targets ~25 high-impact commercial & specialized documents:
  - 2013-2019 BLLD 2012 implementing decrees (ND44/2013, ND45/2013, ND49/2013, ND55/2013, ND29/2019, ND85/2015, ND27/2014)
  - Foreign worker compulsory BHXH (ND143/2018)
  - Statutory base salary chain (ND38/2019, ND24/2023, ND73/2024 — BHXH/maternity caps!)
  - Core guiding circulars (TT21/2003, TT19/2003, TT47/2015, TT23/2015, TT59/2015, TT06/2021, TT28/2015, TT111/2013, TT92/2015, TT25/2022, TT12/2025/TT-BNV)
  - Supreme People's Court Resolutions & Precedents (NQ05/2019/NQ-HDTP, AL20/2018/AL, AL69/2023/AL)

100% official/open sources (vanban.chinhphu.vn + datafiles.chinhphu.vn). Zero fabrication, zero anti-bot bypass.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fitz
import requests
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from fetch_2006_2017_all_remaining import decode_rtf_vietnamese, extract_html_clean
from ingest_chinhphu import HEADERS, SEARCH_URL, extract_html_fulltext, parse_provisions_from_text

OUT_DIR = ROOT / "data" / "legal_corpus_2018_2026" / "ingested_tier2"

# (doc_id, exact_code, doc_name, version, eff_from, eff_to, must_kw)
TIER2_CP_SPECS = [
    # --- BLLD 2012 Implementing Decrees (2013-2021) ---
    ("ND44_2013", "44/2013/NĐ-CP", "Nghị định số 44/2013/NĐ-CP", "44/2013/NĐ-CP", "2013-07-01", "2015-02-28", "hợp đồng lao động"),
    ("ND45_2013", "45/2013/NĐ-CP", "Nghị định số 45/2013/NĐ-CP", "45/2013/NĐ-CP", "2013-07-01", "2021-01-31", "thời giờ làm việc"),
    ("ND49_2013", "49/2013/NĐ-CP", "Nghị định số 49/2013/NĐ-CP", "49/2013/NĐ-CP", "2013-07-01", "2021-01-31", "tiền lương"),
    ("ND55_2013", "55/2013/NĐ-CP", "Nghị định số 55/2013/NĐ-CP", "55/2013/NĐ-CP", "2013-07-15", "2019-05-04", "cho thuê lại lao động"),
    ("ND29_2019", "29/2019/NĐ-CP", "Nghị định số 29/2019/NĐ-CP", "29/2019/NĐ-CP", "2019-05-05", "2021-01-31", "cho thuê lại lao động"),
    ("ND85_2015", "85/2015/NĐ-CP", "Nghị định số 85/2015/NĐ-CP", "85/2015/NĐ-CP", "2015-11-15", "2021-01-31", "lao động nữ"),
    ("ND27_2014", "27/2014/NĐ-CP", "Nghị định số 27/2014/NĐ-CP", "27/2014/NĐ-CP", "2014-05-25", "2021-01-31", "giúp việc gia đình"),
    # --- Foreign Worker BHXH & Base Salary Chain ---
    ("ND143_2018", "143/2018/NĐ-CP", "Nghị định số 143/2018/NĐ-CP", "143/2018/NĐ-CP", "2018-12-01", "2025-06-30", "bảo hiểm xã hội"),
    ("ND38_2019", "38/2019/NĐ-CP", "Nghị định số 38/2019/NĐ-CP", "38/2019/NĐ-CP", "2019-07-01", "2023-06-30", "lương cơ sở"),
    ("ND24_2023", "24/2023/NĐ-CP", "Nghị định số 24/2023/NĐ-CP", "24/2023/NĐ-CP", "2023-07-01", "2024-06-30", "lương cơ sở"),
    ("ND73_2024", "73/2024/NĐ-CP", "Nghị định số 73/2024/NĐ-CP", "73/2024/NĐ-CP", "2024-07-01", None, "lương cơ sở"),
    # --- Core Guiding Circulars (MOLISA / MOF / MOHA) ---
    ("TT21_2003", "21/2003/TT-BLĐTBXH", "Thông tư số 21/2003/TT-BLĐTBXH", "21/2003/TT-BLĐTBXH", "2003-10-15", "2013-06-30", "hợp đồng lao động"),
    ("TT19_2003", "19/2003/TT-BLĐTBXH", "Thông tư số 19/2003/TT-BLĐTBXH", "19/2003/TT-BLĐTBXH", "2003-10-15", "2015-02-28", "kỷ luật lao động"),
    ("TT47_2015", "47/2015/TT-BLĐTBXH", "Thông tư số 47/2015/TT-BLĐTBXH", "47/2015/TT-BLĐTBXH", "2016-01-01", "2020-12-31", "hợp đồng lao động"),
    ("TT23_2015", "23/2015/TT-BLĐTBXH", "Thông tư số 23/2015/TT-BLĐTBXH", "23/2015/TT-BLĐTBXH", "2015-08-08", "2020-12-31", "tiền lương"),
    ("TT59_2015", "59/2015/TT-BLĐTBXH", "Thông tư số 59/2015/TT-BLĐTBXH", "59/2015/TT-BLĐTBXH", "2016-01-01", "2025-06-30", "bảo hiểm xã hội"),
    ("TT06_2021", "06/2021/TT-BLĐTBXH", "Thông tư số 06/2021/TT-BLĐTBXH", "06/2021/TT-BLĐTBXH", "2021-09-01", "2025-06-30", "bảo hiểm xã hội"),
    ("TT28_2015", "28/2015/TT-BLĐTBXH", "Thông tư số 28/2015/TT-BLĐTBXH", "28/2015/TT-BLĐTBXH", "2015-09-15", "2025-12-31", "bảo hiểm thất nghiệp"),
    ("TT111_2013", "111/2013/TT-BTC", "Thông tư số 111/2013/TT-BTC", "111/2013/TT-BTC", "2013-10-01", "2026-06-30", "thuế thu nhập cá nhân"),
    ("TT92_2015", "92/2015/TT-BTC", "Thông tư số 92/2015/TT-BTC", "92/2015/TT-BTC", "2015-07-30", "2026-06-30", "thuế"),
    ("TT25_2022", "25/2022/TT-BLĐTBXH", "Thông tư số 25/2022/TT-BLĐTBXH", "25/2022/TT-BLĐTBXH", "2023-02-01", None, "phương tiện bảo vệ cá nhân"),
    ("TT12_2025", "12/2025/TT-BNV", "Thông tư số 12/2025/TT-BNV", "12/2025/TT-BNV", "2025-07-01", None, "bảo hiểm xã hội"),
    # --- Supreme People's Court Resolution on BHXH/BHYT/BHTN Evasion ---
    ("NQ05_2019", "05/2019/NQ-HĐTP", "Nghị quyết số 05/2019/NQ-HĐTP", "05/2019/NQ-HĐTP", "2019-09-01", None, "bảo hiểm"),
]


def _load_cp_base(s: requests.Session) -> dict[str, str]:
    r0 = s.get(SEARCH_URL, timeout=20, headers=HEADERS)
    d0 = html.fromstring(r0.text)
    return {
        i.get("name"): i.get("value") or ""
        for i in d0.xpath("//form[@action='/he-thong-van-ban']//input")
        if i.get("name") and (i.get("type") or "text").lower() in ("hidden", "text")
    }


def _fetch_one_cp(args: tuple) -> dict:
    spec, base_payload = args
    doc_id, code, doc_name, version, eff_from, eff_to, must_kw = spec
    s = requests.Session()
    p = dict(base_payload)
    p["ctrl_191017_163$txtSearchKeyword"] = code
    p["ctrl_191017_163$btnSearch"] = "Tìm kiếm"
    p["ctrl_191017_163$hidIsSearch"] = "1"
    try:
        r1 = s.post(SEARCH_URL, data=p, timeout=25, headers=HEADERS)
        d1 = html.fromstring(r1.text)
    except Exception as e:
        return {"doc_id": doc_id, "status": f"SEARCH_ERR:{e}", "provisions": 0}

    target = code.strip().lower()
    matched_url = None
    for tr in d1.xpath("//tr[.//a[contains(@href, 'docid=')]]"):
        tds = [" ".join(td.text_content().split()) for td in tr.xpath("./td")]
        hrefs = tr.xpath(".//a[contains(@href, 'docid=')]/@href")
        if tds and hrefs:
            tok = tds[0].split()[0].strip().lower() if tds[0].split() else ""
            if tok == target or tok.lstrip("0") == target.lstrip("0"):
                h = hrefs[0]
                matched_url = h if h.startswith("http") else "https://vanban.chinhphu.vn" + (h if h.startswith("/") else "/" + h)
                break

    if not matched_url:
        return {"doc_id": doc_id, "status": "NO_CP_MATCH", "provisions": 0}

    try:
        r2 = s.get(matched_url, timeout=25, headers=HEADERS)
    except Exception as e:
        return {"doc_id": doc_id, "status": f"GET_ERR:{e}", "provisions": 0}

    # 1) Try HTML fulltext on vanban.chinhphu.vn
    src_url = matched_url
    text = extract_html_fulltext(r2.text)
    if len(text) < 500 or not re.search(r"Điều\s+1\b", text):
        text = ""
        d2 = html.fromstring(r2.text)
        files = [
            a for a in d2.xpath("//a/@href")
            if "datafiles.chinhphu.vn" in a.lower()
            or any(a.lower().endswith(ext) for ext in (".rtf", ".pdf", ".docx"))
        ]
        for f_url in files:
            fu = f_url if f_url.startswith("http") else "https://vanban.chinhphu.vn" + f_url
            try:
                rf = s.get(fu, timeout=30, headers=HEADERS)
                if rf.status_code != 200:
                    continue
                if fu.lower().endswith(".rtf") or rf.content[:6] == b"{\\rtf1":
                    cand = decode_rtf_vietnamese(rf.content)
                elif fu.lower().endswith(".pdf") or rf.content[:4] == b"%PDF":
                    pdf = fitz.open(stream=rf.content, filetype="pdf")
                    cand = unicodedata.normalize("NFC", "\n".join(pg.get_text("text") or "" for pg in pdf))
                    pdf.close()
                else:
                    continue
                if len(cand) >= 500 and re.search(r"Điều\s+1\b", cand):
                    text = cand
                    src_url = fu
                    break
            except Exception:
                continue

    if not text or must_kw.lower() not in text.lower():
        return {"doc_id": doc_id, "status": "NEEDS_FALLBACK", "provisions": 0, "cp_url": matched_url}

    provs = parse_provisions_from_text(
        text,
        document_id=doc_id,
        document_name=doc_name,
        version=version,
        effective_from=eff_from,
        effective_to=eff_to,
    )
    if not provs:
        return {"doc_id": doc_id, "status": "PARSE_EMPTY", "provisions": 0, "url": src_url}

    (OUT_DIR / f"{doc_id}.jsonl").write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in provs) + "\n", encoding="utf-8"
    )
    return {
        "doc_id": doc_id,
        "status": "OK",
        "provisions": len(provs),
        "chars": len(text),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "url": src_url,
        "sample": provs[0]["content"].replace("\n", " ")[:72],
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    base_payload = _load_cp_base(s)

    results = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(_fetch_one_cp, [(sp, base_payload) for sp in TIER2_CP_SPECS]):
            results.append(res)
            print(
                f"  {res['doc_id']:12s} | {res['status']:15s} | provs={res['provisions']:4d} | {res.get('sample') or res.get('cp_url','')}",
                flush=True,
            )

    (OUT_DIR / "receipts_tier2_cp.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ok = [r for r in results if r["status"] == "OK"]
    miss = [r["doc_id"] for r in results if r["status"] != "OK"]
    print("=" * 96)
    print(f"TIER-2 CP SUMMARY: {len(ok)}/{len(results)} OK | +{sum(r['provisions'] for r in ok)} provisions")
    print(f"Needs fallback ({len(miss)}): {miss}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
