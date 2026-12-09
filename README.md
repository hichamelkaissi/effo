<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%">
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions">
    <img src="https://img.shields.io/badge/Validation-GitHub%20Actions-blue" alt="Validation">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License">
  </a>
  <img src="https://img.shields.io/badge/OWL-2%20DL-blue" alt="OWL 2 DL">
  <img src="https://img.shields.io/badge/RDF-1.1-blue" alt="RDF 1.1">
  <img src="https://img.shields.io/badge/Status-Alpha-orange" alt="Development Status">
</p>

## About

The **Economic & Financial Foundational Ontology (EFFO)** is an open-source, modular and extensible ontology designed to provide a formal semantic foundation for economics and finance.

EFFO aims to establish a unified representation of economic and financial entities, relationships, activities, mathematical structures, theoretical models, institutional arrangements and empirical observations.

Its architecture supports knowledge representation, semantic interoperability, automated reasoning, knowledge graph construction and ontology-informed artificial intelligence.

EFFO is designed to remain neutral across competing economic and financial theories, institutional frameworks and methodological approaches.

## Objectives

- Establish a coherent ontological foundation for economics and finance.
- Provide formally defined, machine-readable economic and financial concepts.
- Support interoperability between theoretical, empirical and institutional knowledge.
- Preserve distinctions between economic reality and its mathematical, statistical and informational representations.
- Enable logical reasoning and systematic semantic validation.
- Support the development of specialised domain ontologies, knowledge graphs and artificial intelligence systems.

## Architecture

EFFO adopts a layered and modular architecture consisting of three principal levels:

```mermaid
flowchart TD
    A["Specialised Economic and Financial Ontologies"]
    B["Economic and Financial Core"]
    C["Foundational Ontology"]

    A --> B
    B --> C
```

Each layer builds upon the semantic infrastructure provided by the preceding layer.

### Foundational Ontology

The foundational layer establishes domain-independent concepts and formal structures.

| Module | Scope |
|---|---|
| [Entity](ontology/foundations/entity.ttl) | Entities, characteristics, occurrences and information content |
| [Relation](ontology/foundations/relation.ttl) | Relations, propositions, mathematical structures and formal expressions |
| [Epistemology](ontology/foundations/epistemology.ttl) | Knowledge, evidence, scientific models, hypotheses and uncertainty |
| [Context](ontology/foundations/context.ttl) | Temporal, contextual, provenance and applicability semantics |

The foundational modules are accessible through the [EFFO foundational ontology](ontology/effo.ttl).

### Economic and Financial Core

The economic and financial core extends the foundational layer with concepts shared across economics and finance.

| Module | Scope |
|---|---|
| [Agents and Institutions](ontology/core/agents.ttl) | Economic agents, organisations, institutions and contextual roles |
| [Resources and Capital](ontology/core/resources.ttl) | Resources, goods, services, capabilities and capital use |
| [Rights and Obligations](ontology/core/rights-obligations.ttl) | Ownership, claims, obligations, agreements and legal applicability |
| [Value and Money](ontology/core/value-money.ttl) | Economic value, prices, monetary quantities, costs and valuation |
| [Activities and Exchange](ontology/core/activities.ttl) | Production, consumption, investment, transactions, payments and settlement |
| [Financial Instruments](ontology/core/financial-instruments.ttl) | Financial instruments, positions, contractual cash flows, exposure and risk |
| [Economic Measurement](ontology/core/measurement.ttl) | Stocks, flows, rates, ratios, aggregation, consolidation and accounting recognition |
| [Preferences and Decisions](ontology/core/decisions.ttl) | Preferences, utility, incentives, beliefs, expectations and economic decisions |

The complete core is accessible through the [Integrated Economic and Financial Core](ontology/core/economic-financial-core.ttl).

### Specialised Domain Ontologies

The specialised layer will extend the economic and financial core into individual research domains.

Planned domains include, but are not limited to:

- Microeconomics
- Macroeconomics
- Monetary economics
- International economics
- Public economics
- Labour economics
- Development economics
- Behavioural economics
- Financial economics
- Corporate finance
- Asset pricing
- Banking and financial intermediation
- Financial markets and market microstructure
- Financial networks and systemic risk
- Accounting
- Econometrics
- Game theory and decision theory

## Design Principles

EFFO is developed according to the following principles:

