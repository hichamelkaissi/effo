# E4a: revision chains and historical reconstruction

Baseline: Alpha 10 through E3; no ontology, registry or OWL control changes.
Scope: TMP-02/03, CQ-04/77, and a CQ-75 input guard. Preserve ADR-04 and contextual representation section 5. This is additional partial acceptance evidence, not release certification.

## Findings and remedies

- E4A-01: graph-wide validation previously did not inspect correction cycles or all explicit revision links. Discover supersedes subjects/objects and revisionActivity subjects; require explicitly typed named assertion records, ancestor closure, acyclic links, named typed revision activities and single effective-time fields. Validate detached revision activities too. Missing effective time remains indeterminate, not a fabricated date.
- E4A-02: recursive ancestry revisited paths and could exceed Python recursion depth. Parent-first topological traversal detects cycles and computes ancestor sets once per record. A successor is eligible only when its own cutoff conditions and all parents' eligibility are established. Preserve contested branches until an eligible explicit merge supersedes them. Archive remains unchanged. Materialised ancestor sets can still consume quadratic space; no production-scale performance claim.
- E4A-03: recording and effective cutoff roles could carry intervals; incompatible domains could mask this invalid structure. Reject specified intervals for cutoff roles before comparing domains; preserve indeterminate unknown/incomparable instants. Reject invalid audience identifiers even for an empty selected family.

## Verification

`python -m pytest -q --disable-warnings --junitxml=/tmp/e4a-results.xml`

Local execution after adding tests: 350 passed, 35 skipped, 627 warnings; 4.01 seconds. The 15 new cases include seven malformed graph controls, two invalid cutoff role controls, missing family ancestry, unknown effective time blocking a descendant, explicit merge, a chain of 1100 corrections, invalid audience and inclusive cutoff boundaries. Existing tests cover audience-specific source availability and retention of revised values. PySHACL and Maven/HermiT were not rerun locally. CI should execute 385 Python/SHACL cases, subject to actual results. The 66 OWL controls are unchanged.

## Residual boundaries

A snapshot operates on a caller-selected, ancestor-closed family, not automatic discovery of every related record. Explicit merges are a structural convention, not a conflict-resolution inference or proof that sources are correct. No new rules are introduced for cross-domain time conversion, source-version lineage, economic observation identity, or application-level revision policy. Audience availability is still existential evidence for source versions as in the existing bounded profile. This increment does not infer a real-world economic change from a correction. SHACL structural coverage, full non-entailment acceptance, scope approval and full requirement certification remain pending. No release authorisation.
