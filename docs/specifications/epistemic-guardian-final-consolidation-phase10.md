# EFFO Phase 10 — final Epistemic Guardian integration and hand-off

**Status:** additive, opt-in, synthetic cross-profile acceptance review. This is a *documentation and structural validation milestone*, **not** a release authorisation, source-truth endorsement, financial audit, causal-identification certification, historical reconfirmation of every economic fact, or systemic-contagion finding.

## Purpose and established separation

The Epistemic Guardian is primarily designed for cases in which every institutional record can be authentic while the economic inference remains unreliable. In the synthetic credit case, a government introduces a policy, a bank records lending decisions, a rating agency publishes favourable evaluations, and counterparties describe exposures. EFFO may record that all of these acts occurred as reported without concluding that the loans were sound, that the bank was resilient, or that subsequent losses resulted from the earlier rating.

The existing Guardian OWL ontology and historical source-specific tests continue to own their vocabulary and historical bytes. Phases 5–9 introduced *opt-in*, operational RDF/SHACL profiles under `urn:effo:guardian-...` for evidence-use review, accountability, consequences, causal-identification review and modelled network transmission. Phase 10 adds a local, **non-generative integration policy**, so that records across those five stages cannot be inadvertently assembled into a misleadingly coherent dossier by mixing unrelated cases.

## Six-stage lineage

The Phase 10 `z:GuardianIntegrationReview` object links exactly one record at each earlier stage, together with an accountable reviewer, assessment method, source, fixed `xsd:date`, and limitations:

1. `p:EvidenceReview` (Phase 5) — current, disputed, withdrawn and potentially correlated evidence is recorded in a dated review; even `ready-for-human-review` is not endorsement.
2. `a:ReassessmentRecord` (Phase 6) — the reviewer, reasons, responses and source dependencies are attributed; the resulting review must be the exact Phase 5 object named in the dossier.
3. `c:DecisionConsequenceReview` (Phase 7) — observed bank choice, subsequent observed outcome, and the proposed inference are kept separate; it must reference the same Phase 6 reassessment.
4. `i:CausalIdentificationReview` (Phase 8) — graph, assumptions, method, confounding and hypothetical counterfactuals are documented; it must reference the same Phase 7 consequence.
5. `t:NetworkTransmissionReview` (Phase 9) — a bounded possible interbank transmission path is documented; both its Phase 8 identification review and Phase 7 consequence must match the dossier.
6. `z:GuardianIntegrationReview` (Phase 10) — validates the specific links, proposition, reviewer, date and documentary status against the other five stages.

All six profiles remain independently opt-in. **No new canonical `https://w3id.org/effo/` OWL class, global SHACL target, forward-chaining rule or default automatic trust operator is added.** Existing historical profiles, import closures, locks and CI evidence files are not rewritten.

## Phase 10 documentary statuses

- `incomplete`: the review can retain an open objection, unresolved confounding, a disputed exposure or an unidentified causal effect without fabricating an adequate explanation.
- `documented-for-human-review`: the linked Phase 5–9 records have their corresponding documentary completion statuses and form a consistent recorded chain. This status **does not** certify whether any human reviewed the actual source documents adequately, whether assumptions hold, whether a backdoor criterion is mathematically satisfied, whether an exposure exists as a legally enforceable obligation, or whether contagion occurred.

The stronger status requires the Phase 5 `ready-for-human-review`, Phase 6 `documented-for-human-review`, Phase 7 `causal-hypothesis-under-review`, Phase 8 `conditionally-identified`, and Phase 9 `simulation-conditional` *labels*. These are restricted workflow and conditional-model labels, not objective truth values. An incomplete review is never automatically upgraded by the validator.

## Nine cross-phase SHACL-SPARQL controls