- **Formal semantics:** Explicit definitions and logically interpretable relationships.
- **Modularity:** Independently maintained modules with controlled dependencies.
- **Extensibility:** Specialised ontologies can extend the common semantic foundation.
- **Theory neutrality:** Competing theoretical frameworks can coexist without universal endorsement.
- **Context sensitivity:** Economic concepts may depend on temporal, institutional, legal and methodological contexts.
- **Epistemic transparency:** Observations, assumptions, hypotheses, expectations and established facts remain distinguishable.
- **Semantic interoperability:** Established semantic web standards and external vocabularies are reused where appropriate.
- **Reproducibility:** Ontological commitments and validation evidence are systematically documented.

## Technical Framework

EFFO uses established semantic web technologies.

| Technology | Purpose |
|---|---|
| RDF 1.1 | Graph-based knowledge representation |
| OWL 2 DL | Formal ontology semantics and logical reasoning |
| Turtle | Human-readable ontology serialisation |
| SHACL | Structural and semantic constraint validation |
| SPARQL | Semantic querying |
| Python | Validation, testing and evidence generation |
| OWL API and HermiT | Formal ontology verification |

## Validation

EFFO employs a multilayered validation framework incorporating:

- RDF syntax and serialisation checks.
- OWL 2 DL profile verification.
- Logical consistency and class satisfiability checks.
- Positive entailment and non-entailment controls.
- SHACL constraint validation.
- Competency question testing.
- Mathematical and temporal validation.
- Cross-module integration testing.
- Vocabulary registry and dependency verification.
- Automated regression testing.
- Reproducible validation evidence.

Validation is performed through [GitHub Actions](https://github.com/hichamelkaissi/effo/actions).

Passing automated validation controls does not, by itself, constitute certification of complete semantic coverage or stable release readiness.

## Getting Started

Clone the repository:

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
```

The principal ontology entry points are:

| Entry point | Description |
|---|---|
| [`ontology/effo.ttl`](ontology/effo.ttl) | Foundational ontology |
| [`ontology/core/economic-financial-core.ttl`](ontology/core/economic-financial-core.ttl) | Integrated economic and financial core |

Ontology files can be inspected using OWL-compatible ontology engineering tools, such as [Protégé](https://protege.stanford.edu/).

During alpha development, local ontology files and dependency locks should be used for reproducible validation. Public namespace resolution and immutable release distribution remain subject to verification.

## Repository Structure

```text
effo/
├── assets/
├── ontology/
│   ├── foundations/
│   ├── core/
│   └── effo.ttl
├── constraints/
├── registry/
├── docs/
├── scripts/
├── tests/
├── tools/
├── CHANGELOG.md
├── CONTRIBUTING.md
├── IMPLEMENTATION_NOTES.md
├── LICENSE
└── README.md
```

## Project Status

EFFO is currently under active development.

The foundational ontology and the eight shared economic and financial core modules have been implemented. The integrated core is undergoing final automated verification.

| Development phase | Status |
|---|---|
| Ontological requirements and architecture | Completed |
| Foundational ontology | Implemented |
| Economic and financial core | Implemented |
| Integrated core validation | Under verification |
| Specialised domain ontologies | Planned |
| External interoperability and alignment | Planned extensions |
| Stable public release | Pending |

The current alpha implementation contains 680 vocabulary resources across the foundational and economic and financial core layers.

EFFO has not yet reached a stable, release-certified version. Its vocabulary and interfaces may evolve during development.

## Documentation

- [Documentation](docs/)
- [Ontological specifications](docs/specifications/)
- [Economic and financial core specifications](docs/specifications/core/)
- [Core architecture](docs/specifications/core/architecture.md)
- [Competency questions](docs/specifications/core/competency_questions.md)
- [Validation documentation](docs/validation/)
- [Implementation notes](IMPLEMENTATION_NOTES.md)
- [Changelog](CHANGELOG.md)

## Contributing

Contributions from researchers, economists, financial scientists, mathematicians, computer scientists, ontology engineers and other interested contributors are welcome.

Contributions may include ontological definitions, theoretical extensions, competency questions, formal axioms, validation controls, interoperability mappings and documentation.

Please consult the [contribution guidelines](CONTRIBUTING.md) before submitting contributions.

## License

EFFO is released under the [MIT License](LICENSE).
