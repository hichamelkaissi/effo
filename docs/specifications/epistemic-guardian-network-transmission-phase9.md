# EFFO Phase 9 — Network transmission and institutional interdependence

**Status:** additive, optional, synthetic governance and SHACL validation profile.
**No release approval, verified causal impact, observed default cascade or economic truth is established.**

## Purpose

A government policy announcement may be genuine, a bank may accurately record an investment made in reliance on a rating, and an exposure disclosure may be faithfully attributed. These propositions do not establish the soundness of the investment, the existence of every asserted contractual liability, or the ability of a loss to spread through counterparties. Phase 9 separates three increasingly demanding *records of review*, not three levels of discovered economic truth:

1. `network-description-only`: a set of reported, disputed or model-assumed edges is recorded, without asserting a transmission mechanism;
2. `hypothesised-path-under-review`: a bounded directed path is coupled to a distinctly attributed causal-mechanism *hypothesis* and review provenance;
3. `simulation-conditional`: the same review also identifies a separately described model-local shock scenario, explicit assumptions, its sources, supporting evidence and the treatment of disputed links.

An exposure link's direction means the **modelled direction of potential shock transmission**, not necessarily the direction of a payment, legal obligation, asset ownership or recognised credit risk. A path connecting institutions is a necessary condition for *this bounded recorded mechanism*, not a sufficient condition for actual contagion. The network may have unreported links and missing nodes; no global completeness is inferred.

## Scope and continuity

The Phase 9 `urn:effo:guardian-transmission:phase9:` vocabulary is an operational review namespace. It intentionally does not extend canonical `https://w3id.org/effo/` with new OWL classes. Shapes activate only for explicit `t:NetworkTransmissionReview`, `t:NetworkExposureLink`, and `t:NetworkShockScenario` records and do not contain SHACL rules, CONSTRUCT queries, OWL identity axioms, property chains or global causal classifications.

The Phase 9 fixtures are parsed with the predecessor Phase 5-8 synthetic fixtures; they reuse `e:EconomicAgent`, `e:FinancialExposureRecord`, `e:EvidenceItem`, `e:SourceVersion`, `e:CausalMechanismHypothesis`, `e:ModelSpecification`, `i:CausalIdentificationReview`, and `c:DecisionConsequenceReview`. The Phase 8 input and predecessor checks remain separate gates. This package adds no historical OWL, SHACL, import profile or lock edits.

## Policy controls

The root review has eleven SHACL-SPARQL checks:

| ID | Review integrity requirement | Boundary |
|---|---|---|
| N9-01 | Causal-identification review and consequence review identify the same predecessor | A shared link does not validate its claims |
| N9-02 | Transmission review date is not earlier than the identification review | Chronology does not establish causation |
| N9-03 | Seed and target are distinct institutions | A self-exposure is not a cross-institution path |
| N9-04 | Every included link has a distinct typed pair of endpoints, a typed exposure and evidence attributed to its recorded source version | Provenance does not prove amounts or obligations |
| N9-05 | A proposed pathway uses one or two explicitly included, directed links joining the seed to the target | Not an unrestricted path-finding or contagion algorithm |
| N9-06 | A description-only case contains no hidden mechanism or simulation | A network inventory remains descriptive |
| N9-07 | Path and simulation reviews have an attributed causal-mechanism hypothesis with sourced evidence | An evidenced hypothesis is not an established mechanism |
| N9-08 | Scenarios appear only with `simulation-conditional` status, which requires a scenario | Simulation is optional |
| N9-09 | Scenario's seed and target match the review; model, assumptions, evidence and sources are explicit; status is `model-only` | No observed outcome or statistical validation |
| N9-10 | When a simulated pathway includes a disputed edge, its treatment must be explained | An explanation does not resolve the dispute |
| N9-11 | A scenario cannot be equated with an observed outcome or loss, or assert a `causes` relation | Model outputs are not world-level facts |

Property constraints independently enforce required fields, cardinalities, datatypes, non-literal link nodes, typed source references, valid link channel and bounded status vocabularies. The `reported`, `disputed`, and `model-assumed` link statuses are **source/review categories**, not verified financial exposure classifications. A `reported` status does not mean verified, and a `disputed` status does not establish that the reported exposure is false.

The two-link maximum is deliberately local and explicit: it is a *bounded competency test* connecting Phase 8 causal reasoning to future financial-network architecture. It is not an assertion that real systemic risk follows at most two links. The full network ontology, multi-hop reachability, cross-holding semantics, clearing, liquidity propagation, bilateral exposure directions, shock calibration and numerical contagion remain for the next major EFFO workstream.

## Synthetic cases and executable checks

The fixture uses fictional institutions with a first reported credit exposure and a second disputed funding link. Three review cases share a two-link potential channel. One is description-only, one posits a mechanism, and the third includes an explicitly conditional shock scenario with a written treatment of the disputed edge. Source versions and evidence items are explicit; no institution is a real bank and no default or loss is asserted.

Tests run the real embedded SPARQL SELECT text with RDFLib and specifically mutate each safeguard to prove it rejects the intended error. The real pySHACL engine must separately validate the full positive fixture and reject every malformed or unsafe variant in GitHub CI. It is never skipped, mocked or substituted. Strict collection/JUnit, OWL/HermiT and unified-evidence contracts remain unchanged.

## What a passing result **does not** establish

It does not establish regulatory approval, accuracy of reported positions, independence of rating or bank sources, valid legal direction of an obligation, completeness of the counterparty network, funding fragility, a counterparty default, loss-given-default, realised transmission, probability of a cascade, verified causal identification, or a counterfactual outcome. SHACL validates the **form and explicit local consistency of a documented assessment**. Decision makers must still examine the underlying financial evidence and model assumptions.

**Phase 10:** consolidate Guardian policy interoperability, adversarial acceptance, independence of profiles and non-endorsement controls. The new Financial Networks and Systemic Risk workstream should then own full exposure, liability and liquidity contagion semantics.
