# N2 (Data Lead) MS-3 Evaluation Receipt — D1 M7, X-26 LOGO & C5 Audit (2026-12-08)

- **Scope:** Dev-only (`D1 = HDLD001–HDLD004`, 174 `EXACT` Gold spans, 178 predicted clauses). Zero `T1/T2` (`HDLD005+`) data accessed or staged. Zero live model calls in this verification.
- **Author:** N2 (Người 1 / Data Lead)
- **Independent Reviewer Sign-Off Required:** 1 reviewer (N1 or N3) for `X-25` corpus approval (`allow_draft=False` in parent repo) and `OI-10` / `C6` freeze.

## 1. D1 M7 Aggregate Results (`M7_GREEDY_IOU_0_5`, `min_support = 5`)

Reproduced offline by `scripts/evaluate_d1_x26_logo.py` against `data/evaluation/d1_m7_scorer_input_2026-12-08.json` and archived at `reports/evaluation/d1_m7_x26_ms3_2026-12-08.json`:

| Metric | Value | Notes |
| --- | ---: | --- |
| Macro-F1 (12 labels, `min_support=5`) | **0.655349** (`0.6553`) | Exact match with `RECOVERY2/M7_REPORT.json` |
| Micro-F1 | **0.668478** | Precision `0.634021`, Recall `0.706897` |
| Micro TP / FP / FN | **123 / 71 / 51** | 137 aligned pairs (31 `EXACT`, 106 `SHIFTED`) |
| Primary Label Accuracy | **0.695402** (`121/174`) | Exact label-set match `117/215` (`0.5442`) |

### FP / FN Root-Cause Breakdown
- **FN = 51:** `37` unmatched Gold spans (`IoU < 0.5`, of which `27/37` are in `HDLD003` due to coarse prediction spans merging multiple Gold spans) + `14` aligned pairs with wrong predicted label.
- **FP = 71:** `35` unmatched predicted labels with **zero Gold overlap** (predominantly `OTHER` outside Gold scope in `HDLD004`) + `16` unmatched predicted labels with partial Gold overlap (`IoU < 0.5`) + `14` aligned wrong-label predictions + `6` extra labels on multi-label TP pairs.

## 2. X-26 Leave-One-Group-Out (`similarity_group`) & Cluster Bootstrap 95% CI

Grouping from `data/contracts_metadata.csv`:
- `SIM_A`: `HDLD001`, `HDLD002`
- `SIM_B`: `HDLD003`
- `SIM_C`: `HDLD004`

| Similarity Group | Held-out Scopes | Held-out Micro-F1 | Held-out Macro-F1 (`min_support=1`) | Held-out Macro-F1 (`min_support=5`) | Complement Macro-F1 (`min_support=5`) |
| --- | --- | ---: | ---: | ---: | ---: |
| `SIM_A` | `HDLD001, HDLD002` | `0.7630` | `0.7517` | `0.7146` (7 labels) | `0.5370` |
| `SIM_B` | `HDLD003` | `0.5962` | `0.3920` | `0.5579` (6 labels) | `0.6913` |
| `SIM_C` | `HDLD004` | `0.5714` | `0.5941` | `0.5352` (3 labels) | `0.6499` |

**Deterministic Cluster Bootstrap 95% CI (`iterations=1000`, `seed=0`, 3 clusters):**
- Micro-F1: `[0.5804, 0.7630]`
- Macro-F1 (`min_support=5`): `[0.4704, 0.7517]`
- Primary Accuracy: `[0.5254, 0.8205]`

## 3. C5 & C6 Governance Status

- **`C5`: `NOT_MEASURABLE`** (cannot compute a valid first-attempt C5 rate without new model calls):
  - Attempt 1 (`num_predict = 768`): 10/12 batches parsed (`138` items, `0` mixed-`OTHER`). Batches `HDLD002_B2` and `HDLD003_B2` (`40` input clauses) returned HTTP 200 with invalid JSON and `run_measure.py` did **not** retain raw HTTP response bodies.
  - Recovery (`RECOVERY2`, `num_predict = 2048`): `HDLD002_B2` (`848` output tokens) and `HDLD003_B2` (`788` output tokens) parsed cleanly (`40` items, `0` mixed-`OTHER`). Because token budgets differ (`2048` vs `768`), recovery items cannot be pooled into attempt-1 C5.
- **`C6`: `OPEN`** — `label_map.yaml` weights are kept frozen (except approved additions) to prevent overfitting on 4 D1 contracts, pending cross-role `OI-10` sign-off with N1/N3.

## 4. MS-3 Version Pins

- `d1_contracts`: `HDLD001`, `HDLD002`, `HDLD003`, `HDLD004`
- `taxonomy_version`: `v05`
- `corpus_target_version`: `legal_corpus_2026-12-08_n2_v2_rc1_draft` (`release_status: DRAFT`, staged in parent repo `data/legal_corpus_v2_draft/`)
- `graph_target_version`: `data_graph_2026-12-08_n2_v2_rc1`

## 5. Pre-Existing Upstream Test-Tracking Notice (Maintainer Action)

This PR adds **zero** `T1/T2` files and does not rewrite upstream git history. Maintainers should separately review pre-existing tracked files already on `main` prior to this PR:
- `data/evaluation/hard_test_v06_rc1.jsonl`
- `HDLD004` (`test` split) and `HDLD005`–`HDLD006` in `data/raw/contracts/`, `data/processed/raw_text/`, `data/processed/clauses_v0*.csv`, and `data/splits/provisional_v0*.json`
- `docs/reviews/T1_M2_candidate_packet_v02.csv`
