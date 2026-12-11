# EFFO — Revised contextual applicability ZIP (v2) — upload guide

**This ZIP completely replaces the earlier unuploaded contextual-applicability ZIP. Do not apply both.**

Baseline for review: `hichamelkaissi/effo`, `main` at commit `0855afa5df33bcffb7b8c0cdee6a69a1f1a2daaf` (11 December 2026). No old EFFO files are replaced. ZIP entries must be uploaded as **seven new files**, preserving their repository-relative folders. If HEAD has changed, inspect for collisions before uploading.

## Included new files

- `constraints/profiles/epistemology/contextual-applicability-review.ttl` — opt-in SHACL-SPARQL workflow profile, separating source-to-target transfer from independently supported target conclusions.
- `tests/fixtures/epistemology/contextual-applicability-finance.ttl` — finance with a separate target warrant.
- `tests/fixtures/epistemology/contextual-applicability-unseen.ttl` — unresolved transfer in a previously unseen engineering environment.
- `tests/fixtures/epistemology/contextual-applicability-robust.ttl` — successful candidate transfer despite a contextual difference, supported by a bridge warrant.
- `tests/test_contextual_applicability_review.py` — positive/adversarial and novel-domain competency tests.
- `docs/architecture/contextual-argument-applicability.md` — epistemic rationale, formal and scientific boundaries, benchmark design.
- `docs/validation/contextual-applicability-upload.md` — instructions.

## Upload and validation

1. Extract this ZIP. Copy its files to the **root of your repository** (not inside an extra ZIP-named directory).
2. Do not overwrite historical OWL, existing SHACL policies, workflows or manifest locks.
3. Run `python -m pytest -q tests/test_contextual_applicability_review.py` in a checkout after installing `requirements-dev.txt`.
4. Commit using `test: distinguish contextual transfer from independent target support`.
5. Examine **Foundation validation** and **Modular competency validation** workflows and their job details. Confirm strict pySHACL regressions and unified evidence before treating the increment as accepted.

## Validation scope before upload

- Focused standalone RDFLib/SPARQL tests passed in the packaging environment: **39 passed, 1 skipped** (full-repository integration requires checkout).
- RDF/Turtle parses for all four TTL files. The six optional SPARQL constraints are exercised by the test suite.
- `pySHACL`, Maven and HermiT and full-repository CI have **not** been executed locally; GitHub CI is still needed.
- These are synthetic competency fixtures, not external empirical data or ground-truth scientific demonstrations.

## Interpretation

The source inference, the transfer inference, and any independent target inference are separately linked. An explicitly challenged transfer and an independently supported target conclusion can coexist. A targeted defeater affects only the inferential pathway it challenges. No assessment label implies truth, knowledge, proof, falsity, or universal transferability. The canonical EFFO ontology and its axioms have not been modified.
