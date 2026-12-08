# Phase 1.2c.2: additional competency contracts

Baseline: uploaded repository snapshot effo-main(1).zip plus the distributed Phase 1.2c.1 package, as present in the local working tree. No live repository verification. Original scope and requirements remain draft and unchanged. No ontology, workflow or validator modifications.

Eleven new retrieval contracts use explicit RDF graphs and set comparison; none establishes OWL non-entailment. The synthetic fixture is a retrieval slice, not a claim of complete record conformance. In particular the liability designator is not registered, the applicability scopes are opaque identifiers, and the role records do not establish loan-specific economic semantics.

| Question | New evidence | Remaining limitation |
|---|---|---|
| CQ-13 | Competing assessment conclusions, source and method | Different study findings and methods; non-entailment |
| CQ-16 | Unbound missing value versus explicit integer zero | Full registered predicate semantics and non-entailment |
| CQ-21 | Explicit entity, role assignment, relation and artefact categories | Category links and logical identity boundaries |
| CQ-22 | Distinct IRIs sharing label | Verified legal identifiers and logical identity |
| CQ-25 | Three contextual participant roles | Contract currency and role validation |
| CQ-27 | Independent observation, publication and recording dates | Complete observation-to-source linkage |
| CQ-44 | Versions and contributor records | Version dates and revision links |
| CQ-48 | Flat seven-component projection plus assertion identifier | Linked closure, lexical fidelity and compound content |
| CQ-49 | Distinct scope and assertion identifiers | Scope semantics and non-entailment |
| CQ-70 | Two propositions over one atom, three assertions | Scope semantics and non-entailment |
| CQ-72 | Explicit negation distinguished from denial | Missing query and formal non-entailment |

An initial VALUES/OPTIONAL query returned only the reported value in the local RDFLib environment. Replaced the left side with an explicit PersistentEntity selection, retaining the unbound row. This is not a general finding about SPARQL implementations.

Local execution: python -m pytest -q --disable-warnings: 178 passed, 16 skipped, 623 warnings in 1.60s. Skips are SHACL tests requiring pySHACL. GitHub CI must rerun after upload. 23/59 foundational or mixed questions have partial executable evidence; 36 remain open; 24 deferred under draft scope. No question is certified. The original question ledger remains intact except for appended contract IDs and status changes for the 11 questions. G5 remains incomplete.

Next: target temporal, predicate registry, round-trip and source-anchor acceptance contracts; then formal reasoning and remediation for unsupported contracts.
