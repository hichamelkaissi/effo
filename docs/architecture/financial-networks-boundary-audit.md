# EFFO Financial Networks: ontology granularity and theoretical neutrality audit

**Audit scope:** repository HEAD `94ec129cd0bb637173441155a0a0ffa50cca7d29` (Phase 5), using the four existing Financial Networks OWL modules, the five associated SHACL profiles, current domain specifications, and selected reusable EFFO core vocabulary. The metrics table is a reproducible static inventory; it is not a whole-repository OWL reasoning result or a claim of release readiness.

**Primary question:** Does the ontology remain a *theory-neutral foundational ontology* while hosting precise financial theories as voluntary, validated extensions? **Finding: partially, with material risks.** There is not evidence that the whole of EFFO is over-engineered. The recently added Financial Networks extensions contain avoidable modelling and governance coupling.

## Evidence and measurements

| Layer | Classes | Object properties | Datatype properties | SHACL shapes | SHACL SPARQL controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Financial-network foundations (Phase 2) | 6 | 24 | 17 | 6 | 16 |
| Topology + settlement vocabulary (Phase 3) | 11 | 35 | 38 | 4 (topology) + 7 (settlement) | 6 + 14 |
| Mechanical EN clearing (Phase 4) | 6 | 16 | 15 | 6 | 12 |
| Strategic repayment (Phase 5) | 7 | 21 | 32 | 7 | 27 |
| **Total** | **30** | **96** | **102** | **24** | **59** |

The SHACL statistics come from five profiles (the Phase 3 settlement constraints are separate from the topology constraints). Across these profiles there are **154 property-shape links**, **149 minCount declarations** and **148 maxCount declarations**. These are evidence of detailed *profile design*, not a proof of excessive granularity by themselves. Additional named classes may be justified by independent inferential semantics.

### A1 — Critical: theory dependency in the wrong direction

File: `ontology/domains/financial-networks/financial-network-strategic-repayment.ttl`.

The strategic repayment ontology has `owl:imports` pointing directly at the Eisenberg–Noe clearing ontology. Yet the two theories have different behavioural assumptions, and the strategic paper explicitly compares mechanical feasibility to strategic choice. This import makes classical mechanical clearing a mandatory ontological dependency for strategic repayment. The `FinancialNetworkStrategicCandidate owl:disjointWith FinancialNetworkENCandidate` axiom also hard-wires an optional comparison into the specialised theory.

**Decision:** in a separately versioned semantic refactor, change strategic repayment's import to the common financial-network topology/foundations layer. Put comparisons/disjointness with EN terms into an optional *cross-theory alignment module*. Keep comparison calculations in tests without making them ontology-level prerequisites. Preserve earlier version IRIs and SHAs; do not silently rewrite historical source artifacts.

### A2 — High: specialised classes partially duplicate existing reusable concepts

For example:

- `FinancialNetworkStrategicRepaymentModel` is already a `ModelSpecification`, but it could also align to existing `GeneralisedNashGame` / `GameSpecification` via optional game-theory mappings.
- `FinancialNetworkStrategicCandidate` overlaps conceptually with `GameStrategyProfile` and `GameEquilibriumCandidate` (not logically identical: a feasible candidate may not be an equilibrium).
- `FinancialNetworkStrategicNodeDecision` overlaps `DecisionSituation`, `DecisionAlternative` and `ObservedChoiceRecord` only partially; distinguish an option/strategy from an observed act.
- `FinancialNetworkStrategicComputationReview` overlaps generic `EvidenceAssessment`, `GameEquilibriumAssessment` and `ModelEquilibriumSolution` roles.
- `FinancialNetworkLatentFragilityAssessment` is a genuinely theory-specific assessment; do not collapse it into an actual loss event or generic risk score.

**Decision:** audit intent and competence of each term; *reuse or map* existing concepts where safe, but do not collapse distinctions merely to reduce term counts. External specialist theory imports should be optional. Attach explicit scope and non-entailment competency tests to any mapping.

### A3 — High: a closed numerical competency is being treated like an ontology requirement

File: `scripts/check_financial_network_strategic_phase5.py`: `read_model` requires exactly the named seven assumption kinds and recognises only the synthetic `lomax-shape3-scale2` shock law. That is defensible for one **fully specified demonstration**, not as a general-purpose validator of other strategic repayment theories. This logic is code and should not define EFFO's universal meaning of repayment strategy.

