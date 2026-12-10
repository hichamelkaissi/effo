# Phase 6 — Epistemic Guardian reassessment and accountability

**Status:** Additive, opt-in operational SHACL policy. It records who reassessed a disputed claim, why an attributed belief was revised, which objections received a sourced response, and whether *declared* shared evidence was investigated. **It does not certify empirical accuracy, independence, creditworthiness, professional assurance, economic truth, regulatory compliance or release readiness.**

## Context and rationale

Phase 4 introduces adversarial examples of government, bank and rating-agency records that may all be authentic without establishing systemic resilience. Phase 5 provides a narrowly scoped `EvidenceReview` (`hold` or `ready-for-human-review`), relative to an explicit assessment date. Neither authentic provenance nor a passing Phase 5 review can establish that a claim is true. Phase 6 adds a separate, traceable **reassessment** record; it never converts a favourable rating into an actual solvency result.

A strong review must account for at least four *different* assertions: (1) the identity and reported mandate of the reviewer; (2) the scope and method of the reassessment; (3) the previous and revised *Guardian dispositions* about the same proposition and context; and (4) the treatment of objections and evidence dependence. The ontology can validate the declared structure and compatibility of these records; it cannot prove a reviewer has actually performed the work or that an institution's claim is substantively correct.

## Artefacts and isolation

- Policy SHACL: `constraints/profiles/epistemology/guardian-reassessment-accountability-phase6.ttl`.
- Additive synthetic records: `tests/fixtures/epistemology/guardian_reassessment_accountability_phase6.ttl`, loaded alongside `tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl`.
- Executable tests: `tests/test_guardian_reassessment_accountability_phase6.py`.
- Governance metadata: `registry/governance/guardian-reassessment-accountability-phase6.json` (checksums cover the exact new SHACL and fixture files).

The new metadata uses `urn:effo:guardian-accountability:phase6:`; it is **not** a new canonical EFFO ontology IRI. Only explicitly typed `a:ReassessmentRecord`, `a:ObjectionRecord` and `a:DependencyInvestigation` are targeted. Adding this file alone does not modify, import or enable anything in `ontology/`. No `sh:rule`, `sh:construct`, `owl:sameAs`, `owl:equivalentClass` or `owl:equivalentProperty` is introduced. The Phase 5 and historical Guardian source files and their version locks are untouched.

## Two bounded accountability statuses

| Status | Meaning | What it never means |
|---|---|---|
| `incomplete` | The review can record open objections, unresolved dependence and no new belief revision. It remains an auditable case. | Source failure, false economic proposition or a completed assessment. |
| `documented-for-human-review` | A distinct resulting Phase 5 review is ready for a *human* evaluator; specified provenance, revision, objections and declared dependence checks have been recorded. | An objectively true proposition, an independent audit, a verified bank or an automatic authorisation. |

The second status is different from Phase 5's `ready-for-human-review` and the Guardian's `supported/challenged/unresolved/withdrawn` dispositions. It does **not** set any of those other values automatically.

## Executable control boundaries

| Control | Constraint / necessary condition |
|---|---|
| A6-01 | A documented reassessment uses distinct prior and resulting review *records* instead of overwriting the former. |
| A6-02 | A resulting review date cannot precede the prior review's explicitly typed `asOf` date. No machine clock is used. |
| A6-03 | A documented case must refer to an explicit `GuardianBeliefRevision`, with matching earlier/later dispositions concerning the same proposition and context and a changed disposition status. |
| A6-04 | Earlier and resulting reviews must identify the same source-scoped inferential warrant. |
| A6-05 | A documented case's resulting Phase 5 review must explicitly say `ready-for-human-review`. |
| A6-06 | A recorded `open` objection blocks the `documented-for-human-review` accountability status. |
| A6-07 | Every linked objection in a documented case must concern the proposition being reassessed. |
| A6-08 | Each **declared** `EvidenceDependenceRecord` connecting two distinct pieces of evidence within either review requires a linked investigation marked `examined`, supported by an attributed, explicitly typed `EvidenceItem`. Merely linking a dependence record or saying it was examined is insufficient. |
| A6-09 | An objection labelled `addressed` must have a sourced response rationale and an attributable evidence item. An addressed objection can still be wrong or inadequately answered. |
| A6-10 | An investigation labelled `examined` requires a source-attributed evidence item. `examined` does **not** certify that the investigated sources are independent. |

Additional property constraints require exactly one reviewer, claimed appointment source, method, calendar date, review rationale and status per reassessment. Where provided, the Guardian revision and disposition links have a single value; objection and investigation statuses are from explicit enumerations. A literal evidence placeholder or incorrectly typed claimed source is not accepted in place of a graph node. All checks run within the submitted graph; no external user directory, licensing authority, regulatory register, or source document is silently consulted.

## Adversarial synthetic scenario

The Phase 5 fixture contains a bank disclosure and rating based on overlapping inputs, a held review containing the disputed inputs, and a second review containing two current separately sourced records. Phase 6 adds:

1. A reviewer identity, a source representing the *claimed* appointment, an assessment method and a dated reassessment rationale.
2. An earlier `supported` belief about the system's resilience and a later `unresolved` belief, tied by a `GuardianBeliefRevision` to **the same** proposition and context. The earlier belief is a historical disposition, **not** an EFFO assertion that system resilience was ever established.
3. A rating-source objection with a documented, sourced response. This records that the objection was *addressed*, not that the concern was disproved.
4. A record documenting the declared shared-input dependency, a cited investigation and an attributed evidence item. The result is `examined`, not `independent` or `valid`.
5. An intentionally `incomplete` reassessment preserving an open objection and an unresolved investigation, without inventing a belief revision.

Adversarial tests alter one component at a time: reviewer identity/appointment, method, chronology, revision links, inconsistent propositions, linked warrant, held result, open objection, omitted response, missing/uncited investigation, claimed `truth` status and improper literals. The tests execute all ten embedded SPARQL controls *as written* in RDFLib and require mandatory real pySHACL validation with both Phase 5 and Phase 6 shapes in GitHub CI. There is no `importorskip`, mocked validator, prior-result cache or downgrade of strict evidence checking.

## What remains unverified

- An undisclosed dependency cannot be inferred simply because two records mention similar underlying loans. An evidence dependency must be identified through external investigation and represented explicitly.
- A reviewer identity and appointment *record* do not establish actual competence, independence, good faith or professional accreditation.
- An `addressed` objection is a statement about a review action, not proof that the objection was resolved.
- Separate `SourceVersion` identifiers are not proof of evidential independence. A shared model can contaminate apparently separate reports.
- SHACL conformance is neither a statistical validation nor a truth predicate; OWL remains open-world.
- This policy does not operate on arbitrary real bank data without a verified ingestion and attribution process; all examples are synthetic.

Full GitHub Actions Python/SHACL, OWL/HermiT and unified-evidence execution is required before calling the patch CI-accepted. Existing releases and historical profile locks must remain unchanged.

## Next possible work

An optional Phase 7 may model the provenance and lifecycle of objection-handling actions in greater detail, but it must be evidence-led rather than adding automatic trust scores or an unsupported rule that authorises one institution to decide economic truth.
