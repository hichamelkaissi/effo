# Phase 1.2d.1 — Content classification (Alpha 10)

Baseline: uploaded repository plus Batch V and VI. Specifications and scope are unchanged. CQ-35 is F+L (EPI-01 foundational; SCI-06 later). This is a bounded explicit-data profile, not complete certification of either requirement.

## Decision

Content kind, scientific use and stance are orthogonal axes. A descriptive claim can be an assumption, hypothesis or observation in different contexts; a report of a normative recommendation need not endorse it. The normative proposition represents quoted conditional recommendation content, not a moral truth or asserted policy obligation. No changes to the classical expression constructors or truth evaluation are implied. `contentKind` is optional on existing propositions, with one recognised kind when explicitly supplied in this curated profile. No defaults; unclassified remains unclassified. The positive theoretical kind is a narrower positive category, not a claim that descriptive statements are not positive. `conditionalObjective` is optional and points to distinct named proposition content; it does not encode a welfare function, optimisation or the satisfaction of an objective. A proposition reporting that a recommendation was made is distinct from the recommendation itself. A normative recommendation cannot itself be assigned ObservationRole in this explicit profile. The guard is not a universal OWL disjointness axiom. ObservationRole is allowed in a scientific investigation by the scientific validator. Existing records do not require migration to a default classification.

## Evidence

`tests/test_remediation_d1.py`: CQ-35 explicit graph retrieval, independent roles/stance, duplicate/unknown/missing kind, invalid objective target/self reference/wrong kind, normative observation and untyped target. SHACL tests run with inference none to check explicit types. `Validate.java`: two positive controls and bounded non-entailment of observation and affirmation; CI execution pending. These tests do not certify full linked assertion records or all possible entailments.

All five ontology version IRIs advanced to alpha.10; alpha.9 inventory retained, alpha.10 inventory added. The old dependency and byte identity tests now verify the new inventory while comparing unchanged-version bytes against the historical baseline. The version inventory is not a semantic difference proof. The ledger and requirement links reflect partial CQ-35 coverage, not certification. New terms remain experimental.

Local suite: 228 passed, 28 skipped (SHACL dependencies unavailable), 625 warnings. Maven/HermiT unavailable locally. Both CI jobs must pass. Remaining: complete epistemic roles, classification attribution and revisions, welfare objective semantics (later profile), linked context recovery, other residual CQs, full requirement-level acceptance and all release gates. No books required for this bounded implementation; no claims about normative economics literature are made.