| ID | Structural/epistemic integrity requirement | Non-endorsement boundary |
|---|---|---|
| G10-01 | Phase 5 review is the declared result of the linked Phase 6 reassessment | Resulting workflow record is not a correct factual assessment |
| G10-02 | Phase 7 consequence references that exact Phase 6 reassessment | Chronological consequence is not causal proof |
| G10-03 | Phase 8 identification references that exact Phase 7 consequence | Methodological claim is not verified identifiability |
| G10-04 | Phase 9 network review identifies the exact Phase 8 and Phase 7 records | A path is not a contagion mechanism demonstrated in reality |
| G10-05 | Phase 10 reviewer and method match the Phase 6 record, and its source matches Phase 8 | Attribution does not establish reviewer competence |
| G10-06 | Phase 5 warrant's proposition equals the Phase 7 reviewed proposition | Matching claims do not establish their truth |
| G10-07 | Phase 10 review date is no earlier than each predecessor review date | Chronology does not establish correct reasoning |
| G10-08 | `documented-for-human-review` requires the matching five-stage documentary status chain | No source authority or numerical result is certified |
| G10-09 | Phase 10 record cannot assert `e:causes`, `owl:sameAs` to an observed outcome, or be typed as actual loss/outcome | No model-to-world identity or causation promotion |

Additional SHACL property constraints require exactly one linked record at each stage and reject missing reviewer or source, literal placeholders, unsupported statuses, duplicated statuses, malformed dates and blank limitations.

## Byte-pinned governance and audit

`registry/governance/guardian-final-integration-phase10.json` locks the **12 Phase 5–10 SHACL shape and synthetic fixture files** by SHA-256, lists the nine Phase 10 controls, and pins an aggregate of **59 SELECT-based review constraints** (Phase 5: 7, Phase 6: 10, Phases 7–9: 11 each, Phase 10: 9). It cross-checks each preceding phase's own registry and forbids contradictory fingerprints or changed non-endorsement flags. `scripts/check_guardian_integration_phase10.py` also verifies that the canonical Guardian source still matches its older independent SHA-256 lock and imports the same historical specialist profile. The script fails closed when sources are changed, a local dependency is missing, a SHACL rule is added, or the expected controls disappear.

Run from the repository root:

```bash
python -m scripts.check_guardian_integration_phase10
python -m pytest -q tests/test_guardian_final_integration_phase10.py
```

Python tests execute the **actual** nine SPARQL queries using RDFLib against two mutually consistent, fixed-date, wholly synthetic records: a complete documentary chain and an incomplete chain. Deliberate mutations attempt to mix mismatched institutions and review stages, change the proposition, predate source reviews, hide uncertainty, claim objective causation, and label a simulated event as realised. Real pySHACL must validate the combined **six-profile shape graph** and reject all malformed or promoted scenarios. `pyshacl` is a mandatory test import in CI; there is no skip or substitute for missing dependencies.

**Acceptance gate:** only a green repository-wide Python/SHACL, OWL/HermiT and unified-evidence workflow establishes that the Phase 10 package is compatible with the repository's strict validation contract. Local RDFLib tests and SHA-256 verification are preliminary. Even a fully green run does not certify an ontology release or an empirical economic claim.

## Architectural hand-off: financial networks and systemic risk

The Epistemic Guardian workstream closes at Phase 10 **as a scope boundary, conditional on CI**, not because every domain-level financial modelling problem is solved. The next workstream must define, in a separate domain layer, legally oriented obligations versus modelled transmission edges, creditor/debtor directions, collateral and netting, liquidity buffers, withdrawals, settlement timing, balance-sheet constraints, default events, clearing algorithms, multi-hop contagion, systemic spillovers, parameter uncertainty and empirical/synthetic validation.

Future domain models may import or reference the Guardian's attributed evidence, versioned sources and review outcomes. They **must not** treat a `reported` exposure as a verified legal claim, a `conditionally-identified` strategy as a proven causal effect, an `examined` dependency as established independence, or a `simulation-conditional` scenario as an observed default cascade. Findings from numerical models remain context- and assumption-indexed until independently checked. This separation is central to EFFO's purpose.
