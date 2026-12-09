# Economic & Financial Foundational Ontology (EFFO)

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%">
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml/badge.svg" alt="Foundation validation"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Status-Alpha-orange" alt="Alpha status">
</p>

**EFFO** is an open-source, modular ontology for representing economic and financial concepts, relationships, assumptions and theories in a machine-interpretable form. It supports semantic interoperability, knowledge graphs, formal validation and ontology-informed AI.

> [!IMPORTANT]
> EFFO distinguishes **economic phenomena**, **theoretical models**, **mathematical representations**, **observations** and **claims about knowledge**. Assumptions and conclusions belong to their applicable models and contexts; they are **not universal economic laws** merely because they appear in a textbook or an ontology module.

## Architecture

```mermaid
flowchart TD
    D[Specialised domain ontologies] --> C[Economic and financial core]
    C --> F[Foundational ontology]
    D -. conditional theories and claims .-> E[Epistemic and model context]
    E --> F
```

Arrows indicate semantic dependencies, not a requirement to import every domain. The foundation remains independently usable. The OWL/Turtle files are authoritative; a property graph, including Neo4j, can be built as a separate operational representation.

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

### Specialised domains — in development

Microeconomics is the first implemented specialised domain. Its OWL modules are grouped in [`ontology/domains/microeconomics/`](ontology/domains/microeconomics/), with corresponding [SHACL shapes](constraints/domains/microeconomics/) and [consumer-theory registry](registry/domains/microeconomics/microeconomics-consumer.json). The modules represent optimisation problems, demand correspondences and conditional mathematical claims without imposing their hypotheses on every economic model. Game theory is also implemented as an alpha subdomain in [`ontology/domains/game-theory/`](ontology/domains/game-theory/), covering strategic games, epistemic game theory, signalling, information structures, equilibrium refinements and conditional global-game selection. Macroeconomics, econometrics, accounting, banking, asset pricing, monetary economics, corporate finance, public economics, financial networks and systemic risk remain on the broader roadmap.

| Increment | Content | Status |
|---|---|---|
| [Phase 3.1 — Domain architecture](docs/specifications/domains/architecture.md) | Domain boundaries, dependencies and requirements | Specification |
| [Phase 3.2a — Microeconomics](docs/specifications/domains/microeconomics-phase32a.md) | Choice, demand, production and model-scoped assumptions | Alpha implementation |
| [Phase 3.2b — Theory semantics](docs/specifications/domains/microeconomics-phase32b.md) | Optimisation, conditional theorems and applicability | Alpha implementation |
| [Phase 3.2c — Consumer theory](docs/specifications/domains/microeconomics-phase32c.md) | Utility and expenditure optimisation, Marshallian and Hicksian demand, and conditional Slutsky relationships | Alpha implementation; bounded local tests |
| [Phase 3.2d — Domain modularisation](docs/architecture/domain-layout-phase32d.md) | Specialised-domain subfolders, cross-cutting extensions and versioned profiles | Repository layout implemented |

### Permanent cross-domain epistemology extension

The foundational [epistemology module](ontology/foundations/epistemology.ttl) remains part of EFFO's historical foundation. The distinct [epistemic evaluation extension](ontology/extensions/epistemology/epistemic-evaluation.ttl) is a **permanent component of EFFO's integrated development architecture**, with its own [documentation](ontology/extensions/epistemology/README.md), [SHACL shapes](constraints/extensions/epistemology/epistemic-evaluation.ttl) and [term registry](registry/extensions/epistemology/epistemic-evaluation.json).

The extension records assessment contexts, evidence dependence, defeaters and context-specific method reliability. It supports theories and claims whose applicability depends on explicit model assumptions; evidential support, logical consequence, empirical corroboration, truth and knowledge are not interchangeable. No single philosophical theory of knowledge is imposed on every model or domain.

