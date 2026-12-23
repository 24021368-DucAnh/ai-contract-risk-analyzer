"""Download & verbatim-parse verified Tier-2 official documents (phapluat.gov.vn / chinhphu.vn / toaan.gov.vn)."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from fetch_2006_2017_all_remaining import extract_from_url
from ingest_chinhphu import parse_provisions_from_text

OUT_DIR = ROOT / "data" / "legal_corpus_2018_2026" / "ingested_tier2"

# (doc_id, doc_name, version, eff_from, eff_to, urls, must_kw, is_precedent)
TIER2_URLS = [
    ("ND44_2013", "Nghị định số 44/2013/NĐ-CP", "44/2013/NĐ-CP", "2013-07-01", "2015-02-28",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGVdswmDUAfEC-PWnTAVmPbEL6q8EIWmti2VHH5cXRty6FSxWdrFzLkrNO8LcibDh7KMaqoBXWNqZgSTu9tpX1VwzN356FSU4JvMZk-OisaNFTZcE_9kYP_onNYUuReZaB5w6hJeNo7RzsLXB9w_yb6"],
     "hợp đồng lao động", False),
    ("ND45_2013", "Nghị định số 45/2013/NĐ-CP", "45/2013/NĐ-CP", "2013-07-01", "2021-01-31",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGZlHbt5v51AoFXcFMIu0QH9Q5VENaVD1x5YRikiZaNtYrBshSdHoVYlxevv4LW3QBgpsQeDMbvM5M_7O1hYmwpa_TNNUJImTUy-R7EhuhGsr8imYMZgLGIjULBlPVllE-HV3M="],
     "thời giờ làm việc", False),
    ("ND49_2013", "Nghị định số 49/2013/NĐ-CP", "49/2013/NĐ-CP", "2013-07-01", "2021-01-31",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGoTg_pQkAQUFVKTHIK06W9jG4LEEUuPV1WFY9HnjIVnW8mwv3ZZmrn9j8FU3QtB_YMr2Vmvc9xQWSZGtgoMG1sB9kZHocPM0sHKQs-1eer_wECK7c3OAXfdVRX8S61OwLTzjE="],
     "tiền lương", False),
    ("ND55_2013", "Nghị định số 55/2013/NĐ-CP", "55/2013/NĐ-CP", "2013-07-15", "2019-05-04",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF3d2_oPFV-JV3pWsarYzzHyOgPDTHSuvArMJzniHQL9SlHW81tHoKsWSlkvDrdezWfEI95l0wJ9aX5EzzZ4Dc47q5XF9RetNI_kAULKJRvLj53Z_ayAbFuPoMrSyDpxuybc3k="],
     "cho thuê lại lao động", False),
    ("ND85_2015", "Nghị định số 85/2015/NĐ-CP", "85/2015/NĐ-CP", "2015-11-15", "2021-01-31",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGSpe5fo0MxXGi586fTlpOknHhsV7RNFoK1r3SXle04yCHdCFEv5805pLOSbRjZeJqulUtlN_XXQfc-1f_swrjxcLbuhJtENTviWK1aYZv8QKdEzfVJYbwM-u3nLWaZNjX8DJI="],
     "lao động nữ", False),
    ("ND27_2014", "Nghị định số 27/2014/NĐ-CP", "27/2014/NĐ-CP", "2014-05-25", "2021-01-31",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFDcxSHbk7doF2U7SoU942LzKmtywXRseyqYv1lIUH29nhA8E3GriZf68GHG6B_YUrgtp5hkiQRu8NTCphfY2axhpFlspNY_7EEkSUdKDRliU7JfLL8ZvZVID0ToIDpisQlDJo="],
     "giúp việc gia đình", False),
    ("ND24_2023", "Nghị định số 24/2023/NĐ-CP", "24/2023/NĐ-CP", "2023-07-01", "2024-06-30",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG5-mp9DifxTt30S95BEUm4K5rgf8TjiawT75xlhasPIzpsKGJ-TiV3cHIixAnAqhTLADniV559Cu0kAkTohz3uvNBGqh4u2ZVntvTAuEfzMUxyqVVzF7LiykkDTzzkFhZ7iRM="],
     "lương cơ sở", False),
    ("TT19_2003", "Thông tư số 19/2003/TT-BLĐTBXH", "19/2003/TT-BLĐTBXH", "2003-10-15", "2015-02-28",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHKKZAptLcyfdXzkggwaQ0dwMlLnTRMrsAtmRCBGkXrj_Mmun2rDeqKiH__XjI5mE63QbEZ05w1B7EjW3Q3379zr28tpV1mCAwN_gnNJUpfO4rngSRhYgGxOzdmhNzI9O8x_A=="],
     "kỷ luật", False),
    ("TT47_2015", "Thông tư số 47/2015/TT-BLĐTBXH", "47/2015/TT-BLĐTBXH", "2016-01-01", "2020-12-31",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGBh6pt29TfHrFElvQI9oSx8Hc64JkiP6bmsdEcRhJt-YmEygV9nEOOZczSd0BtfBMht2XHqOaG71AxG-_Cqr8dnL5Obc42nh5wMo4RjMbQqPjX9QXU3TY2c1rqlX30foGpnLY="],
     "hợp đồng lao động", False),
    ("TT59_2015", "Thông tư số 59/2015/TT-BLĐTBXH", "59/2015/TT-BLĐTBXH", "2016-01-01", "2025-06-30",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQExOMXIYqfkaqcMi4JuNIhiSLUZSv3vvKjY5S10DwGHwBX6ZFVu1lZwbTUb1q1-XfqWocTuLWRL-A-5hyN5gB8SJ3GJ6agSG6rxgKTtRUd5Nf8bZgALmy_MsyqTkmRWyPq1ZA=="],
     "bảo hiểm xã hội", False),
    ("TT28_2015", "Thông tư số 28/2015/TT-BLĐTBXH", "28/2015/TT-BLĐTBXH", "2015-09-15", "2025-12-31",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHlSAu5fm8JU0wMuiZ-0aADPnSFKLBukfYmkz_qppyTF-pJonvVTLsNb-XEjBuBAKr4YZ9RaTww3puYY-_hbRcpZsyDCbJz9x8SlPe7y_vzmWCRFJrSNDw2UyjufGc4Ykp2qA=="],
     "bảo hiểm thất nghiệp", False),
    ("TT111_2013", "Thông tư số 111/2013/TT-BTC", "111/2013/TT-BTC", "2013-10-01", "2026-06-30",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGp03HaDsmSEy0H97s8d4NTlo19Ip6GuuuZr78VCGcjDGd8qg9-nx2hWRrRC0Gkcq50A5dgrWbkbfJph_ejPt0e02TkLsvJoGTOkLPIdTxJle3wIfBGFSVHq6Ujg4-ZeSQOrjh4LbwZTwZzTA=="],
     "thuế thu nhập cá nhân", False),
    ("TT92_2015", "Thông tư số 92/2015/TT-BTC", "92/2015/TT-BTC", "2015-07-30", "2026-06-30",
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEYcNPnphKIrHzD9CMIZTcUP6fqZ3-dW6jwR2jifws8zaUfPufMkTc9yNU8hq6Cp3b2gETLbGjDQdPLKeaNL--kW0y3-qQu1So0i0FKrmGbZ8I6cpR5MEt091KMphxme5HpgldyMeq48KN6NwqGVWnIjMvgv0ozEQ=="],
     "thuế", False),
    ("TT25_2022", "Thông tư số 25/2022/TT-BLĐTBXH", "25/2022/TT-BLĐTBXH", "2023-02-01", None,
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEeq44UNXj-kPyUSodOEhb008Y8pFtTo7n9vzAN_L2RmNmBy5heaysI3bUI1axfoByV_Zq4f8KnZAE5rcKCw9OVDGOqsJ8afVSJ7eWEx40v4GS1ndFUJLBHBNn1kXRIQPvqEeNwm4jJFsMCYQ=="],
     "phương tiện bảo vệ cá nhân", False),
    ("NQ05_2019", "Nghị quyết số 05/2019/NQ-HĐTP", "05/2019/NQ-HĐTP", "2019-09-01", None,
     ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEpUFMMlwLzwRBIXj3OIBn12RLi_K0IooMOL8PAJIn25cwsMz8qwXj97NHlwba-2fnji4uSPcnC0cZI7WWmW43nulO05kHGFUMPFck5E_NjQOLlhXIV2SOuyFsMtzjO7N6P03bS"],
     "bảo hiểm", False),
    ("AL20_2018", "Án lệ số 20/2018/AL của Hội đồng Thẩm phán TANDTC", "20/2018/AL", "2018-12-03", None,
     [
         "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFwiGLs_RFi-deIml4gdzyHZdNjyZ61P_08XlpTmgjNNH_Sc-3cbwED__4h6aVtgizuJ4wO4NzQZNf96TqJ08XeHAOy0G1MRUG8ymo2Lhw6IbmarXiQB-KMr6cNdZGNt2_VKSQ5-gY7y97fySqlXWiuDl9IfK6UUYPsq6K_tboYlfHM3ojoEGY1bg1035jwpVi6bRvyX2R5pLFnDBf2IZBI4Q==",
         "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF31k-PzhskBIK1Qr5r7HS1FSmRBKu7J_wbHPnKPbqdd94s0R7h5WRYa0NCEWk64FXELTy2UdX4PbesEZT8g5m9LnjgaDA7KI7e92sLrPUmHYix4sFP3BATqm-XAANhP6s_M_xdjhpyi0H1RxEft2isurMqEqQYIeTvTCKdZ5vfkvhxuB8f",
     ],
     "thử việc", True),
    ("AL69_2023", "Án lệ số 69/2023/AL của Hội đồng Thẩm phán TANDTC", "69/2023/AL", "2023-11-01", None,
     [
         "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFpBYd4Ls9LdpU0YBIUukxNOLm-NVCS36Snl__yDksUshSMxFYynJ2xIM8BaZ9Dez2StncS47WBqMCVFhfYg6V27-FQ3EFZz78Y7ni1z4X0Aj3u1FKfgMpu0qH3BKYOrdZMx1K1m7r_Cj9giquIQbNragOFSwA=",
         "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGU_JVVhNDu-U37li5B1JY5nMYWfPkE4ySScsF3i8L4oVlZJrdv4kCu2shcvZJQzdMRJj1DlVJ7_87gng21yO4wGw0to-YaRqstpHZZCsUBP6wxHPuO86zVd21sUHjl3ZsT3rcw3bFnSOrD_pskkZvV2f5pD41PJuCLgSxmvjZqyYtxi25z",
     ],
     "không cạnh tranh", True),
]


def _parse_precedent(text: str, doc_id: str, doc_name: str, version: str, eff_from: str, eff_to: str | None) -> list[dict]:
    """Parse Supreme Court Precedent (Án lệ) into clean structured sections (Khái quát / Nội dung án lệ)."""
    txt = unicodedata.normalize("NFC", text)
    # Extract Khái quát nội dung của án lệ and Nội dung án lệ sections verbatim
    sections: list[tuple[str, str]] = []
    m_khai = re.search(r"(Khái quát nội dung(?: của)? án lệ.*?)(?=NỘI DUNG VỤ ÁN|NHẬN ĐỊNH CỦA TÒA ÁN|NỘI DUNG ÁN LỆ|$)", txt, re.S | re.I)
    if m_khai and len(m_khai.group(1).strip()) >= 80:
        sections.append(("1", m_khai.group(1).strip()[:2400]))
    m_nd = re.search(r"(NỘI DUNG ÁN LỆ.*?)(?=_{3,}|Chú thích|Tải về|Bản in|$)", txt, re.S | re.I)
    if m_nd and len(m_nd.group(1).strip()) >= 80:
        sections.append(("2", m_nd.group(1).strip()[:2400]))
    if not sections:
        # Fallback: take concise core summary block containing Tình huống án lệ / Giải pháp pháp lý
        m_th = re.search(r"(Tình huống án lệ.*?)(?=NỘI DUNG VỤ ÁN|$)", txt, re.S | re.I)
        if m_th:
            sections.append(("1", m_th.group(1).strip()[:2400]))
    out = []
    for idx_s, body in sections:
        body_clean = re.sub(r"\s+", " ", body).strip()
        out.append({
            "citation_id": f"{doc_id}:art{idx_s}",
            "document_id": doc_id,
            "document_name": doc_name,
            "version": version,
            "article": idx_s,
            "clause": None,
            "point": None,
            "parent_path": [doc_id, f"art{idx_s}"],
            "content": body_clean,
            "effective_from": eff_from,
            "effective_to": eff_to,
        })
    return out


def fetch_one(spec: tuple) -> dict:
    doc_id, doc_name, version, eff_from, eff_to, urls, must_kw, is_prec = spec
    s = requests.Session()
    for u in urls:
        try:
            fu, txt = extract_from_url(s, u)
        except Exception:
            continue
        if len(txt) < 400 or must_kw.lower() not in txt.lower():
            continue
        if is_prec:
            provs = _parse_precedent(txt, doc_id, doc_name, version, eff_from, eff_to)
        else:
            provs = parse_provisions_from_text(
                txt, document_id=doc_id, document_name=doc_name, version=version,
                effective_from=eff_from, effective_to=eff_to,
            )
        if not provs:
            continue
        (OUT_DIR / f"{doc_id}.jsonl").write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in provs) + "\n", encoding="utf-8"
        )
        return {
            "doc_id": doc_id, "status": "OK", "provisions": len(provs),
            "url": fu, "sha256": hashlib.sha256(txt.encode("utf-8")).hexdigest(),
            "sample": provs[0]["content"].replace("\n", " ")[:72],
        }
    return {"doc_id": doc_id, "status": "MISSING", "provisions": 0}


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    res_list = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for r in ex.map(fetch_one, TIER2_URLS):
            res_list.append(r)
            print(f"  {r['doc_id']:12s} | {r['status']:7s} | provs={r['provisions']:4d} | {r.get('sample','')}", flush=True)
    ok = [r for r in res_list if r["status"] == "OK"]
    miss = [r["doc_id"] for r in res_list if r["status"] != "OK"]
    print("=" * 96)
    print(f"TIER-2 BATCH 1: {len(ok)}/{len(res_list)} OK | +{sum(r['provisions'] for r in ok)} provs | Missing: {miss}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
