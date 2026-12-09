# Phase 1.2d.3 — Scientific and causal semantic boundaries

Baseline: Alpha 10 with D2 applied. No production ontology changes.

## Defect repaired
The causal validator previously enumerated explicitly typed records only. Removing a record's type could hide malformed graph, query or uncertainty records from validation. Enumerate subjects of the corresponding profile fields as well and enforce the existing explicit named-type requirement. This does not validate arbitrary unrelated triples or all orphan edge/assignment records.

## Executed regression evidence
`python -m pytest -q --disable-warnings`: 246 passed, 28 skipped, 625 warnings (2.26s). Six new tests cover missing type declarations, graph-local intervention isolation, observation/intervention mixing and duplicate intervention assignments. SHACL remains unavailable locally.

## Formal probes (execution pending)
`SemanticBoundaries.java` uses an isolated importing ontology over the actual production closure, with consistency and OWL 2 DL checks before entailment probes. Explicit positive controls cover association, graph membership, observation, result specification, sufficient condition, comparison, conflicting assessments and denial. Negative probes cover world-level causal assertions, graph-edge leakage, observational-to-interventional promotion, result propagation across specifications, sufficient-to-necessary promotion, identity merging, conditional equivalence and denial-to-affirmation promotion. Synthetic association and world-cause predicates are deliberately not production vocabulary; these are limited smoke tests, not validation of future domain mappings. The denial probe checks stance only, not the full explicit-negation contract. Supporting and challenging assessments remain separate records; their presence alone does not establish truth. No causal identification, intervention effect evaluation or general conservative extension is claimed. Java compilation and HermiT execution require CI; do not promote release gates until logs are available.

## Scope
CQ-14 and CQ-58 remain later-scope; supplementary tests do not change this classification. Other ledger links identify related probes, not completed original contracts. No new reference books used. Remaining issues include full applicability semantics, formal explicit-negation and evidence-to-truth probes, complete statistical/causal identification profiles and verification of actual domain predicate mappings.
