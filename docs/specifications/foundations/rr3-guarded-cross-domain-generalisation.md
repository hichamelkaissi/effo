# RR3 -- Guarded cross-domain generalisation (alpha.1)

## 1. Decision and scope

RR3 addresses a precise gap between **identifying an analogy** and **being justified in relying on it**. It does not transform EFFO into a knowledge graph, train a rule learner, add a subject-specific taxonomy, or make model assumptions true. The ontology and the software are separate.

The existing EFFO distinctions are maintained:

1. **Referents** (`Entity`, `Occurrence`, `Process`, `RelationOccurrence`, `EconomicActivity`, etc.) may be identified independently of any description. An RDF type assertion is itself not external proof of occurrence.
2. **Representations** (`InformationContent`, RR1 aboutness/denotation, RR2 proposed scoped referent interpretations) express what is described or intended. A proposed RR2 referent is never automatically a denotation.
3. **Epistemic records** (`Proposition`, `GuardianInferenceWarrant`, evidence assessments and challenges) record source-specific claims and the conditions of proposed reasoning. The existence of a record is not evidence that it is right.
4. **Model-local inference software** (G3, G4, G5, G7, G9) acts upon application graphs. A rule's G5 structural match is not a universal causal law.

**Added:** one `ScopedGeneralisationAssessment` class, 13 optional object properties and one diagnostic-status datatype property. All 14 properties have labels and definitions. The class is `InformationContent` *because the assessment is content*, not because the underlying mechanisms are only descriptions. No existing TBox is edited.

The new module imports only RR2, and an optional integration profile imports the RR2 profile. The Guardian warrant link has a broad `InformationContent` range; a *runtime* audit requires a separately typed `GuardianInferenceWarrant`. This prevents the small optional module from forcing the entire specialised Guardian ontology closure into every use.

## 2. Exact inference boundary

The following can be soundly inferred from the RR3 TBox:

- `scopedGeneralisationAssessmentCandidateConclusion rdfs:subPropertyOf representationProposition` (a candidate proposition is referenced by this assessment; it is **not** asserted true).
- `scopedGeneralisationAssessmentProposedPremise rdfs:subPropertyOf representationProposition` (a premise is being considered).
- `scopedGeneralisationAssessmentReviewSource rdfs:subPropertyOf representationSource` (review attribution, not source authentication).
- Domain/range types for correctly used assessment records and referenced RR2 interpretations.

The following are **not** OWL consequences:

- A proposed interpretation implies `representationDenotes`.
- Two superficially similar predicate patterns mean the same thing or describe the same referent.
- Two-hop reachability proves causation, payment, loss or contagion.
- A source's assertion, a Guardian 'supported' status or a G5 match makes a proposition empirically true.
- A model-predicted intervention effect is an observed policy effect.
- A reviewed RR3 candidate automatically becomes a G4 adopted transfer bridge or G1 premise.

No `owl:sameAs`, `owl:equivalentClass`, `owl:equivalentProperty`, `owl:propertyChainAxiom`, existential restrictions, universal truth laws or automatic inference adoption are introduced.

## 3. Operational gates

The `scripts.rr3_guarded_generalisation` read-only diagnostic accepts RR2 *named-graph* TriG input and a **separate** Turtle review graph. The default cases use RR2's synthetic cross-domain descriptive-edge G5 preview, but `--pattern-input` accepts any independently authored finite G5 rule/application/fact graph (including wholly non-financial predicates). Source and target rule applications may be explicitly nominated using `scopedGeneralisationAssessmentSourceStructuralApplication` and `scopedGeneralisationAssessmentTargetStructuralApplication`.

**Structural gate (G5):** each RR2 interpretation must be unique across named graphs, have unambiguous required fields, and have a G5 structural candidate supported by application-local fact witnesses. No match may combine facts from different G5 model applications or different contexts. Ambiguous unselected matches are rejected.

**Epistemic gate (G3):** a guarded candidate additionally requires a unique, typed and explicitly supported Guardian warrant whose conclusion is *this* candidate, whose premises contain the source interpretation proposition plus declared transfer assumptions, whose evaluation context agrees, whose evidence identifiers are present, and which has no open recorded challenge. A cited evidence item has **not** been independently authenticated by this check. G3 also audits the overall recorded Guardian contract.

