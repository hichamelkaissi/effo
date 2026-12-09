# E4c: Mathematical and inference record integrity

Alpha 10 through E4b. Production axioms, SHACL shapes, formal OWL control inventory and scope classifications unchanged.

- E4C-01: expression records, functions and notation are discovered by explicit type or their record-specific fields; explicit named typing and existing field checks cannot be bypassed merely by removing the type or root. This is not a graph-wide audit of every detached AST node or symbol.
- E4C-02: optimisation, finite probability space, finite random variable, statistical inference and estimate records are discovered by type or profile-specific fields. `randomSpace` alone is deliberately excluded from finite random variable discovery because its domain is the broader RandomVariable class. Detached atomic masses and assignments are not comprehensively audited here.
- E4C-03: expression and inference decimal parsing share a finite xsd:decimal lexical check on the RDF literal available to the validator. Exponent syntax, underscores, commas, whitespace and nonfinite forms are rejected if preserved. This is not a lossless Turtle ingestion guarantee: prior parser normalisation can erase lexical evidence. Existing exact rational quantity conversions and finite probability arithmetic remain unchanged.

## Evidence

Local full suite: 400 passed, 35 skipped, 627 warnings in 4.35 seconds (`python -m pytest -q --disable-warnings --junitxml=/tmp/e4c-results.xml`). 26 additional cases: missing types, isolated fields, invalid lexical forms, exact decimal and finite moments, currency and quantity-kind boundaries. Existing 374 passing cases remain passing. No new mathematical solver, theorem prover, general dimensional calculus, stochastic operator support, or alpha-equivalence algorithm introduced. Existing bound-variable tests continue to pass. The requirement ledger records partial supporting evidence for CQ-30 and later-stage CQ-39/40/41/42 without changing their scope or certification. Complete CI execution pending (expected 435 Python/SHACL cases and 66 OWL PASS entries).

## Remaining scope

MAT-01 through MAT-07 remain later-stage requirements under the original draft scope. Full expression exchange, binding/capture acceptance for broader operators, scoped proof, dimensional algebra and numerical tolerance contracts remain outstanding. SCI-02's full model component reconstruction is not certified. Do not infer theorem validity from structural well-formedness.
