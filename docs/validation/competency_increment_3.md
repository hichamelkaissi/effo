# Phase 1.2c.3: temporal, registry, RDF and provenance contracts

Baseline: local repository working tree used for Phase 1.2c.2 (uploaded snapshot plus subsequent competency packages). Live GitHub and latest CI results not checked. Original scope remains draft and unchanged. Design guide consulted: wentorai/research-plugins ontology-design-guide. No ontology, workflow, validator or original specification changes.

Eight new partial competency contracts and one ledger integrity test are in `tests/test_competency_batch3.py`. The ledger identifies each test and its outstanding acceptance conditions. Existing fixtures are reused and extended only in memory; the tests are not full economic record conformance checks.

| Question | Evidence | Residual gap |
|---|---|---|
| CQ-03 | Audience-specific availability before/after cutoff, independent of publication | Rating-specific fixture, complete negative contract |
| CQ-23 | Nonblank labels/comments for registered terms; unannotated candidate detected | Shared release validator, canonical IRI resolution |
| CQ-26 | Unknown versus unbounded end; ongoing observation not extrapolated; month-straddling cutoff; equivalent UTC instants | Year granularity, full retrieval |
| CQ-28 | Publication separate from nonapplicable validity in synthetic retrieval slice | Complete theorem and provenance fixture |
| CQ-51 | Graph-isomorphic N-Triples and RDF/XML round trips retaining typed literal lexical identity | Turtle lexical fidelity (see finding below) |
| CQ-73 | Nested NOT/AND, OR and implication; round trip and invalid arity/cycle rejection | Formal non-entailment |
| CQ-74 | Registered object mode, rejection of unknown designator, literal in object mode and relative predicate IRI; no explicit materialisation | Formal non-entailment; other modes are covered in existing regression tests |
| CQ-79 | Missing source version/locator rejected for approved corpus assertion, allowed for candidate | SHACL equivalent and retrieval contract |

## Remediation finding: RDF lexical fidelity

An initial CQ-51 test failed on Turtle. In this environment RDFLib serialises a typed integer with lexical form `01` as bare `01`; reparsing produces lexical form `1` even when `NORMALIZE_LITERALS=False`. The RDF terms differ, despite numeric equality. N-Triples and RDF/XML preserved the lexical form in the same experiment. The new acceptance test intentionally covers these two formats only; this does not close the original contract for Turtle. The earlier ordinary fixture Turtle round-trip test remains unchanged. A lossless export policy and adversarial lexical regression cases are required before release. No validator or production export fix is claimed.

The initial isolated test collection also failed because the existing provenance module uses a top-level sibling import; the new test uses the existing test-suite convention of adding the scripts directory to the import path. Packaging/import cleanup remains desirable.

## Results

`python -m pytest -q --disable-warnings`: 187 passed, 16 skipped, 623 warnings in 2.17s. SHACL skips reflect local dependency availability. GitHub CI must rerun. 31/59 in-scope questions now have partial executable contracts, 28 remain open, 24 are deferred by draft scope. No question is certified and G5 remains incomplete. No additional book was required; existing specifications and executable implementation were the primary sources.
