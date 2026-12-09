# B3 — Scientific, provenance and epistemic acceptance

Scope: SCI-01–02, PRV-01–05, EPI-01–03, unchanged draft. This is partial acceptance evidence, not certification. Baseline: reconstructed B2 workspace derived from the latest complete uploaded repository and incremental packages.

The integrated fixture combines context_positive, temporal_positive, provenance_positive and foundation_b3, replacing the second assessment's method with a separately versioned method in the test setup. It exercises explicit model identities, contextual roles, source version and locator retrieval, independent extraction activities, derivation lineage, competing stances, and assessment target/scale separation. All records remain unchanged during validation. No truth or identity inference is asserted by these tests.

Two corrections: derivation cycle checking now uses iterative parent-first traversal, avoiding recursion depth limits (1,101 records tested, including a cyclic variant and a shared-parent diamond); validate_science supports independent package imports as well as existing direct imports. No production axioms changed. The initial targeted test collection exposed the package import defect; corrected before the final run.

Actual local suite: 483 passed, 45 skipped, zero failures/errors, 647 warnings, 6.00 seconds. New cases: 19 passed, 2 skipped (SHACL). Expected complete CI: 528 Python/SHACL cases and 78 OWL PASS entries, not executed here. See acceptance-b3.json and pytest-alpha10-b3.xml. The requirement audit executed against the updated ledger. Prior formal evidence is historical, not a fresh run.

Limitations: explicit named identity is not semantic inequality; no authentication of source anchors, proof validation, full scientific-use classification, or general assessment aggregation. The statistical uncertainty fixture is a scalar assessment, not a confidence interval. Full acceptance of the ten requirements and latest formal verification remain outstanding. No change to scope or release authorisation.