**G7:** explicitly reports gaps/hypotheses; never inserts missing facts or learns new rules. **G4:** RR3 never silently creates or adopts a contextual transfer bridge. A future G4 transfer must still meet G4's independently enforced source-derived consequence, target rule and independently reviewed warrant criteria. **G9:** optional `--with-g9` runs the existing qualified snapshot export over the G5 application preview when a complete EFFO checkout is available. The optional RR3 TriG export contains only reified *assessment records*, not the underlying source facts or inferred world triples.

Three diagnostic states are application workflow classifications, **not** global epistemic truth values:

| State | Meaning |
| --- | --- |
| `review_required` | Incomplete, ambiguous or context-incompatible source/target, or no scoped G5 evidence. |
| `structural_candidate` | Both structures matched, but no complete unchallenged and adequately documented warranted comparison; alternatives stay explicit. |
| `guarded_candidate` | A structurally supported analogy and an explicitly recorded compatible, unchallenged Guardian warrant. Still **not** scientific truth, causal identification or model-premise adoption. |

`--strict` means the diagnostic completed and its invariants hold; an authored intentionally blocked case is not a failed software run. Missing facts are unknown, not false. Re-running after source edits performs **snapshot recomputation**, not non-monotonic OWL truth revision.

## 4. Competency questions

1. Can a financially described relation be compared with a previously unseen biological interaction while retaining distinct source documents and contexts?
2. Does the same method work with *independent*, application-authored G5 patterns that do not use IEF5 classes or properties?
3. Are supported but challenged warrants blocked from the guarded-candidate state?
4. Are missing evidence, mismatched review contexts, unrecorded assumptions, multiple warrant links and missing G5 premises explicitly diagnosed?
5. Are two RR2 interpretations bearing the same IRI in different named graphs treated as ambiguous rather than arbitrarily selected?
6. Are source and target structural matches required to come from their respective G5 application contexts?
7. Can assessed candidates be exported to a qualified named graph without asserting payment, causal influence, actual activity or content truth?
8. Can a broader downstream application still use G4/G9 independently without any RR3 global semantic migration?

Tests `tests/test_rr3_guarded_generalisation.py` cover these with authored, synthetic examples and adversarial amendments; they are **not** blinded research benchmarks.

## 5. Academic grounding and generality

Jennifer Nagel, *Knowledge: A Very Short Introduction*, motivates distinguishing a recorded assertion, belief and testimony from warranted knowledge. Peter Godfrey-Smith, *Theory and Reality: An Introduction to the Philosophy of Science*, motivates model-relative inferential consequences, theory underdetermination, competing interpretations and scrutiny of observational evidence. These are **methodological anchors**, not a claim that the books endorse this particular OWL implementation.

This design does not impose a universal financial causal model, an industry vocabulary, closed-world completeness or rigid domain-specific constraints. The examples finance/healthcare/biology are simply probes of reusable semantics. Different domains can supply their own predicates, models and structural rule patterns. A novel analogy can be *considered* and *audited*, not assumed equivalent merely because it matches a graph shape.

## 6. Validation and honest limits

- 32 new RR3 local tests pass, in addition to 164 reconstructed local IEF1-IEF6 and RR1-RR2 tests (total 196 in this local stage).
- New Turtle and profile are syntactically checked with RDFLib; tests check conservative axioms and no application individuals in the ontology.
- Local testing uses `rdflib` and G3/G5/G7: **not** an independent HermiT full import-closure or pySHACL execution. CI includes a separate pySHACL step and optional G9 diagnostic; their outcomes must be observed on GitHub after upload.
- A green local test suite is not proof that the G3 warrant is credible, that G5 analogy is explanatory, or that EFFO generalises to independent unseen papers.
- Independent benchmark needs preregistered prompts, source papers withheld from rule authors, assessor disagreement, false-positive costs, counterexamples and frozen ontologies/rule versions. See `docs/specifications/evaluation/rr3-independent-unseen-protocol.md`. RR3 does not fabricate such evidence.

## 7. Files and commands

```bash
python -m pytest -q tests/test_rr3_guarded_generalisation.py
python -m scripts.rr3_guarded_generalisation --strict --output validation-results/rr3.json --kg-output validation-results/rr3-qualified.trig
python -m scripts.rr3_guarded_generalisation --strict --pattern-input tests/fixtures/representation-referent/rr3_general_pattern.ttl --reviews tests/fixtures/representation-referent/rr3_general_reviews.ttl
# Only in full EFFO checkout (G1/G4/G9 must be importable):
python -m scripts.rr3_guarded_generalisation --strict --with-g9
```

The RDF application fixtures and exported named graphs are **not** part of the ontology's TBox. No direct repository write is requested or performed by this overlay.
