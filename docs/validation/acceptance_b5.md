# B5: formal validation and reproducibility

Alpha 10; scope unchanged. Basis: acceptance_review_e4e.md. The prior B4 baseline reproduced 499 passed, 45 skipped. This increment adds eight Python regression cases and strengthens the existing evidence pipeline. No ontology axioms or formal reasoning controls changed.

## Findings and remediation

- A JUnit report could contain fewer cases than were collected, or inconsistent suite totals, while still contributing apparently passing unified evidence. Strict JUnit parsing now checks suite summaries, rejects conflicting outcomes and invalid nesting, and checks the exact test identity set against the pytest collection report. The ordinary historical audit still permits absent summary attributes for compatibility with synthetic test fixtures; supplied totals are checked.
- Strict CI previously checked only dependency presence. It now checks the exact direct versions in requirements-dev.txt and records the installed versions. The collection plugin rejects pytest deselection. The unified job consumes collection.json from the same Python job along with its JUnit and audit report.

## Execution evidence

`python -m pytest -q --disable-warnings -p scripts.validation_collection --effo-collection-report=/tmp/b5-collection.json --junitxml=/tmp/b5-results.xml`: 507 passed, 45 skipped, 647 warnings, 6.55 seconds. All 552 collection identities match. A deliberate `--collect-only ... -k test_b5_collection_identity` run returned 4 (551 deselected). `python scripts/run_strict_validation.py` returned 1: local pytest 9.0.2 differs from 8.3.5; PySHACL absent. Maven unavailable. `python -m scripts.requirement_audit` succeeds against the fresh report after ledger update. CI has not yet executed this increment. Expected full count 552 Python cases and 78 OWL PASS entries, conditional on successful execution. The unified audit must remain release_ready=false.

## Requirement-specific acceptance

| ID | Evidence and remaining obligation |
| --- | --- |
| QA-01 | Existing profile contract unchanged; obtain fresh OWL report from CI. |
| QA-02 | Existing consistency and satisfiability controls unchanged; obtain fresh OWL report from CI. |
| QA-03 | Existing explicit-record SHACL cases retained; 45 locally skipped cases need CI and review of shape-target completeness. |
| QA-08 | New exact collection/report identity checks, strict pinned direct dependency versions and local execution record. Full reproducibility needs CI; transitive dependency hashes not fully locked. |
| QA-11 | Existing logical controls and comparators retained; evidence integrity negative cases added, but they do not independently prove entailment or non-entailment. |
| RDF-02 | Separate SHACL/Python and OWL jobs retained; combined evidence must not conflate the regimes. Current complete CI reports still required. |

## Limitations

Collection identity comparison follows the current pytest Python-node naming convention, not every third-party test collector. The collection file is produced by the same trusted CI process, not an independent cryptographic attestation; a coordinated modification of collection and results is not detected. Deselection is rejected, but changes to test discovery or the test corpus itself require source review. Direct version pins are not a full transitive lock. Existing test and source fingerprints provide partial evidence only. Scope approval and requirement certification remain outstanding.
