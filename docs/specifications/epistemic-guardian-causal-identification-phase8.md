# Phase 8 — Causal identification and counterfactual non-promotion

**Status:** opt-in synthetic validation of *records of reasoning*, not a causal-inference engine, an identified estimand, a statistical estimator, a verdict on financial truth or a release authorisation. This phase adds no canonical OWL axioms or historical lock changes.

## Why it exists

A bank can rely on a genuinely published credit rating, make a genuine investment decision, and subsequently suffer a documented loss. These are **three different kinds of records**. A further statement that the rating *caused* the loss is an attributable causal hypothesis, not a consequence of the chronological record. Selection into lending, shared models, macroeconomic shocks, correlated funding, or other omitted causes could explain some or all of the observation. EFFO must not promote source authentication, time order, association or model syntax to causal truth.

Phase 7 already records an observed choice, a realised outcome record, and competing model-local causal hypotheses. Phase 8 adds bounded governance of a *claimed* identification strategy and optional counterfactual scenarios. The terms below are operational metadata under `urn:effo:guardian-identification:phase8:`; they are not new canonical `https://w3id.org/effo/` ontology terms.

## Scope and dependencies

- Shapes: `constraints/profiles/epistemology/guardian-causal-identification-phase8.ttl`.
- Synthetic cases: `tests/fixtures/epistemology/guardian_causal_identification_phase8.ttl`.
- Contract: `registry/governance/guardian-causal-identification-phase8.json`.
- Regression suite: `tests/test_guardian_causal_identification_phase8.py`.

Consumers must opt in by loading the Phase 8 shapes and supplying `i:CausalIdentificationReview` records. Tests combine the already existing Phase 5 evidence fixture, Phase 6 reassessment fixture, and Phase 7 decision/consequences fixture with the new Phase 8 fixture. The contract pins the precise bytes of all six previous input files and the two new Phase 8 files. No previous OWL, SHACL, registry or validation file is overwritten.

## Two identification statuses

**`not-identified`:** the documentation does not support even a conditional identification claim. A strategy value and a scenario marked `model-estimate-under-review` are not permitted in such a record. An explicitly hypothetical, unestimated counterfactual may be retained as a question, with its model assumptions and provenance.

**`conditionally-identified`:** a human or institution has *recorded* an identification strategy (`backdoor`, `frontdoor`, `instrumental-variable` or `randomised-design`), at least one explicit assumption, a sourced evidence item, and a previously reviewed causal hypothesis. Every declared competing hypothesis from that predecessor requires a sourced `examined` review, and a declared unresolved confounder blocks the status. These are **necessary documentation conditions**, not a sufficient mathematical proof that the assumed graph identifies the causal estimand. SHACL does not compute backdoor paths, inspect instrument exclusion or independence, demonstrate random assignment, or verify every confounder has been measured.

`i:ConfounderReview` records are separate from world-level confounder assertions. The status `addressed` means a reviewer has entered sourced support for how the problem was handled; it does **not** mean no confounding remains. Likewise `i:AlternativeMechanismReview` with `examined` is documentation of a review, not rejection of a competing mechanism.

## Counterfactuals are not observations

A counterfactual scenario has an explicit `e:CausalQuery` marked `e:CounterfactualQuery`, the same local graph as the identification record, an explicit observed assignment and distinct proposed intervention, a recorded assumption and a source version. Its allowed statuses are:

- `hypothetical-not-estimated` — a question/specification with no estimated causal effect;
- `model-estimate-under-review` — a claim that an estimate exists under model assumptions, with separately attributable estimation evidence. The shape does not calculate or verify an estimate.

The shapes reject direct `owl:sameAs` identification of a counterfactual scenario with an observed entity (in either direction) and a counterfactual node asserted as `e:RealisedOutcomeRecord` or `e:FinancialLossEvent`. This is an intentionally limited guard: a false or misleading causal claim could still be represented as an attributed proposition, and the substantive validity of a model cannot be guaranteed by SHACL.

## Eleven SHACL-SPARQL controls

| Control | Checked documentation boundary |
|---|---|
| I8-01 | Query, graph, outcome and treatment symbols agree and treatment differs from outcome |
| I8-02 | Review does not predate the Phase 7 record it reviews |
| I8-03 | Conditional identification requires a Phase 7 hypothesis, strategy, assumption and sourced evidence |
| I8-04 | An unidentified review cannot contain an identification strategy or model-estimated scenario |
| I8-05 | An unresolved declared confounder blocks conditional identification |
| I8-06 | Addressed confounders need attributable evidence |
| I8-07 | Every declared predecessor competing hypothesis receives a sourced examined review |
| I8-08 | A conditional review cannot retain an explicitly unresolved alternative |
| I8-09 | Counterfactual scenario requires a correctly scoped query, observation and intervention |
| I8-10 | Model-estimated scenario needs separately sourced evidence |
| I8-11 | Counterfactual scenario cannot be equated with an actual observed economic outcome |

Additional SHACL property constraints reject malformed dates, missing links, literal placeholders where RDF objects are required, inconsistent or unrecognised statuses, and duplicate single-valued properties. The shapes contain no `sh:rule`, `sh:construct` or semantic equivalence axioms. The policy does not use a machine clock.

## Adversarial scenarios and acceptance

The fictional bank, portfolio, loan-selection variable, favourable rating and outcome are synthetic. A positive example contains a declared backdoor strategy and a documented approach to an explicitly identified selection-bias risk, *without asserting that all confounding is absent*. An unidentifiable example retains an unresolved confounder and an unestimated hypothetical scenario. The predecessor's credit-rating evidence is not asserted to be true, and the hypothetical no-reliance scenario never becomes the actually realised portfolio outcome.

Local tests parse the exact Phase 8 SHACL queries with RDFLib, execute all eleven rules, and isolate 29 adversarial SPARQL cases. Other malformed RDF cases and a positive graph require **real pySHACL** in GitHub CI; missing pySHACL is a failure, never an explicit skip. The full repository validation remains mandatory, including OWL/HermiT and same-run unified evidence.

## Subsequent work

Phase 9 should model *reported financial-network dependence and hypothesised transmission routes* with distinct provenance for legal obligations, observed payments, estimated liquidity shortages and projected contagion. Reusing Phase 8's distinction between modelling assumptions and causal identification is critical: the existence of an edge, a risk model or a correlated event does not certify contagion. Phase 10 should consolidate the Guardian architecture and acceptance evidence before transitioning to the Financial Networks and Systemic Risk workstream.