The versioned [integrated epistemic profile](ontology/profiles/effo-integrated-epistemic.ttl) imports this extension alongside model-dependent microeconomic theory. It is a canonical **development profile**, not a retroactive addition to the immutable five-module Alpha 11 foundation. See the [profile specification and validation boundaries](docs/validation/integrated-epistemic-profile.md) and the [original philosophy review](docs/reviews/2026-12-09-philosophy-epistemology-review.md).

## Getting started

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The [foundation entry point](ontology/effo.ttl) and [integrated core entry point](ontology/core/economic-financial-core.ttl) are Turtle/OWL ontologies. Resolve imports using the repository's local dependency locks rather than assuming that public namespace resolution is operational. See the [integrated core specification](docs/specifications/core/integrated-core.md) and [formal toolchain](docs/validation/formal_toolchain.md).

For individual domain increments, consult the corresponding specifications and run their focused tests before running the complete validation suite. See the [current specialised-domain implementation catalogue](docs/validation/current-specialised-domains.md) and [Phase 3.9 integration profile](ontology/profiles/effo-cross-domain-integration.ttl) for scope and validation boundaries.

## Modelling principles

- **Model dependence:** completeness, convexity, differentiability, rationality and equilibrium conditions are explicit assumptions where applicable, not universal defaults.
- **Epistemic discipline:** a formal consequence, an empirical finding, a forecast and an observed fact have different statuses; provenance is not proof of truth.
- **Separation of concerns:** OWL expresses semantic commitments; SHACL checks bounded data constraints; Python and formal reasoners handle additional computational and logical checks.
- **Modularity:** shared economic concepts belong in the core; specialised results belong in the appropriate domain modules.
- **Traceability:** source references, model scope and validation evidence are kept separate from unsupported claims of completeness.

## Validation and project status

EFFO uses RDF/Turtle, OWL 2 DL, SHACL, Python tests and an OWL API/HermiT workflow. The [Foundation validation workflow](.github/workflows/foundation-validation.yml) is responsible for repository CI; its live badge above indicates the current result.

The Phase 2 integrated core milestone recorded **680 vocabulary resources across 14 ontology files**, including two aggregate entry points, within its bounded alpha scope. See the [Phase 2 milestone record](docs/validation/core/phase-2-milestone.md) for dated evidence and outstanding acceptance conditions. Phase 3 increments require their own full CI, SHACL and formal reasoner gates; focused local tests are not a substitute for release certification.

| Workstream | Status |
|---|---|
| Foundational ontology | Implemented; bounded Phase 2 validation evidence |
| Economic and financial core | Implemented; bounded Phase 2 validation evidence |
| Specialised domain architecture | Phase 3.1 specification; Phase 3.2d subdomain layout implemented |
| Microeconomic ontology and theory | Phases 3.2a–3.6 alpha modules; bounded validation evidence |
| Game theory and information economics | Phases 3.7–3.8e alpha modules; includes epistemic games and global games |
| Cross-domain semantic integration | Phase 3.9 additive 30-module profile and conditional-claim validation hardening |
| Cross-domain epistemic evaluation | Permanent integrated development extension; distinct from historical foundation |
| Integrated epistemic and consumer-theory profiles | Versioned and locally pinned; release-level certification remains separate |
| Stable release, public namespace resolution and immutable distribution | Not certified |

EFFO remains an **ontology project**, not a populated economic knowledge graph or trained language model.

## Documentation

- [Core architecture](docs/specifications/core/architecture.md)
- [Microeconomics domain specification](docs/specifications/domains/microeconomics-phase32c.md)
- [Epistemology extension documentation](ontology/extensions/epistemology/README.md)
- [Integrated epistemic profile](docs/validation/integrated-epistemic-profile.md)
- [Core competency questions](docs/specifications/core/competency_questions.md)
- [Specifications](docs/specifications/)
- [Validation evidence](docs/validation/)
- [Implementation notes](IMPLEMENTATION_NOTES.md)
- [Changelog](CHANGELOG.md)

## Contributing

Contributions to definitions, axioms, competency questions, interoperability mappings, tests and documentation are welcome. Read the [contribution guidelines](CONTRIBUTING.md).

## License

EFFO is released under the [MIT License](LICENSE).