**Decision:** label it an *example-specific conformance profile* and leave it opt-in. Provide a separate, permissive structural profile for alternative shock laws and partial model declarations. Reject a test claiming mathematical confirmation when its algorithm does not support a law, but do not reject the ontology's ability to *represent* that law. Treat validation as `not assessed / unsupported checker`, not `economically false`.

### A4 — High: the closure policy conflates scope with numbers

File: `tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java`: hard-coded `documents.size() == 61`, `heads.size() == 5`, `historicClosure.size() == 55` plus source checks in Python and JSON locks. After adding the Phase 5 ontology, the actual number of independent *heads* is four: historical specialised root, accounting root, independent financial-network consumer and strategic root. Clearing is still importable but has become an intermediate node. This is why the new S0 check failed.

**Decision:** keep the *historical 55-document exact lock*. Replace future domain-module head counts with a reviewed, explicit import graph / import-root manifest: validate that each required root resolves with no unexpected imported modules, changes or cycles. Do not infer root count from the number of phase-labelled ontology files.

### A5 — Medium: multiple layers of reported/modelled/actual information are necessary, but their containers should be minimal

Keep `PaymentActivity` separate from payment instruction, a modelled payment vector and a source-reported settlement. Keep `FinancialNetworkLiabilityEntry` distinct from `FinancialDebtObligation` and actual exposure. However, do not mint a separate class for every numeric intermediate if a general `ModelParameterAssignment` or `ModelResult` can express it without losing inferential safeguards. Existing classes may serve as mappings rather than mandatory parents.

### A6 — Medium: quantitative SHACL constraints should be *scoped*, not global

Phase 5 has 7 shapes, 27 SPARQL constraints and 52 property-shape links. Requirements such as exact parameter coverage, seven named assumption categories, a specific unit, and all balances/derived quantities are appropriate for the *complete, model-specific evaluation profile*. They must not be automatically enforced against incomplete, disputed, reconstructed, mixed-currency or alternative-theory source information. OWL's open-world semantics and SHACL's closed-world checks answer different questions; do not confuse missing with false.

**Decision:** separate (i) a light structural/typing profile, (ii) a theory-complete computational profile and (iii) an explicitly named example/benchmark profile. No one implies economic authenticity or general equilibrium proof.

### A7 — Medium: redundant governance copies are causing preventable CI failures

Phase 5 archived Phase 4 `test_*.py` files under `docs/validation/archive`. Those files are preserved as documentation but Pytest automatically collects them as executable tests, producing `import file mismatch` errors for both live and archived modules. Retain source snapshots with their SHA-256 checks, but prevent their test collection (this patch uses a local archival `conftest.py`, not a global skip). In future archive Python as `.py.txt` or immutable binary artefacts with manifest records and explicitly exclude them from test discovery.

## Recommended ontology layering

1. **Shared foundational vocabulary**: economic agents, obligations, flows, payment occurrences, information/sources, network nodes/links, model specification. No preferred clearing formula.
2. **Interoperable domain vocabulary**: network snapshots, directed exposures, settlement instructions, time and units, hypothetical candidate vs executed event.
3. **Optional theory modules**: EN clearing, strategic repayment, contingent liquidity facilities, other strategic games, graphons. Theory modules import common network foundations, not necessarily each other.
4. **Optional comparative alignments**: cross-theory mapping, model comparisons, disjointness between specifically competing representational artefacts if justified.
5. **Scoped competency profiles**: core structural, theory-conditional, and example-specific numerical validation. Synthetic fixtures stay outside the ontology TBox.

This is an **ontology**, not an empirical knowledge graph. Synthetic ABoxes appear only as non-production validation materials.

## Acceptance criteria for the semantic refactor (not implemented by this corrective ZIP)

- Historical specialised closure and accounting/financial-network consumer closures remain unchanged and still pass HermiT and OWL 2 DL.
- Strategic module can be imported without EN axioms; any optional comparison module can import both.
- The ontology can express non-Lomax shock laws as model specifications without asserting they have been numerically validated.
- Incomplete and disputed information is representable without forcing model-complete SHACL conformance.
- A candidate is never inferred to be a payment or to be a proven equilibrium; no source authenticity promotes truth.
- All existing historical regression tests execute; no archival source is collected as a live test.

## Review gate

This document proposes **future semantic refactoring**. The accompanying patch fixes only the mechanical CI integration defects. Do not apply the recommended import change before a separately versioned module and corresponding formal tests have been prepared and validated.
