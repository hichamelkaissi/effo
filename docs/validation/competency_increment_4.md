# Phase 1.2c.4: formal semantic boundaries and modularity

Baseline: the local working tree assembled from the uploaded repository snapshot and competency batches I-III. Baseline rerun: 187 passed, 16 skipped, 623 warnings. No ontology axioms or original specification changes; no workflow changes. The existing Maven entry point calls a new isolated Java helper. The live repository and new CI results have not been checked.

| CQ | New acceptance slice | Remaining work |
|---|---|---|
| CQ-24 | Inverse entailment and reverse non-entailment in synthetic relation | Actual loan/role pattern |
| CQ-52 | OWL existential restriction consistent without named edge; SHACL rejects missing explicit value | CI execution of both controls |
| CQ-60 | Inspect module versions and exact import graph; reject unknown imports and cycles | Version-pinned imports and domain/bridge dependencies |
| CQ-62 | Add synthetic module without mutating baseline; bounded semantic non-entailment | Real domain extension and broader regressions |
| CQ-64 | Valid OWL 2 DL control and deliberately non-simple functional property | CI execution |
| CQ-65 | Consistent ontology with unsatisfiable named class | CI execution |
| CQ-66 | Explicit instance of impossible class makes ontology inconsistent | CI execution |
| CQ-67 | SHACL exact-one cardinality, missing/extra values, focus/path/component checks | Full assertion-record validation and target coverage |
| CQ-81 | Detect changed entailment under a consistent extension; baseline unchanged | Migration decision enforcement, broader signature coverage |

The synthetic Java checks use a separate manager and do not alter the production ontology. The Python explicit cardinality controls use the same record/property/missing individual IRIs as the Java existential control. They test different semantic regimes, not logical contradiction from an absent edge. The module inventory test deliberately pins Alpha 9 version identifiers; update it with an explicit version transition. Finite regression cannot prove conservative extension. The new ledger field `batch4` lists relevant files and outstanding evidence. A supplied contract is not necessarily an executed contract.

## Execution

`python -m pytest -q --disable-warnings`: 192 passed, 19 skipped, 623 warnings in 1.82s. Five additional local tests passed; three additional SHACL tests skipped because pySHACL is unavailable. Maven and OWL API/HermiT jars were not available locally, so Java compilation and all new Java controls remain unverified until CI. Existing GitHub workflow invokes `Validate`, which calls `CompetencyChecks.run()`; no workflow upload required. Both jobs must succeed and their reports must be inspected. Do not count new formal contracts as executed before that happens.

40/59 foundational or mixed-scope questions have supplied partial contracts (including pending execution), 19 remain open; 24 later-stage questions remain under draft scope. G5 is not certified. No books needed for these engineering checks.
