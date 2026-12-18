# RR2 — Scoped referent interpretations and reviewable cross-domain reasoning

**Maturity:** development-stage engineering proposal; independent OWL 2 DL/HermiT and external scientific evaluation outstanding.

## Why RR2 follows RR1

RR1 established generic `representationAbout`, `representationDenotes`, source and proposition references. It also separated identified relations from attributed network-link descriptions. RR1's *binary* `representationDenotes` is useful where an actual interpretation has already been justified, but the assertion cannot itself retain all of a paper-specific interpretive context, alternative referents, source editions, modelling assumptions and evidential questions. The ontology must not silently make a context-bound interpretation a universal world fact.

RR2 introduces **one** new class, `ScopedReferentInterpretationRecord`, an `InformationContent` record *of an interpretation*. Its candidate referent may be any `Entity` including an `Occurrence`, `Process`, `RelationOccurrence`, `State`, an economic agent or an abstract model entity. The referent is not made `InformationContent` by the record. Conversely, the record itself is not a payment or a biological process. This is a justified use of `InformationContent`, not another real-world taxonomy.

The eight RR2 object properties are: `scopedReferentInterpretationRecordRepresentation`, `scopedReferentInterpretationRecordCandidateReferent`, `scopedReferentInterpretationRecordContext`, `scopedReferentInterpretationRecordModel`, `scopedReferentInterpretationRecordSource`, `scopedReferentInterpretationRecordProposition`, `scopedReferentInterpretationRecordAssessment`, and `scopedReferentInterpretationRecordCompetingInterpretation`. The new module is optional and imports RR1; the optional RR2 profile imports RR1's existing cross-domain integration profile. No existing ontology file is overwritten.

## Formal commitments and deliberate non-commitments

The record itself is **about** the considered information and its candidate referent. Its source is attributed; its proposition is referenced. The related four subproperty axioms are deliberately one-way:

- `scopedReferentInterpretationRecordRepresentation ⊑ representationAbout`
- `scopedReferentInterpretationRecordCandidateReferent ⊑ representationAbout`
- `scopedReferentInterpretationRecordSource ⊑ representationSource`
- `scopedReferentInterpretationRecordProposition ⊑ representationProposition`

These entailments concern the **interpretation record** as subject. They DO NOT entail:

- `description representationDenotes referent` or `description representationAbout referent`;
- `record representationDenotes referent`;
- `referent rdf:type PaymentActivity`, `EconomicTransaction`, or `RelationOccurrence`;
- `owl:sameAs`, inverse, transitivity, causal dependence, contagion, factual occurrence or verified source status;
- evidence assessment acceptance, scientific truth, model fit or epistemic justification.

OWL domains/ranges are **entailment axioms**, not data-validation constraints. RR2's optional SHACL warnings support incomplete incoming research without declaring it logically inconsistent. Different IRIs are **not** automatically unequal, so the read-only tool calls apparent context disagreement `review_required`, not a contradiction. Multiple competing records are allowed. No closed-world uniqueness or cardinality requirements appear in OWL.

## How the diagnostic works

`python -m scripts.rr2_scoped_referents --strict` processes only explicitly reified interpretations from named application graphs (TriG). It emits deterministic JSON rows classified as:

- `candidate`: all five basic identifiers present and no explicitly recorded review conflict; **NOT approved or independently evidenced**;
- `review_required`: recorded contextual metadata require review, not proof of incompatibility;
- `incomplete`: missing or ambiguous required fields or a malformed described-direction pattern; this is **unknown** and does not assert the opposite.

`--strict` checks ontology engineering and non-mutation; it does **not** turn candidate rows into adopted world statements. Neither a graph label such as `observations` nor an explicit RDF type constitutes independent proof of external occurrence. A changed input graph must be **re-evaluated**. OWL remains monotonic; a missing rederived candidate is not a logical negation or a source-revision proof.

