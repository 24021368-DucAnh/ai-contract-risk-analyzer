"""Offline verifier and M10 scorer for the synthetic D3 Dev handoff pack (X-27).

Pure Python 3.10 stdlib (no third-party dependencies). Verifies SHA-256 digests
against MANIFEST.json, confirms held_out_opened is False, validates the 20
synthetic documents (10 contradictory + 10 disjoint-scope controls), and computes
M10 recall, false-alarm rate, and document-cluster bootstrap 95% CIs for both
roles (EMPLOYEE / EMPLOYER) across graph_off and graph_on.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_D3_DIR = REPO_ROOT / "data/evaluation/d3_synthetic_dev_2026-12-01"
DEFAULT_REPORT = REPO_ROOT / "reports/evaluation/d3_m10_handoff_2026-12-08.json"
EXPECTED_LOCKED_SCORER_SHA256 = (
    "09998c3ffc5b470c11ad2cdee10a25215ba86593282deb0b600d368cc44af26b"
)


@dataclass(frozen=True)
class ClausePair:
    pair_id: str
    document_id: str
    clause_a: str
    clause_b: str
    contradictory: bool


def _sha256_file(path: Path) -> str:
    # Normalize CRLF -> LF so Windows core.autocrlf checkouts match LF MANIFEST digests.
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _bootstrap_cluster_ci(
    clusters: dict[str, list[ClausePair]],
    flags: dict[str, bool],
    *,
    contradictory: bool,
    iterations: int = 1000,
    random_seed: int = 0,
) -> tuple[float | None, float | None]:
    doc_ids = sorted(clusters)
    if not doc_ids or iterations <= 0:
        return None, None
    rng = random.Random(random_seed)
    estimates: list[float] = []
    n_docs = len(doc_ids)
    for _ in range(iterations):
        sampled = [clusters[rng.choice(doc_ids)] for _ in range(n_docs)]
        rows = [
            p
            for group in sampled
            for p in group
            if p.contradictory is contradictory
        ]
        if rows:
            estimates.append(sum(flags[p.pair_id] for p in rows) / len(rows))
    if not estimates:
        return None, None
    estimates.sort()
    low_idx = int(0.025 * (len(estimates) - 1))
    high_idx = int(0.975 * (len(estimates) - 1))
    return estimates[low_idx], estimates[high_idx]


def _score_mode(
    pairs: list[ClausePair],
    docs_pred: list[dict[str, Any]],
    *,
    require_ambiguous: bool,
    iterations: int = 1000,
    random_seed: int = 0,
) -> dict[str, Any]:
    links: set[tuple[str, str, str]] = set()
    for doc in docs_pred:
        doc_id = doc["document_id"]
        for risk in doc.get("risks", []):
            if require_ambiguous and risk.get("basis_type") != "AMBIGUOUS":
                continue
            src = risk["clause_id"]
            for other in risk.get("related_clause_ids", []):
                links.add((doc_id, src, other))

    flags: dict[str, bool] = {}
    for pair in pairs:
        hit = (pair.document_id, pair.clause_a, pair.clause_b) in links or (
            pair.document_id,
            pair.clause_b,
            pair.clause_a,
        ) in links
        flags[pair.pair_id] = hit

    pos = [p for p in pairs if p.contradictory]
    neg = [p for p in pairs if not p.contradictory]
    detected = sum(flags[p.pair_id] for p in pos)
    false_alarms = sum(flags[p.pair_id] for p in neg)

    clusters: dict[str, list[ClausePair]] = {}
    for pair in pairs:
        clusters.setdefault(pair.document_id, []).append(pair)

    rec_lo, rec_hi = _bootstrap_cluster_ci(
        clusters,
        flags,
        contradictory=True,
        iterations=iterations,
        random_seed=random_seed,
    )
    fa_lo, fa_hi = _bootstrap_cluster_ci(
        clusters,
        flags,
        contradictory=False,
        iterations=iterations,
        random_seed=random_seed,
    )
    return {
        "detected": detected,
        "contradictory_total": len(pos),
        "recall": detected / len(pos) if pos else None,
        "false_alarms": false_alarms,
        "control_total": len(neg),
        "false_alarm_rate": false_alarms / len(neg) if neg else None,
        "missed_pair_ids": [p.pair_id for p in pos if not flags[p.pair_id]],
        "false_alarm_pair_ids": [p.pair_id for p in neg if flags[p.pair_id]],
        "recall_ci95_low": rec_lo,
        "recall_ci95_high": rec_hi,
        "false_alarm_ci95_low": fa_lo,
        "false_alarm_ci95_high": fa_hi,
        "cluster_count": len(clusters),
    }


def evaluate_d3_handoff(
    d3_dir: Path = DEFAULT_D3_DIR,
    *,
    iterations: int = 1000,
    random_seed: int = 0,
) -> dict[str, Any]:
    manifest_path = d3_dir / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files_sha256 = manifest.get("files_sha256")
    if not isinstance(files_sha256, dict) or len(files_sha256) < 8:
        raise TypeError("MANIFEST.json files_sha256 must be a mapping")

    verified_digests: dict[str, str] = {}
    for fname, expected in sorted(files_sha256.items()):
        fpath = d3_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing D3 handoff file: {fname}")
        actual = _sha256_file(fpath)
        if actual != expected:
            raise ValueError(
                f"SHA-256 mismatch for {fname}: expected {expected}, got {actual}"
            )
        verified_digests[fname] = actual

    config = json.loads((d3_dir / "CONFIG.json").read_text(encoding="utf-8"))
    inf = json.loads((d3_dir / "INFERENCE_INPUT.json").read_text(encoding="utf-8"))
    pair_out = json.loads((d3_dir / "PAIR_OUTPUT.json").read_text(encoding="utf-8"))
    preds = json.loads((d3_dir / "PREDICTIONS.json").read_text(encoding="utf-8"))
    result_ref = json.loads((d3_dir / "RESULT.json").read_text(encoding="utf-8"))

    if result_ref.get("held_out_opened") is not False:
        raise ValueError("D3 handoff must never open held-out T1/T2 data")

    documents = inf.get("documents", [])
    if len(documents) != 20:
        raise ValueError(f"Expected 20 synthetic D3 documents, got {len(documents)}")

    pair_by_doc = {row["document_id"]: row for row in pair_out["predictions"]}
    pairs: list[ClausePair] = []
    for doc in documents:
        doc_id = doc["document_id"]
        if not doc_id.startswith("D3_V02_"):
            raise ValueError(f"Unexpected non-D3 document_id: {doc_id}")
        edges = doc.get("clause_graph", {}).get("edges", [])
        has_ref = any(
            e.get("edge_type") == "REFERS_TO"
            and e.get("src") == "cl_0002"
            and e.get("dst") == "cl_0001"
            for e in edges
        )
        if not has_ref:
            raise ValueError(f"{doc_id} missing REFERS_TO edge cl_0002 -> cl_0001")
        if doc_id not in pair_by_doc:
            raise ValueError(f"Missing PAIR_OUTPUT entry for {doc_id}")
        pairs.append(
            ClausePair(
                pair_id=f"{doc_id}:cl_0001-cl_0002",
                document_id=doc_id,
                clause_a="cl_0001",
                clause_b="cl_0002",
                contradictory=bool(pair_by_doc[doc_id]["contradictory"]),
            )
        )

    pos_count = sum(1 for p in pairs if p.contradictory)
    neg_count = sum(1 for p in pairs if not p.contradictory)
    if pos_count != 10 or neg_count != 10:
        raise ValueError(
            f"Expected 10 contradictory and 10 control pairs, got {pos_count}/{neg_count}"
        )

    by_role_brd: dict[str, dict[str, Any]] = {}
    by_role_fr32: dict[str, dict[str, Any]] = {}
    for entry in preds:
        role = entry["role"]
        mode = entry["mode"]
        brd_res = _score_mode(
            pairs,
            entry["documents"],
            require_ambiguous=False,
            iterations=iterations,
            random_seed=random_seed,
        )
        fr32_res = _score_mode(
            pairs,
            entry["documents"],
            require_ambiguous=True,
            iterations=iterations,
            random_seed=random_seed,
        )
        by_role_brd.setdefault(role, {})[mode] = brd_res
        by_role_fr32.setdefault(role, {})[mode] = fr32_res

        ref_pair = result_ref["with_pair"][f"{role}/{mode}"]
        if [brd_res["detected"], brd_res["false_alarms"]] != ref_pair:
            raise ValueError(
                f"M10 count mismatch for {role}/{mode}: "
                f"computed={[brd_res['detected'], brd_res['false_alarms']]}, "
                f"RESULT.json={ref_pair}"
            )

    return {
        "schema_version": "d3_m10_handoff_report_v1",
        "scope": manifest["scope"],
        "held_out_opened": False,
        "documents_count": len(documents),
        "contradictory_pairs": pos_count,
        "control_pairs": neg_count,
        "reference_label_source": (
            "D3_SYNTHETIC_HANDOFF_PAIR_OUTPUT_CORROBORATED_BY_RESULT_JSON"
        ),
        "locked_scorer_reference_sha256": config.get("scorer_reference_sha256"),
        "expected_locked_scorer_sha256_match": (
            config.get("scorer_reference_sha256") == EXPECTED_LOCKED_SCORER_SHA256
        ),
        "pipeline_commit_source": result_ref.get("pipeline_commit"),
        "source_counts": result_ref.get("source_counts"),
        "with_pair_reference": result_ref.get("with_pair"),
        "without_pair_same_risk_calls_reference": result_ref.get(
            "without_pair_same_risk_calls"
        ),
        "bootstrap_config": {"iterations": iterations, "random_seed": random_seed},
        "m10_brd_primary": by_role_brd,
        "m10_fr32_ambiguous_only": by_role_fr32,
        "verified_files_sha256": verified_digests,
        "notes": [
            "Synthetic D3 Dev handoff only; no Gold T1/T2 or restricted text bundled.",
            (
                "Pair labels are derived from synthetic PAIR_OUTPUT.json and "
                "cross-checked against RESULT.json with_pair counts against "
                "locked scorer_reference_sha256."
            ),
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--d3-dir", type=Path, default=DEFAULT_D3_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    report = evaluate_d3_handoff(args.d3_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "documents": report["documents_count"],
                "employee_graph_off_recall": report["m10_brd_primary"]["EMPLOYEE"][
                    "graph_off"
                ]["recall"],
                "employee_graph_on_recall": report["m10_brd_primary"]["EMPLOYEE"][
                    "graph_on"
                ]["recall"],
                "employer_graph_on_recall": report["m10_brd_primary"]["EMPLOYER"][
                    "graph_on"
                ]["recall"],
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
