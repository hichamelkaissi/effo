# B4: contextual grammar, recovery and registry acceptance

Baseline: B3 working repository, Alpha 10. Scope and production axioms unchanged.

## Remediation

* Replace recursive ground expression traversal with iterative enter/exit DFS, retaining active-path cycle detection, operand order, shared expression support and rejection of shared RDF list cells. Test a 1,100-negation chain and 1,100-node cycle.
* Reject rdf:first or rdf:rest on rdf:nil when validating compound expressions; otherwise malformed terminator data could be silently ignored by recovery.
* Validate root identifiers before deduplication and sorting; malformed mixed or unhashable root arguments now raise Invalid rather than incidental errors.

## Evidence

16 new local passing cases. Full suite: 499 passed, 45 skipped, no failures or errors (6.54 s, 647 warnings). See the accompanying JUnit report. Requirement audit executed successfully; release readiness not established.

- **CTX-01**: Compound atomic view intentionally unsupported; linked recovery preserves grammar.
- **CTX-02**: No global unique-name assumption or automatic scope equivalence.
- **CTX-03**: Formal non-entailment controls require latest CI.
- **CTX-04**: Only qualification-state profile; general applicability semantics not implemented.
- **CTX-05**: Bounded ground grammar; broader mathematical expression language separate.
- **CTX-06**: Four-way formal distinction depends on prior tests and latest OWL execution; absence is not negation.
- **CTX-07**: Bounded graph closure, external references not expanded; full profile acceptance pending.
- **RDF-01**: Graph-only standard RDF; dataset interchange excluded.
- **RDF-02**: Independent SHACL and HermiT execution pending latest CI.
- **RDF-04**: Fixture registry and bounded signature semantics; no external registry resolution.

## Boundaries

No ontology or Java changes. Local explicit-graph non-materialisation is not formal non-entailment. No new SHACL tests. PySHACL and HermiT execution pending CI. No complete requirement certification. The fixture registry digest is checked but does not independently authenticate a registry; caller supplies the trusted digest.