The diagnostic optionally prepares an *in-memory* G5 preview of reified `ApplicationFact` premises **about descriptive edges**, for example `(description, scopedNetworkLinkDescriptionFrom, A)` and `(description, scopedNetworkLinkDescriptionTo, B)`. The same generic rule is proposed under distinct explicit G5 `ModelApplication` contexts for finance, healthcare, biology and contested interpretations. It yields only `candidate_conclusions` with predicate `urn:effo:rr2:g5:describedDirectionCandidate`. The preview facts retain explicit `interpretationRecord`, `sourceVersion`, and `applicationGraph` witness annotations, including multiple competing interpretations for one descriptive edge. The synthetic G5 model identifier is a preview implementation context, not an independently reviewed model. It does not assert the derived triples, construct actual `RelationOccurrence` instances, or modify original TriG graphs. All rule applications are `proposed`, never `adopted`, and no Guardian warrants are fabricated. Future scientific adoption, if warranted, must use EFFO's existing G3/G4/G5/G9 epistemic and conditional reasoning gates.

## Competency questions and adversarial cases

1. Can a source-qualified, time- or model-context-specific interpretation connect one description to a *candidate* referent without a global denotation triple?
2. Do the four safe superclass relations yield attributable informational conclusions without producing real-world event or relation types?
3. Can two papers or models propose different referents for the same description without `sameAs`, contradiction or automatic collapse?
4. Does an incomplete source result in `incomplete`, rather than an invented proof or falsehood?
5. Does a source description assigned to a different context trigger review without pretending distinct IRIs are logically incompatible?
6. Does the same formal pattern work for unfamiliar biology and another novel research domain, without new domain ontology classes?
7. Does withholding one required premise block only its scoped G5 candidate, preserving other contexts and the original input?
8. Can application-specific KGs retain original sources and candidate mappings, rather than populating world facts from testimony?
9. Are hypothetical RDF instances and observation graph names explicitly distinguished from independent evidential validation?
10. Are real OWL consistency and unseen-paper abilities explicitly outside the authored fixture test results?

## Ontology versus downstream KG

The RR2 ontology contains no populated research entities. Its TriG fixture is **synthetic application test data only**. A downstream knowledge graph can add record individuals with `rr2Interpretation...` properties, associate multiple source versions, review competing interpretations, and separately assert referents under its own scientific or institutional warrant. Downstream applications should retain separate named graphs for attributed claims, model assumptions, independently sourced observations and qualified interpretations. RDF graph placement is an implementation convention, not a universal truth modality.

## Why no automatic causal inference

An arrow can mean a cash-flow direction, an information dependency, a biological interaction or an ordering within a model. Structural coincidence alone cannot warrant transposition of the economic meaning. The G5 preview exposes a syntactic structural possibility. It must not treat a two-link graph pattern as disease transmission, market contagion, payment discharge or scientific discovery.

## Epistemological basis

- Jennifer Nagel, *Knowledge: A Very Short Introduction*: statements, testimony, knowledge and warranted belief are not interchangeable; evidence can be challenged and revised.
- Peter Godfrey-Smith, *Theory and Reality*: theoretical models are conditional conceptual tools, not unqualified empirical facts; model assumptions, explanatory roles and evidential scrutiny remain distinct.
- The uploaded economics and international-finance sources motivate currencies, funding links and production networks, but the structural interface is intentionally not limited to them.

## Reproducibility and acceptance boundary

Run `python -m pytest -q tests/test_rr2_scoped_referents.py` and `python -m scripts.rr2_scoped_referents --strict --output validation-results/rr2-evidence.json`. The workflow checks the full RR1/IEF integration regression, G5, optional SHACL warnings and offline ontology import resolution. Full independent HermiT OWL 2 DL profile/coherence and scientific generalisation on previously unseen peer-reviewed papers remain distinct acceptance gates; successful pytest/RDFS/G5 authored cases cannot certify them. No ontology benchmark must be silently rebaselined in the course of this addition.
