# RR1 — EFFO representation–referent architectural repair

**Status:** revised pre-commit alpha.2, optional and additive; synthetic engineering tests passed locally. Full-repository independent OWL 2 DL consistency and real unseen-paper acceptance remain open.

**Motivation:** the 13 December 2026 external assessment of IEF1–IEF6 correctly distinguishes an ontology of actual economic phenomena from an ontology of attributed *accounts* of them. EFFO needs both, connected but not confused. The same distinction applies outside finance.

## 1. What is correct in the assessment — and what should not be changed

1. EFFO already has a reality-oriented foundation: `Entity`, `PersistentEntity`, `Occurrence`, `Event`, `Process`, `State`, `RelationOccurrence`, plus `EconomicAgent`, `EconomicResource`, `EconomicRight`, `EconomicObligation`, `EconomicActivity`, `ResourceTransfer`, `PaymentActivity`, `EconomicTransaction` and many others. These classes are **not** subclasses of `InformationContent`. We retain them.
2. IEF1–IEF6 deliberately names 48 classes as descriptions, assessments, snapshots, hypotheses or source-qualified records. In the authored IEF import-closure subset, all 48 descend from `InformationContent`. That is **appropriate for those 48**; it is not evidence that the entire ontology is only an information ontology.
3. Renaming every `...Description` class as an event, relation or transaction would be an ontological mistake. An unfamiliar research paper may posit a transfer that never took place. It must remain expressible without creating an observed event.
4. No additional mandatory levels, rigid taxonomies, global disjointness, assumed parity/trade laws or forced closed-world classifications are needed. Existing G1–G10 contextual reasoning and Guardian review should retain the power to propose, warrant, challenge and revise conclusions.
5. The genuinely generic IEF5/IEF6 network/adjustment structures are candidates for future consolidation into a shared foundation only after demonstrated reuse and explicit migration testing. Relocating classes now would introduce URI churn, imports and compatibility risk without adding reasoning power.

### Sampled wider-repository evidence

The audited GitHub core modules include actual phenomena: `activities.ttl` contains `EconomicActivity`, `PaymentActivity`, `ResourceTransfer`, and `EconomicTransaction`; `agents.ttl` contains actual agent classes; `resources.ttl` contains `ServiceProvision`, `EconomicResource` and `MaterialResource`; `rights-obligations.ttl` contains rights, obligations and agreements. In contrast, the IEF modules favour described economic phenomena and explicitly conditional mechanisms. These are complementary, not competing ontologies.

The included `scripts/ontological_strata_audit.py` performs a **full repository-wide subclass-ancestry census** on a complete checkout. This census is informative, not an attempt to legislate a preferred percentage of descriptive classes. Its results cannot establish ontology consistency or real-world truth.

## 2. Actual surgical changes

### A. Foundational interface — no new classes

`ontology/extensions/epistemology/representation-referent-bridges.ttl` adds seven reusable object properties:

| Property | Meaning | Direction | Entailment boundary |
| --- | --- | --- | --- |
| `representationAbout` | A representation is about an identified entity | `InformationContent → Entity` | Aboutness is not truth or occurrence |
| `representationDenotes` | Explicitly reviewed correspondence to one identified referent | subproperty of `representationAbout` | No `owl:sameAs`, identity or automatic factual grounding |
| `representationSource` | Source-version attribution | `InformationContent → SourceVersion` | Attribution is not verification |
| `representationProposition` | Propositional content referred to | `InformationContent → Proposition` | Not an asserted/adopted premise or result |
| `relationParticipantFrom` | Source end of a *separately identified relation* | intended `RelationOccurrence → Entity`; no OWL domain | Does not type descriptive links as relation occurrences |
| `relationParticipantTo` | Target end of identified relation | intended `RelationOccurrence → Entity`; no OWL domain | Neither automatic relation typing nor symmetry/transitivity |
| `relationScopeContext` | Context of separately identified relation | intended `RelationOccurrence → Context`; no OWL domain | No default classification or global applicability |

Existing EFFO classes and the actual semantics of `RelationOccurrence` are reused. There are **zero new OWL classes**. In particular, the ontology already has real-world referents; RR1 supplies a carefully bounded shared connection to them, without manufacturing them from documents.

A stated relation might be modelled, disputed or fictional in a research KG. The three generic relation properties intentionally omit `rdfs:domain`: OWL domains *infer* type, they do not validate property misuse. A user attaching `relationParticipantFrom` to a described IEF5 network link must not silently infer that the description is a `RelationOccurrence`. A separate, explicitly reviewed `RelationOccurrence` and application-side validation are needed before treating the relation itself as a referent.

