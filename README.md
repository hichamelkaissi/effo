[![Foundation validation](https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml/badge.svg)](https://github.com/hichamelkaissi/effo/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Status: Alpha](https://img.shields.io/badge/Status-Alpha-orange)

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%">
</p>

## About

The **Economic & Financial Foundational Ontology (EFFO)** is an open-source, modular and extensible ontology providing a formal semantic foundation for economics and finance. It supports knowledge representation, semantic interoperability, automated reasoning, knowledge graph construction and ontology-informed artificial intelligence.

EFFO distinguishes economic reality from its mathematical, theoretical, statistical and informational representations. Competing theories and institutional frameworks can coexist without universal endorsement. EFFO is an ontology, not a populated economic knowledge graph or a trained language model.

## Architecture

```mermaid
flowchart TD
    D[Specialised domain ontologies — planned] --> C[Economic and financial core]
    C --> F[Foundational ontology]
```

Arrows indicate dependencies. The foundation remains independently usable.

### Foundational ontology

| Module | Scope |
|---|---|
| [Entity](ontology/foundations/entity.ttl) | Entities, characteristics, occurrences and information content |
| [Relation](ontology/foundations/relation.ttl) | Relations, propositions and mathematical expressions |
| [Epistemology](ontology/foundations/epistemology.ttl) | Evidence, scientific models, hypotheses and uncertainty |
| [Context](ontology/foundations/context.ttl) | Time, provenance, applicability and qualified quantities |

### Economic and financial core

| Module | Scope |
|---|---|
| [Agents and institutions](ontology/core/agents.ttl) | Agency, organisations, institutions and roles |
| [Resources and capital](ontology/core/resources.ttl) | Goods, services, resources and capital use |
| [Rights and obligations](ontology/core/rights-obligations.ttl) | Ownership, claims, obligations and agreements |
| [Value and money](ontology/core/value-money.ttl) | Prices, costs, monetary quantities and valuations |
| [Activities and exchange](ontology/core/activities.ttl) | Production, consumption, transactions, payments and settlement |
| [Financial instruments](ontology/core/financial-instruments.ttl) | Instruments, positions, contractual flows, exposure and risk |
| [Economic measurement](ontology/core/measurement.ttl) | Stocks, flows, rates, ratios, aggregation and recognition |
| [Preferences and decisions](ontology/core/decisions.ttl) | Preferences, utility, expectations, choices and theoretical mechanisms |

## Getting started

```sh
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The [foundation entry point](ontology/effo.ttl) and [integrated core entry point](ontology/core/economic-financial-core.ttl) are Turtle OWL ontologies. Use the local dependency locks to resolve imports reproducibly rather than assuming live namespace resolution. See the [integrated core specification](docs/specifications/core/integrated-core.md) and [formal toolchain](docs/validation/formal_toolchain.md). The GitHub Actions workflow runs the strict Python/SHACL suite, formal OWL checks and unified evidence gate.

## Design and validation

EFFO uses RDF 1.1, Turtle, OWL 2 DL and SHACL, with procedural Python checks and formal OWL API/HermiT reasoning. Validation covers syntax, import integrity, class satisfiability, consistency, selected entailments and non-entailments, competency questions and cross-module regression. These are bounded controls, not proofs of complete semantic coverage.

## Project status

The foundational ontology and eight shared core modules have been implemented and CI verified within their bounded alpha scope. The integrated core comprises 680 vocabulary resources across 14 ontology files (including two aggregate entry points).

| Phase | Status |
|---|---|
| Requirements and architecture | Specified |
| Foundational ontology | Implemented and CI verified |
| Economic and financial core | Implemented and CI verified |
| Integrated core validation | CI verified |
| Specialised domains | Planned |
| Stable release | Not certified |

See the [Phase 2 development milestone](docs/validation/core/phase-2-milestone.md) for the dated evidence snapshot and outstanding acceptance conditions. Public namespace resolution and immutable distribution are not certified. Alpha interfaces may evolve.

## Roadmap

The next phase will specify and develop specialised domain ontologies, including microeconomics, macroeconomics, decision and game theory, accounting, econometrics, banking, monetary economics, asset pricing, corporate finance, financial networks and systemic risk. Domain order and scope remain subject to dependency analysis. External alignment, broader validation and release governance remain ongoing work.

## Documentation

- [Specifications](docs/specifications/)
- [Core architecture](docs/specifications/core/architecture.md)
- [Core competency questions](docs/specifications/core/competency_questions.md)
- [Validation](docs/validation/)
- [Implementation notes](IMPLEMENTATION_NOTES.md)
- [Changelog](CHANGELOG.md)

## Contributing

Contributions to definitions, formal axioms, competency questions, tests, interoperability mappings and documentation are welcome. See the [contribution guidelines](CONTRIBUTING.md).

## License

EFFO is licensed under the [MIT License](LICENSE).
