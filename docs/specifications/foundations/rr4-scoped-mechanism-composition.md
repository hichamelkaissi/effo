# EFFO RR4 — Scoped conditional mechanism composition

Status: **alpha / optional / repository-relative overlay**, 14 December 2026.

## Decision

RR4 is an ontology **and** a distinct, bounded reasoning procedure. The OWL module is a TBox describing *records of proposed reasoning*, not populated economic reality. The diagnostic reads application graphs and emits qualified candidate records. RR4 never copies an RR3 or G5 candidate into an OWL world graph or into `applicationPremise`.

The motivating problem is general: a new paper or hypothesis might combine an exchange-rate mechanism, a supply-chain dependency, a balance-sheet mechanism and a behavioural assumption. A similar composition can involve medicine, infrastructure, ecology or mathematics. Reuse requires explicit *semantic* premises and a compatible review context, not a list of domain-specific causal templates.

Epistemological posture (Nagel, *Knowledge: A Very Short Introduction*; Godfrey-Smith, *Theory and Reality*): separately identify a proposition, a model, a recorded warrant, the evidence and its interpretation, and the world. A recorded `"supported"` warrant is an **attributed review disposition**, not independently established truth, causal identification or empirical corroboration. Comparing the pattern of two descriptions is not enough to transport conclusions between contexts.

## OWL semantics and scope

Module IRI: `https://w3id.org/effo/ontology/extensions/epistemology/scoped-mechanism-composition`. Version: `0.1.0-alpha.1`.

One direct import: `.../guarded-cross-domain-generalisation` (RR3). Optional aggregate import profile: `ontology/profiles/effo-scoped-mechanism-composition-integration.ttl`, combining RR4 and the existing RR1–RR3 import profile.

Only **two** new classes are introduced:

- `ScopedMechanismComposition`: information describing a proposed compositional argument.
- `ConditionalCompositionStep`: information describing one explicitly scoped conditional inferential step.

Their status as `InformationContent` is intentional; they are *reasoning records*. Their referents can be agents, activities, relations, events, models or anything else independently represented by EFFO's existing foundational classes. No new classes for real-world counterparts are needed.

Sixteen property declarations (15 object properties and one datatype property) identify a composition's steps, scope, source, optional model, goal, optional hypothetical seeds and competing explanations; and a step's RR3 assessment **or** direct Guardian warrant, context, source, optional model, premises, proposed conclusion and explicit dependencies. Proposed conclusions and premises are `rdfs:subPropertyOf representationProposition`: this is a safe, informational entailment. Sources use `rdfs:subPropertyOf representationSource`. There is no global `owl:sameAs`, `owl:equivalentProperty`, `owl:propertyChainAxiom`, denotation, causal claim, transitivity, functional property or unique-name assumption.

### Two equally valid inference routes

1. **RR3-backed:** an explicitly named RR3 `ScopedGeneralisationAssessment` must have a `guarded_candidate` evaluation with two G5 structural witnesses and its own supported, unchallenged Guardian warrant. RR4 step context, source, conclusion and complete premise set must match that RR3 review. RR3 does not become an adopted G5 rule.
2. **Direct:** a step not involving an RR3 analogy may instead nominate exactly one `GuardianInferenceWarrant` with a recorded supported disposition, unique matching review context and conclusion, an explicit set of premises **exactly matching the step's stated antecedents**, evidence identifiers and no recorded challenge. G3 audits the record. This is still *conditional*, not proof that the warrant is scientifically sound.

An RR4 step may not use both routes simultaneously; it may use either. This prevents the framework from demanding a cross-domain analogy for every ordinary mechanism.

## Bounded algorithm

`python -m scripts.rr4_mechanism_composition --strict` implements a finite, **read-only** conjunction/proof-dependency procedure. Within each individually identified composition:

1. Obtain fresh RR2–RR3 assessments (and G3/G5 diagnostics) from the actual application data and RR3 review graph. For the direct route, audit the direct Guardian warrants as well.
2. Validate one explicit composition question, source version and review context. Both RR3-backed and directly warranted steps must share this *evaluation context*; the RR3 source/target **domain contexts** may of course differ. Cross-context transport beyond an RR3-reviewed analogy requires a separate, explicit G4-style bridge and is not silently activated here.
3. For each step, validate its unique review route, exact proposition identifiers, source attribution, context and complete stated antecedent set. Reject ambiguous data rather than choosing an arbitrary assertion.
4. Each input must be supplied by a **named** antecedent-producing step or by an explicitly stated *hypothetical* seed premise. Every named parent must produce a nominated input. A seed is not a verified observation.
5. Resolve the finite dependency DAG using an explicit bound. A converging AND-join requires **all** parents; one missing, challenged, inconsistent, cyclic or out-of-context contributor prevents the requested composed candidate.
6. Emit a reified, deterministic, source-qualified result containing every step's RR3 review or direct warrant, source, model (when stated), context, premises, evidence identifiers, structural witnesses (when available), and dependencies. Never assert world facts or amend source graphs.

### Outcomes and precise meaning

