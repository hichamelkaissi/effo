# Phase 7 — Guardian institutional reliance and observed consequences

**Status:** additive, opt-in, synthetic validation profile. **Not** canonical OWL, economic fact verification, a causal-inference algorithm, legal liability assessment or a certified release.

## Purpose

An institution may genuinely publish a favourable credit rating. Another institution may genuinely rely on it, increase a position and subsequently record a loss. These facts can coexist without making the rating correct, the lending policy prudent or the rating the *cause* of the recorded loss. Formal provenance, source authentication, competent review, an observed decision and a dated outcome are distinct records. EFFO must not promote one into another.

This phase joins the existing Guardian `e:GuardianRelianceRecord` to the shared core's `e:ObservedChoiceRecord`, `e:RealisedOutcomeRecord`, `e:AssociationMechanismRecord` and `e:CausalMechanismHypothesis`. It also links the Phase 6 `a:ReassessmentRecord` without redefining any canonical term or changing historical ontology imports.

## Files and dependencies

- Optional SHACL policy: `constraints/profiles/epistemology/guardian-decision-consequences-phase7.ttl`.
- Synthetic example: `tests/fixtures/epistemology/guardian_decision_consequences_phase7.ttl`.
- Executable tests: `tests/test_guardian_decision_consequences_phase7.py`.
- Policy contract: `registry/governance/guardian-decision-consequences-phase7.json`.
- Prerequisites: Phase 5 evidence-review and Phase 6 accountability fixtures; the Phase 6 files **must be installed first**.

The phase-local metadata namespace `urn:effo:guardian-consequences:phase7:` is deliberately separate from canonical `https://w3id.org/effo/`. The shapes apply **only** to explicitly typed `c:DecisionConsequenceReview` instances. They never create triples, assert `owl:sameAs`, alter existing OWL axioms, or enable unrestricted SHACL rules. A separately declared causal hypothesis remains a hypothesis.

## Three intentionally limited statuses

| Value | Meaning | What is **not** justified |
|---|---|---|
| `not-assessed` | Reliance, decision and outcome records are linked; no explanatory status has been established. | Neither association nor causation. |
| `reported-association` | A separately attributed association record identifies its claim and evidence. | Independent confirmation, causation or truth. |
| `causal-hypothesis-under-review` | A model-local, attributed hypothesis with evidence and a documented Phase 6 reassessment is on record. | A causal effect estimate, identified causal mechanism, proven liability or actual systemic impact. |

The status is descriptive metadata; no status expresses `true`, `verified-cause`, `causation-proven`, legal responsibility or a source's trustworthiness. A completed Phase 6 reassessment is a documentation prerequisite for a candidate causal hypothesis, not a certificate of causal identification.

## Eleven independent validation controls

1. The Guardian reliance record identifies an economic agent, a proposition and an attributed assertion, whose provenance identifies a typed source version; the assertion must concern the *same* proposition as the reliance.
2. The observed choice is tied to a decision situation belonging to the **same** agent, a selected alternative and its own source version.
3. The realised outcome record identifies its subject and an **independent, identifiable provenance record**. This means *separate recorded attribution*, not proof that the underlying evidence is statistically independent.
4. The dates reported for the decision, outcome and review follow decision ≤ outcome ≤ review.
5. The consequence review is not dated before the recorded Phase 6 reassessment.
6. If a revised Guardian disposition is present, its proposition matches the proposition under the consequence review. The initially relied-upon rating proposition can be different from the broader proposition about system resilience.
7. A reported association has its own typed association record, claim, source attribution and evidence item with an attributed source.
8. A proposed causal explanation has its own typed causal-hypothesis record, claim, source, evidence and a Phase 6 reassessment marked `documented-for-human-review`. Neither the evidence nor this workflow status certifies causal identification.
9. Any declared competing hypothesis is a **different** typed hypothesis, with separately named attribution and evidence. Its mere presence is not proof that the explanations are exhaustive.
10. A record labelled `not-assessed` cannot simultaneously carry an unreviewed association, causal hypothesis or competing causal model.
11. A record labelled `reported-association` cannot silently add causal or competing-hypothesis links; a separate causal-review record must declare them explicitly.

Additional structural SHACL properties require exactly one review source, method, each relevant date, status and explanation. Real pySHACL validates these and rejects malformed dates, literal placeholders, unknown statuses, duplicate statuses and missing mandatory links. The eleven actual embedded SPARQL controls are also executed directly using RDFLib with isolated adversarial mutations.

## Synthetic scenario

A hypothetical bank uses a published rating to select a loan investment. An independent report later records a portfolio outcome. Two explanations are proposed: a rating-dependent causal hypothesis, and a competing hypothesis tied to different evidence. A separate association-only case is allowed even where Phase 6 objections remain open. A third case records only the decision and the outcome, without an explanatory claim. The fixture does **not** name a real institution or assert that any particular historical rating was mistaken.

The example connects the *records* of reliance, decision and result. It does not add a causal edge to the world-level graph or automatically label the loan pool safe or unsafe. A temporal sequence is necessary for some causal narratives but does not establish causation. In particular, systemic correlation, risk transfer, selection effects, regulatory intervention, model misspecification and unobserved confounding are not resolved by these structural constraints.

## Verification and remaining work

This package is a bounded syntactic, provenance and workflow validation—not a causal or empirical study. Eleven SHACL-SPARQL controls and the adversarial fixture invariants can run locally using RDFLib. Actual pySHACL conformance tests are mandatory in GitHub Actions and are not skipped, mocked or replaced with test-result caching. Historical OWL/HermiT, strict pytest inventory and unified-evidence gates remain unchanged; no release approval is granted.

Before any claim about observed contagion or responsibility, additional independent evidence and an explicitly specified causal-identification design would be needed. Relevant future work includes counterfactuals, selection and confounding, independent loan-level evidence, sensitivity analysis, expert adjudication, and separating institutional responsibility from legal liability.
