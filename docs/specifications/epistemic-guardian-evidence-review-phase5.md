# Phase 5 — optional Epistemic Guardian evidence-use review

**Status:** opt-in, synthetic, bounded operational validation policy. **Not** canonical OWL, a statistical judgement, a truth-establishing algorithm, a professional assurance opinion or a release authorisation.

## Decision boundary

An authentic regulatory announcement, bank filing or rating publication establishes at most that the identified source made the recorded statement. A properly attributed statement may nevertheless be economically false, inadequate, stale or dependent on a shared model. An institution can rationally or mistakenly rely on it. EFFO must not collapse attribution, reliance, inferential warrant and economic truth.

The policy makes an **explicit, review-date-relative workflow decision** for a `p:EvidenceReview` object. It distinguishes:

- `"hold"` — the review has not passed these limited evidence-use checks; its sources and inferred propositions remain records for investigation;
- `"ready-for-human-review"` — no *declared* blocking condition is present in these seven checks. This is a request for an evaluator, **not** a supported warrant, regulatory compliance decision, verified financial position or acceptance of the proposition as true.

Neither status is the Guardian's `guardianWarrantDisposition` or `guardianDispositionStatus`. The shapes contain no `sh:rule`, `sh:construct`, inferred truth property, identity axiom, trust score or source-authority shortcut.

## Scope and source data

Shapes: `constraints/profiles/epistemology/guardian-evidence-review-phase5.ttl`.
Synthetic fixture: `tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl`.
Machine-readable policy boundary: `registry/governance/guardian-evidence-review-policy-phase5.json`.

The review namespace `urn:effo:guardian-review-policy:phase5:` is a **local operational metadata namespace**, deliberately distinct from canonical `https://w3id.org/effo/`. Importing the canonical Guardian alone never activates this profile. SHACL consumers must opt in by supplying the Phase 5 shapes and typed `p:EvidenceReview` records. No historical ontology or release-lock bytes are modified.

The policy requires a particular `p:asOf` calendar date (`xsd:date`). It never uses the server or CI runner clock. An evidence item's `p:validUntil` is considered valid *through that day*; its `p:withdrawnAt` takes effect *on that day*. Missing validity information blocks readiness, but not the archival recording of a held case. All provided evidence dates must have an explicit `xsd:date` type; malformed and multiply asserted validity dates are rejected structurally.

## Seven operational controls

| ID | Condition that prevents `ready-for-human-review` | What the control does **not** establish |
|---|---|---|
| E5-01 | Evidence item lacks a typed `p:validUntil` date | Validity dates do not prove accuracy |
| E5-02 | Evidence validity ends before the review date | Outdated does not mean false |
| E5-03 | Evidence withdrawal has occurred by the review date | Withdrawal does not prove the opposite proposition |
| E5-04 | Two included evidence items have an explicit `p:conflictsWith` relation | No automatic extraction of contradictions from prose |
| E5-05 | Two included items are linked by a declared EFFO `EvidenceDependenceRecord` | Undeclared dependence may still exist |
| E5-06 | An item lacks attribution to a typed `e:SourceVersion` | Correct attribution is not reliability |
| E5-07 | The linked inferential warrant is marked `withdrawn` | Non-withdrawn does not mean proved |

An unrecognised status, missing warrant, literal placeholder instead of an evidence node, extra status, malformed date or other structurally invalid review is rejected by additional SHACL property constraints. A `hold` record may retain missing dates or absent sources as part of its unresolved evidential state, but wrongly typed *present* values are never silently accepted.

## Adversarial test construction

The synthetic case contains bank-disclosed loan data, a favourable rating, two separately sourced measurements and a proposition about system resilience. An older bank record is expired and withdrawn. That record conflicts with the rating evidence, and both are marked as sharing underlying inputs. The review containing those two records must remain `hold`. Another review with two current, typed and separately sourced inputs may be marked `ready-for-human-review`; its Guardian warrant still remains explicitly `unresolved`.

Tests execute all seven embedded SPARQL rules directly using RDFLib; intentional one-variable mutations isolate each rule and prove that each actually rejects its own unsafe readiness claim. Further malformed RDF fixtures must fail through **real pySHACL** during the full EFFO CI run. pySHACL is mandatory, never skipped or replaced with a mock; its absence is a test failure. The existing strict collection/JUnit/OWL/unified-evidence requirements remain in force.

## Boundaries and future work

These checks do **not** establish that the review was conducted by a suitably qualified person, that independent-looking evidence is truly independent, that a quoted credit rating was well founded, or that the underlying exposure is resilient. `p:conflictsWith` and `e:EvidenceDependenceRecord` must be asserted from independently inspected data; the ontology does not guess them from natural-language labels. Neither `hold` nor `ready-for-human-review` is an automatic revocation, an automatic acceptance, or a ground-truth verdict.

The next architectural step should be a richer, versioned **reassessment lifecycle** (who evaluated which evidence under what methodological conditions, with reviewable objections and independent-source disclosure), followed by adversarial OWL/HermiT and real-data evaluation **without** weakening EFFO's non-endorsement principles.
