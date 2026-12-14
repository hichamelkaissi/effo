# EFFO RR5 — Ontology-to-KG readiness and epistemic interoperability

**Status:** optional alpha engineering overlay, 14 December 2026. **EFFO remains an ontology, not a populated knowledge graph.**

## Decision and underlying scientific problem

RR1 distinguished representations from their separately represented referents. RR2 made the interpretive correspondence source-, model- and context-qualified. RR3 reviewed proposed transfers to unfamiliar structural contexts. RR4 combined independently warranted conditional mechanisms without adopting their conclusions as world facts. RR5 asks a different question: **can an application use these semantics and construct its own knowledge graph without silently erasing provenance, disagreement, modelling context, hypothesis status or the difference between quoted and asserted triples?**

The answer is a *compatibility and acceptance profile*, **not a new ontology of knowledge graphs and not an operational KG-building pipeline**. Most capabilities already exist in EFFO (entity and occurrence classes, RR1–RR4, G3/G9). RR5 consequently introduces **zero new OWL classes, object properties or datatype properties**. It provides an optional import-only profile, advisory SHACL checks, a bounded read-only named-graph audit, RR4/G9 qualification adapters, reproducible synthetic fixtures and adversarial tests.

The design follows the epistemic commitments in Nagel, *Knowledge: A Very Short Introduction*, and Godfrey-Smith, *Theory and Reality*: an authentic source is not automatically true, a description is not its referent, a model is not its application, a hypothesis is not an observation, and a mechanism pattern is not an established causal explanation.

## Ontology module

`ontology/profiles/effo-ontology-kg-readiness.ttl` is **an `owl:Ontology` containing only metadata and imports**, not new scientific concepts. It imports:

- `.../ontology/profiles/effo-scoped-mechanism-composition-integration` (the RR1–RR4 chain), and
- `.../ontology/core/economic-financial-core` (real-world economic agents, rights, obligations, activities, payments, resources and measurements).

Other domain modules (international economics, healthcare applications, biology, climate research, engineering) can be imported separately. The profile neither requires international finance nor globally enforces an application data-graph policy. In particular, it does not claim that RDF named-graph membership is expressible by ordinary OWL class axioms.

The concrete domains remain grounded in `Entity`, `Occurrence`, `Process`, `RelationOccurrence`, `EconomicActivity`, `PaymentActivity`, `EconomicAgent`, `EconomicObligation` etc. Epistemic records remain `InformationContent` when they are genuinely information. A future application may assert or model individual referents in its own data graph; the ontology itself does **not** contain those instances.

## External application contract (not OWL semantics)

A downstream **RDF Dataset** can contain separate named graphs. In RR5's *test-only* contract, four explicit graph roles are declared in JSON:

| Role | Data represented | Does not establish |
|---|---|---|
| `attributions` | Assertion records, propositions, provenance records, source versions | The reported claim is true. |
| `interpretations` | RR2 candidate-referent mappings, contexts and alternatives | The candidate referent exists or the mapping is certified. |
| `reviews` | Guardian recorded dispositions, including conflicting or revised statuses | That a `supported` label is scientific knowledge. |
| `conditionals` | RR4 composition and step assessments, premises, model and source | The hypothetical premise was adopted or the conclusion is observed. |

A manifest maps each named-graph IRI to its role. The manifest is an **application-local protocol**; it does not become part of EFFO's universal OWL TBox. An undeclared or unqualified graph is blocked by **this strict validator** because its epistemic role is unknown. That is not a claim that OWL logically forbids other RDF datasets. Applications can legitimately maintain an independently curated real-world graph, but RR5 does **not** certify such a graph as true: a separate provenance, authentication and adjudication protocol is necessary. If used on external real datasets, this general-purpose diagnostic deliberately reports `review_required` rather than pretending their truth has been verified.

### Classification of diagnostic outcomes

- `passed`: the authored, scoped *structural representation contract* is satisfied; no scientific truth is certified.
- `review_required`: an expected attribution, source version, context, interpretation, route or explicit mapping is missing, ambiguous or needs a reviewed bridge. Unknown does not become false.
- `blocked`: an undeclared graph, unsupported graph role, unqualified default graph, accidental TBox intrusion or incompatible contract version breaches this *chosen application interface*.

