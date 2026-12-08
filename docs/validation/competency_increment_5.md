# Phase 1.2c.5: scientific records and lexical export remediation

Baseline: fresh user-uploaded repository archive `effo-main (1)(1).zip`. Correct `.github/workflows/foundation-validation.yml` present; batches I-IV and Java competency source present. No live CI execution inspected. Baseline reproduced: 192 passed, 19 skipped. Ontology Design Guide consulted for general methodology.

## Remediation

`scripts/lossless_rdf.py` exports RDF 1.1 graphs as the N-Triples subset of Turtle, with explicit typed literal quoting and a graph-isomorphism check on reparse. The function fails closed on fidelity failure and rejects dataset/subclass input. Five adversarial lexical cases (integer, signed integer, decimal, double, boolean), language-tagged text and blank nodes pass. This is a bounded export solution, not a general RDFLib parser repair. Consumers must disable literal normalisation on read; already lost source lexical forms cannot be restored. The temporary process-global RDFLib normalisation setting requires serial use (not a concurrent parsing API). No existing ontology axioms or workflow changed. Future exporters must explicitly adopt this function or equivalent tested policy. Dataset and external parser verification remain open.

## Contracts

Nine previously open questions now have partial contracts: CQ-04, 09, 10, 18, 30, 33, 37, 46, 78. CQ-51 gains additional export coverage. The ledger records remaining limitations for each. Tests use explicit RDF graphs and Python, not OWL non-entailment. Fixtures are synthetic slices; some are not complete approved assertion records. In particular, CQ-04 checks local recording/effective cutoffs, not public GDP release availability; CQ-37 checks a point estimate and confirms interval estimation is not supported by that profile. No interval or proof vocabulary invented to force a pass.

## Results and open work

Local full suite: 207 passed, 19 skipped, 623 warnings. Missing pyshacl and Maven/OWL libraries prevent local execution of all formal checks. GitHub CI confirmation is required. 49/59 in-scope questions have partial contracts; 10 remain open; 24 retain draft deferred scope. G5 remains incomplete. Remaining questions: CQ-01, 15, 17, 35, 47, 59, 63, 68, 69, 83. Also retain all residual gaps on previously addressed questions, including release governance, complete provenance, formal non-entailment and interoperability. No additional reference books needed for this increment.