The sole denotation alignment `representsActualAgent` is a **named association**, not identity or proof of an agent in the external world. We retain `representationDenotes rdfs:subPropertyOf representationAbout`, because EFFO defines denotation as an identified referent which is also a topic of the representation; if broader syntax-denotation use is introduced later, this contract must be reassessed. These properties have an explicit application-level contract: placement of an ABox statement in a *world/observations* graph must be justified independently. OWL statements by themselves do not verify external-world occurrence.

### B. Optional alignment profile

`ontology/profiles/effo-representation-referent-integration.ttl` imports the foundational bridge, existing measurement/value/agent semantics, and IEF1–IEF6. It uses **one-way `rdfs:subPropertyOf`** to connect existing properties:

- Subject/aboutness: `measurementSubject`, `valueSubject`, `externalRelationSubject`, `internationalExposureDescriptionBearer`, `disturbanceDescriptionSubject`, `adjustmentDescriptionSubject`, `policyInterventionDescriptionTarget`.
- Strictly explicit model-to-agent correspondence: `representsActualAgent` → `representationDenotes`.
- Source attribution: `externalRelationSource`, `scopedNetworkViewDescriptionSource`, `scopedNetworkLinkDescriptionSource`, `scopedMechanismHypothesisSource`, `interdisciplinaryScenarioDescriptionSource`.
- Referenced propositions: `externalRelationProposition`, `scopedMechanismHypothesisPremise`, `scopedMechanismHypothesisConclusion`.

These mappings permit *true OWL/RDFS entailments* about records, subject matter and provenance, not just test-side JSON joins. **Crucial non-mappings:** `scopedNetworkLinkDescriptionFrom`, `scopedNetworkLinkDescriptionTo`, IEF2 dependency endpoints, hypothetical origin/destination and risk mechanism endpoints are **not** subproperties of `relationParticipantFrom/To`. A source-described network edge must never silently become an asserted real-world relation.

The profile is **optional**: no existing ontology, class, property or root profile is overwritten. Its intended semantics can be adopted in EFFO's main integration profile after a complete offline reasoner pass.

## 3. Examples of legal and illegal consequences

### Example 1: A paper reports a cross-border payment

```turtle
ex:paymentClaim a e:InternationalFinancialFlowDescription ;
  e:externalRelationSubject ex:institutionA ;
  e:externalRelationSource ex:paperVersion1 .
```

With RR1 active, OWL/RDFS can entail `ex:paymentClaim e:representationAbout ex:institutionA` and `ex:paymentClaim e:representationSource ex:paperVersion1`. **It cannot entail** `ex:paymentClaim a e:PaymentActivity` or that an actual payment took place. `externalRelationSubject` is aboutness, not a referential link claiming the flow itself to be an actual event.

### Example 2: Independent, explicit instance information is added

```turtle
ex:payment1 a e:PaymentActivity ;
  e:paymentFrom ex:institutionA ;
  e:paymentTo ex:institutionB .
ex:paymentClaim e:representationDenotes ex:payment1 .
```

The assertions above belong in a separately scoped **application KG** with appropriate source attribution and evidence or an explicitly hypothetical graph. They are not assertions included in the ontology TBox. Crucially, the `PaymentActivity` class assertion is supplied independently in an example graph; it is not evidence of a real event. An application can type a hypothetical referent as `PaymentActivity` in a scenario graph while its observations graph remains empty. RR1 may now entail `representationAbout` between the description and the identified payment, but it does **not** infer the payment from the description. In applications, the separate ABox assertion itself must be justified and may be disputed or revised.

### Example 3: A healthcare delivery relationship

```turtle
ex:supplyRelation a e:RelationOccurrence ;
 e:relationParticipantFrom ex:clinic ;
 e:relationParticipantTo ex:distributor ;
 e:relationScopeContext ex:healthContext .
```

This is a generic directed relation without asserting a cross-border financial flow, an actual payment, a contagion event or causal transmission. A different domain can reuse the same interface without changing the TBox.

## 4. Comparable measurements: general review, not closed-world exclusion

The read-only `comparison_metadata_diagnostic` reuses `measurementBasis`, `measurementContext` and `measurementTime` and returns for each field: `same_identifier`, `different_identifiers_review_required` or `missing_or_ambiguous`. The caller can supply different fields. Different times are **not** automatically invalid: they can be essential to a longitudinal comparison. Equal identifiers do **not** prove identical statistics, valid arithmetic or causality. Detailed numerical comparability and measurement conversion remain the domain of qualified tools, not OWL's `sameAs`. The supplementary `comparison_evidence_assessment` has three **declared** results: `compatible`, `incompatible`, or `undetermined`. It does not decide compatibility from equal identifiers or reject comparisons merely because metadata differ. Every required comparison facet needs a caller-supplied decision and nonempty rationale; absent or ambiguous facets yield `undetermined`. The function records but does not independently authenticate the supplied rationale. `incompatible` is only relative to the supplied comparison contract, not an OWL inconsistency.