No assertion to `representationDenotes`, `applicationPremise`, `owl:sameAs`, `PaymentActivity`, `RelationOccurrence`, a causal edge or a world-graph triple is made by the audit.

## Reasoning and provenance contracts

1. **Safe entailments:** Existing RR1/RR2 `rdfs:subPropertyOf` entailments provide information-level aboutness; RR4 step statements become proposition references. None automatically promotes a description to `PaymentActivity` or to a verified causal relation.
2. **No graph-boundary collapse:** Attributed claims, candidate referents, recorded scientific reviews and conditional results are separated by the application's explicit named-graph roles; the diagnostic preserves the inputs and does not flatten everything into asserted world facts.
3. **Source versions:** An assertion links to a provenance record and one or more explicit `SourceVersion` identifiers. Multiple sources are valid; their independence and trustworthiness remain independently assessable.
4. **Competing explanations:** Distinct RR2 interpretations and opposing Guardian dispositions are retained, not merged or voted into truth.
5. **Qualified downstream views:** RR4 and G9 have existing export interfaces. RR5 checks their stated metadata, partition boundaries, declared review dispositions and (for G9) RDF statement reification. It neither copies into a world graph nor introduces a second KG exporter.
6. **Reproducible revisions:** The diagnostic fingerprints each named-graph snapshot with blank-node-isomorphic RDF hashing. Comparing two snapshots identifies changed partitions; it does not implement non-monotonic negation or claim that a no-longer-derivable proposition is false.
7. **Unseen domains:** The audit is defined in terms of generic EFFO record types and RDF graph structure. Synthetic tests include international finance, biology and a novel glaciology scenario with previously unused predicates. Structural compatibility does not transfer domain-specific mechanism meaning without independent warrants.

## Example conceptual query patterns (applications, NOT the EFFO TBox)

**Which reported claims about an object have attributions?** Follow `AssertionRecord -> assertsContent -> Proposition` and `AssertionRecord -> hasProvenance -> ProvenanceRecord -> sourceVersion -> SourceVersion`. `representationAbout` / RR2 may connect the topic to an explicitly identified candidate; do not silently promote the source proposition.

**Which conditional results are still contested?** Query review-context and proposition identities across the `reviews` and `conditionals` partitions. Competing `GuardianEpistemicDisposition` records with different statuses remain separate; a content-match alone is not acceptance or falsification.

**Can an unrelated field reuse the interface?** A biomedical model can represent a putative molecular interaction through the same `ScopedReferentInterpretationRecord` properties, and use separate conditional-composition steps, without introducing biology-specific classes into the EFFO foundational ontology.

## Verification

In a full repository checkout:

```bash
python -m pytest -q tests/test_rr5_kg_readiness.py
python -m scripts.rr5_kg_readiness --strict --check-rr4 \
  --output validation-results/rr5-readiness.json
```

The dedicated workflow additionally runs IEF1–IEF6, RR1–RR4, a live G9 qualified-view smoke test on an existing authored fixture, and **warning-only** pySHACL. SHACL warnings are not OWL inconsistencies. Synthetic fixtures live only in `tests/fixtures` and must never be imported into the ontology profile or a production data graph by default.

### Limits of acceptance

Local pytest and RDFLib/RDFS checks do **not** prove full OWL 2 DL satisfiability, independence of evidence sources, correct causal identification, factual accuracy or generalisation to unfamiliar publications. Independent HermiT checks, ontology-wide coherence and evaluator-selected held-out-paper tests remain pending. Even when a G9/RR4 adapter passes, its review and proof data have not been independently scientific-validated. See `docs/specifications/evaluation/rr5-independent-interoperability-protocol.md` for preregistered RR6 recommendations.

## RR6 entry criteria

Freeze TBox and reasoning code with immutable commit hashes, select new research questions independently, specify ground-truth adjudication, test cross-domain inferential adequacy and explicit counterexamples, and report false positives/false negatives as well as symbolic KG-readiness failures. No new class should be introduced solely to fit an evaluation paper.
