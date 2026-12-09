# B2 — Integrated temporal acceptance

Scope remains the original draft; this increment does not modify ontology axioms. The baseline is the uploaded E4d repository with E4e and B1 applied. The shared absolute-IRI check replaces the weaker temporal-specific check, including malformed percent escapes, invalid bracketed hosts and control characters. No network resolution is attempted.

The synthetic B2 fixture joins actual proposition, expression, source, provenance, observation and recording records; distinct time axes may coincide in value without becoming equivalent. Ratings are attributed content, not materialised facts. A rating change is independent of the GDP correction family. The correction test preserves both 100 and 102 and does not infer growth. An atemporal numerical identity proxy has a dated source with NotApplicable validity; no proof claim is made. Unknown, ongoing, unbounded and imprecise contexts are independently recorded. Existing ADR-04 comparison semantics are unchanged.

## Evidence

Full local execution: {'passed': 464, 'skipped': 43, 'failure': 0, 'error': 0}; B2 cases: {'passed': 17, 'skipped': 2, 'failure': 0, 'error': 0}. PySHACL and Maven unavailable locally; new and previous skipped checks require CI. Expected full Python count 507; unchanged OWL PASS contract 78 (not reverified). Requirement audit executed successfully and retains release_ready=false.

- **TMP-01**: Fixture represents attributed ratings, not asserted real-world truth; review remaining domain applicability and formal acceptance.
- **TMP-02**: Bounded explicit source-audience availability and local recording cutoffs; no inference of public availability or source completeness.
- **TMP-03**: Explicit selected correction family; no automatic family discovery or GDP growth inference.
- **TMP-04**: Ongoing annotation is preserved but does not automatically convert unknown end to unbounded or prove membership; two SHACL cases await CI.
- **TMP-05**: Synthetic atemporal numerical identity proxy, not a full mathematical theorem AST or verified proof; complete source/proof semantics not certified.

The accompanying JSON records exact requirement and acceptance wording and test outcomes; none is certified in full. No scope change or release approval is implied.
