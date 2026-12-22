# EFFO — Economic & Financial Foundational Ontology

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml/badge.svg" alt="Foundation validation" /></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml/badge.svg" alt="OWL profile validation" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-0B315C.svg" alt="MIT licence" /></a>
  <img src="https://img.shields.io/badge/Status-Alpha-247F83.svg" alt="Alpha development" />
</p>

**EFFO** is a modular **OWL 2 DL ontology for economics and finance**. Use it to build context-aware knowledge graphs and apply symbolic reasoning to established theories, new research and competing explanations.

- **Model economic and financial systems.** Reuse shared concepts for agents, institutions, transactions, rights, value and measurements across specialist domains.
- **Keep claims traceable.** Record who claimed what, which versioned source it came from, and the evidence, assumptions, models and objections that bear on it.
- **Reason across contexts.** Make the conditions for transferring a result explicit. Represent conditional inferences, alternative explanations and unknowns under open-world semantics.
- **Publish and query qualified assertions.** Preserve attribution and scope in knowledge-graph exports. Use shared predicates to query across domains.

```mermaid
flowchart TB
    F["Foundations"] --> C["Economic and financial core"]
    F --> E["Epistemic semantics"]
    C --> D["Specialist domains"]
    S["Papers, disclosures and observations"] --> A["Attributed claims"]
    A --> G["Context-aware knowledge graph"]
    D --> G
    E --> G
    G --> Q["OWL reasoning, SHACL and queries"]
```

## Active authoring ontology

The [consolidated EFFO entry point](ontology/effo-general-consolidation.ttl) loads **528 named classes, 246 object properties and 251 datatype properties**. The preceding authoring release exposed 1,907, 493 and 251 respectively. The [generalisation registry](registry/authoring-generalisation/) lists the exact retirement and migration of each term. The [predicate workbook release](registry/general-consolidation/release.json) records the earlier consolidation from 5,787 properties.

Use a shared type for what the evidence describes. A political-economy transfer assessment and a spatial-economics transfer assessment both use `ContextTransferAssessment`. An inquiry spanning both fields can carry two classifications. A classification can identify an open subject, its scope and its function. The topic and scope on the **same classification node** belong together. The source settings, target settings, propositions and evidence of an actual assessment remain separate assertions.

The five named model families have reusable identifiers. This example describes a particular Ramsey Euler condition and leaves its satisfaction open. Other papers and calibrations can use their own condition nodes.

```turtle
@prefix e: <https://w3id.org/effo/> .

<urn:paper:condition-3> a e:ModelOptimalityCondition ;
    e:hasClassification [
        e:classificationScope <https://w3id.org/effo/vocabulary/family/ramsey-cass-koopmans> ;
        e:classificationTopic <https://w3id.org/effo/vocabulary/topic/euler-condition> ;
        e:classificationForm <https://w3id.org/effo/vocabulary/form/ModelOptimalityCondition>
    ] .
```

Use `indexesSourceVersion` for a version retrieved through an indexed statement, and `hasDocumentarySource` for a record’s own source. Use `statesPremise` for a referenced premise. When its precise role matters, a `QualifiedRelationRecord` binds the subject, object and relation designator together. A designator can identify a shared role such as `vocabulary/role/required-premise` or `vocabulary/role/adopted-premise` using `classificationTopic`.

| For | Start with |
| --- | --- |
| All authoring modules | [Consolidated EFFO ontology](ontology/effo-general-consolidation.ttl) |
| A specialist vocabulary | [Domain modules](ontology/domains/) |
| Qualified relation records | [Authoring SHACL shapes](constraints/general-consolidation/qualified-relations.ttl) |
| Pre-consolidation graphs | [Original ontology and validation contracts](https://github.com/hichamelkaissi/effo/tree/110ea9ee9dc358f4f16d9a161ce4d3112885b522) |

Generate a single import-free Turtle file or migrate and restore graph data from a full clone:

```bash
python -m scripts.effo_migrate schema effo-authoring.ttl
python -m scripts.effo_migrate scopes
python -m scripts.effo_migrate migrate original.ttl authoring.trig --scope LEGACY_ONTOLOGY_IRI
python -m scripts.effo_migrate restore authoring.trig restored.ttl

# Upgrade data already authored or migrated against the 493-property release.
python -m scripts.effo_migrate generalise previous.trig current.trig
python -m scripts.effo_migrate restore-generalisation current.trig previous-restored.trig
```

The migration applies declared general relations where the selected historical import scope licenses them. Proposed relations can be enabled individually with `--accept-proposed`. The migrator checks the subject and value types and keeps exact roles in qualified records when a direct projection would lose them. Keep both migration metadata graphs to restore the original dataset. The generalisation ledger preserves exact historical assertions, including multiple roles projected to the same edge and any canonical assertions already present. The registry’s scope describes the classification. An actual source, jurisdiction, model calibration or outcome requires evidence from the record. The optional detailed topics support compatibility and specialist queries; new records can introduce their own topics.

## Run the checks

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m scripts.inspect_ontology_modules
python -m pytest tests -q --strict-config --strict-markers -o xfail_strict=true
```

CI uses Python 3.12. Foundation validation exercises the active migrations and SHACL shapes and runs the original competency suite on the pinned compatibility release. The OWL profile workflow checks OWL 2 DL conformance, consistency and named-class satisfiability across both vocabularies.

Use `python -m scripts.check_ontology_coherence --check --json` to inspect the active object property count and duplicate declarations.

EFFO is in active alpha development and is released under the [MIT licence](LICENSE).