## 5. Epistemic limits and the uploaded philosophical references

- *Knowledge: A Very Short Introduction* (Nagel): testimony or authority does not remove the need to distinguish the proposition, its justification and knowledge. RR1 reuses `AssertionRecord`, `Proposition`, `EvidenceAssessment` and EFFO's Guardian framework; does not add a truth predicate.
- *Theory and Reality: An Introduction to the Philosophy of Science* (Godfrey-Smith): theoretical explanation, empirical support, induction and rival models must not be collapsed. Hypotheses remain hypotheses and model-relative results remain scoped.
- The user's IEF1–IEF6 review: accepted the recommendations on representation/referent separation, generic relational semantics and contextual comparability. Intentionally **not** adopted: indiscriminate reclassification, blanket core relocations or a separate real-world class for each description.

## 6. Validation plan and boundaries

```bash
python -m pytest -q tests/test_rr1_representation_referent.py tests/test_rr1_precommit_semantics.py
python -m scripts.rr1_referent_acceptance --strict
python -m scripts.ontological_strata_audit --output validation-results/rr1-class-census.json
python -m scripts.inspect_ontology_modules --repo . --select https://w3id.org/effo/ontology/profiles/effo-representation-referent-integration
```

The GitHub workflow also runs IEF1–IEF6 plus the prior IEF comprehensive tests. Local author-produced fixture checks and a fixed-point RDFS lower-bound are not independent proof of OWL 2 DL satisfiability, scientific causal identification or reasoning competence on previously unseen papers. HermiT import-closure checks, full repo CI and independent scientific assessments remain **not assessed** unless actually run and their evidence inspected.

### Acceptance before broader integration

1. Exact import-closure inventory on the live, complete checkout; then OWL 2 DL consistency/coherence and non-entailment checks with an independent reasoner.
2. Confirm no existing source-only graphs acquire economic event, causal, trade, legal obligation or payment facts from RR1.
3. Maintain separate provenance, hypothesis/model application, attested real-world ABox and conditional reasoning KG views.
4. Use independent unseen problems, including unfamiliar economic papers and non-financial causal mechanisms, with gold held out from the representer/engine. Failure, abstention and evidence challenges must be recorded.
5. Consider moving any genuinely general IEF vocabulary to a foundation **only** when at least two independent domains demonstrate stable equivalent semantics and compatibility testing justifies a deprecation/alignment plan. Do not create artificial hierarchies for their own sake.

**Release decision:** safe, strictly additive optional architecture *for engineering review*; not a certification of independently validated unseen-paper reasoning or the whole ontology's DL coherence.

**Terminological caveat:** EFFO also uses `RelationOccurrence` as the superclass of certain `...Record` classes. RR1 consequently does **not** equate `RelationOccurrence` with externally verified reality. It denotes a separately identified relational referent that a KG may explicitly assert within its own scope; evidence of any actual economic occurrence remains a separate epistemic question.

## RR1 pre-commit review (13 December 2026)

The external reviewer correctly requested direct inspection of the seven predicates and all one-way alignments. The revised pre-commit suite checks the **exact 16 alignments**, the implications of denotation and provenance, non-financial directed edges, and separate hypothetical named graphs. All economic classes and the original 16 alignment directions are retained.

The only TBox semantic change is that `relationParticipantFrom`, `relationParticipantTo`, and `relationScopeContext` no longer carry an `rdfs:domain` which could silently infer a described edge to be `RelationOccurrence`. Their ranges and documented intended usage remain intact. Three-valued comparability is procedural; no OWL equality, automatic truth or causal rule is introduced.

**Outstanding:** complete repository import-closure OWL 2 DL coherence by an independent reasoner, and independent scientific evaluation of previously unseen work. The authored test cases do not discharge those requirements. OWL remains monotonic: removing attribution from a source graph and recomputing a new closure does *not* prove a negative proposition in the world.

### Optional misuse warning

The new `constraints/foundations/representation-referent-review.ttl` supplies a
non-blocking SHACL warning when a `relationParticipant*` or `relationScopeContext`
field is used without an explicitly identified `RelationOccurrence`. SHACL is an
application data-quality review, **not** a global OWL restriction or proof of
reality. A fictional relation can be correctly classified within an explicitly
hypothetical graph. The CI workflow executes both valid and misuse cases.