- `guarded_composition_candidate`: all nominated steps meet the *recorded* warrant and dependency contracts; the goal can be **conditionally proposed** under the explicitly declared context, seeds and assumptions. This is **not** scientific truth or causal confirmation.
- `structural_composition_candidate`: the conditional chain can be assembled, but explicit competing explanations remain under consideration.
- `review_required`: information is missing, ambiguous, mismatched, challenged, cyclic, sourced inconsistently or does not compose to the requested conclusion. **Unknown is not false.**
- Top-level `status: passed`: the engineering diagnostic ran correctly, inputs were preserved, G3 was internally well formed and ontology contracts held. This does **not** mean every example was a guarded candidate; review-required cases are legitimate data outcomes. Malformed Guardian records cause a top-level gate failure.

The algorithm uses named proposition identity, **not** lexical analogy or `owl:sameAs` between different scientific concepts. When a justified transformation is required (units, periods, currencies or contexts), that conversion or bridging premise must be represented and reviewed separately. Hard-coded finance-only inference predicates are forbidden.

## Competency questions

1. Can a previously formulated conditional conclusion be explicitly nominated as one of several premises of a new mechanism, with no automatic truth assertion?
2. Is an AND-join unavailable if *either* producer, warrant, source or context is invalid?
3. Can a circular proposed chain be detected without relying on negation-as-failure?
4. Can models involving finance, healthcare and biology be assembled under one shared review question, without implying that the resulting relationship occurs in any real-world system?
5. Can the same code run independently authored generic G5 rules (`precedes` and `follows`) instead of relying on IEF5 network predicates?
6. Can a direct scientific conditional be composed without falsely forcing it through an RR3 *analogy*?
7. Do competing explanations, defeaters, withdrawn evidence and changed source versions affect the result and its reproducible fingerprint?
8. Can a downstream KG record the structure of an evaluation without making `representationDenotes`, `PaymentActivity`, `ScientificResult`, `RelationOccurrence` or other empirical world assertions?

## Test cases

The test fixtures are entirely synthetic and must **not** be imported as the ontology's ABox:

- `rr4_guarded_mechanisms.ttl` + `rr4_composition_cases.ttl`: two parallel, independently warranted conditional mechanisms, an AND-join, and a downstream final candidate. Propositions are invented. The labels *finance*, *healthcare*, *biology* demonstrate vocabulary-neutral modelling, not real interdisciplinary causation.
- `rr4_generic_reviews.ttl` + `rr4_generic_compositions.ttl`: same composition logic on independently authored RR3/G5 generic predicates (`precedes`, `follows`) and ordinary named propositions.
- `rr4_direct_warrants.ttl`: hybrid RR3/direct and fully direct conditional mechanisms, explicitly seeded as hypothetical where required.

Adversarial tests mutate graphs to introduce omitted antecedents, an unlinked parent, context differences, source mismatches, duplicate or missing review identifiers, non-IRI inputs, unsupported and challenged warrants, missing evidence, cycles, unreconciled alternatives and deceptive claims of analogous meaning.

The qualified KG output is a **separate named-graph application view** of assessment records, warrant dispositions and identified evidence references. It is not the EFFO TBox, does not treat the evidence identifiers as verified, and does not claim that the real-world relationship exists.

## Run

```
python -m pytest -q tests/test_rr4_mechanism_composition.py
python -m scripts.rr4_mechanism_composition --strict \
  --output validation-results/rr4-acceptance.json \
  --kg-output validation-results/rr4-qualified.trig
python -m scripts.rr4_mechanism_composition --strict \
  --pattern-input tests/fixtures/representation-referent/rr3_general_pattern.ttl \
  --reviews tests/fixtures/representation-referent/rr4_generic_reviews.ttl \
  --compositions tests/fixtures/representation-referent/rr4_generic_compositions.ttl
python -m scripts.rr4_mechanism_composition --strict \
  --compositions tests/fixtures/representation-referent/rr4_direct_warrants.ttl
```

CI runs the IEF1–IEF6/RR1–RR4 regression suite, generic-pattern and direct-route acceptance checks, and optional pySHACL soft review. This module is not claimed to have passed independent HermiT OWL 2 DL or complete-repository consistency checks merely because RDFLib and pytest pass.

## Independent scientific evaluation (not yet achieved)

A genuinely unseen-paper benchmark requires a **frozen** ontology, frozen procedural implementation and pre-registered competencies before selecting papers. Independent reviewers should adjudicate permissible premise mappings, qualitative comparison, warranted deduction, causal overreach and provenance independently of the model developers. Report both false positives (especially world-fact promotion or invalid cross-context transfer) and false negatives, and use ablation to identify which available warrants or premises are actually decisive. The synthetic examples here **cannot** demonstrate that ability.

### Next stage

RR5 should examine how qualified conditional results and contested, revised descriptions are represented in downstream KGs with full epistemic integrity, including source/version identity, reproducibility, named-graph separation and change tracking. RR4 establishes a minimal *application interface* but does not itself construct a scientific knowledge graph from a new paper.
