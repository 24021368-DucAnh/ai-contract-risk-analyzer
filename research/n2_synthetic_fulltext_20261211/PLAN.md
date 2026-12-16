# Batch12 fulltext Implementation Plan

> Execute inline using superpowers:executing-plans. One fresh technical review at the end, no implementer subagents.

**Goal:** Create12newfictional fulltexts and a deterministic variant generator/validator with exact mutation provenance.
**Architecture:** Frozen authored templates/variants→NFC/LF renderer→12opaque-ID texts plus technical manifests and review-intent sidecars; local-only separate packet.
**Tech Stack:** Pythonstdlib/pytest already available; PyMuPDF only for selected official law-page provenance. No dependencies or inference.
**Spec:** SPEC.md and current user request recorded in RIGHTS_AND_SCOPE.json.

## Constraints and review focus

AllHOLD unchanged; no T1/T2/Gold/RC02/model/push/merge. Do not rerun prior54test/sourceaudit/scorer. No actualcontract/copyrightedtemplate copied. Review must examine fulltext coherence acrossclause references, exception/MF factual distinctions, absence of uncontrolled changes, Unicode offset/hash correctness, fake identities, honest family/label/source claims. Tests do not prove legal validity or data independence.

## Task1: Source delta and authoring design
- [x] Reuse selected existing provisions; retain new29cl3/4 andND14563/64 with sourcehash/page locators and original-vs-derived PDF distinction.
- [x] Author3fulltext templates,12version specs, facts/anchors and review-only intent/source links.
## Task2: Generator/validator
- [x] Write new synthetic testsRED for mutation leakage, codepoint offsets, wrongparent/sourcehash, missingdoc, duplicateID, family/split, dangerous paths, fakeGold/runtime claims and deterministic outputs.
- [x] Implement build_batch(spec)/check_batch(root); no network/model/product imports. GREEN onlynewtests; commit.
## Task3: Materialize batch
- [x] Generate12texts once, validate exact contents/reproducibility, inspect allbase/varianttargetblocks and fullbasecontracts.
- [x] Record structural/source limits and currentgates. Do not treat testPASS as legal/modelacceptance.
## Task4: Fresh technical review and finish
- [x] Fresh reviewer exactbranchdiff, fixCritical/Important in one pass with targetedRED→GREEN, keep honest remaining gaps, localcommit only.
