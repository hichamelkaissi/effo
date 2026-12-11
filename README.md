# Economic & Financial Foundational Ontology (EFFO)

<p align="center">
  <img src="assets/logo.png" alt="EFFO - Economic & Financial Foundational Ontology" width="100%">
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml/badge.svg" alt="Foundation validation"></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/modular-competency-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/modular-competency-validation.yml/badge.svg" alt="Modular competency validation"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Status-Alpha-orange" alt="Alpha status">
</p>

**EFFO** is an open-source, modular ontology for representing economic and financial concepts, relationships, assumptions and theories in a machine-interpretable form. It supports semantic interoperability, formal validation and ontology-informed AI.

> [!IMPORTANT]
> EFFO distinguishes **economic phenomena**, **theoretical models**, **mathematical representations**, **observations** and **claims about knowledge**. Assumptions and conclusions belong to their applicable models and contexts; they are **not universal economic laws** merely because they appear in a textbook or an ontology module. EFFO is an ontology, not a populated economic knowledge graph or a numerical solver.

## Architecture

```mermaid
flowchart TD
    D[Specialised domain ontologies] --> C[Economic and financial core]
    C --> F[Foundational ontology]
    D -. conditional theories and claims .-> E[Epistemic and model context]
    E --> F
```

Arrows indicate semantic dependencies, not a requirement to import every domain. The foundation remains independently usable. Domains are separately maintained and can be selected and combined when a problem requires them, respecting their declared prerequisites. The OWL/Turtle files are authoritative; a property graph, including Neo4j, can be built as a separate operational representation.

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

### Specialised domains (alpha development)

The following entry points represent implemented, bounded domain coverage. Each has its own declared import closure. Existing integrated profiles remain available, but are not compulsory for domain consumers.

| Domain | Entry point and scope |
|---|---|
| Microeconomics | [Welfare and social choice](ontology/domains/microeconomics/microeconomics-welfare-social-choice.ttl), including its consumer, production, uncertainty and equilibrium prerequisites |
| Game theory | [Game theory](ontology/domains/game-theory/game-theory.ttl), with further epistemic games, information structures, signalling, refinements and global-game modules in the domain directory |
| Macroeconomics | [Macroeconomic models](ontology/domains/macroeconomics/macroeconomic-models.ttl), including national accounts and conditional model assessment |
| Accounting | [Independent accounting profile](ontology/profiles/effo-accounting.ttl), including reporting, recognition and digital interoperability |
| Financial networks | [Independent financial-network profile](ontology/profiles/effo-financial-networks.ttl), with separate [topology](ontology/domains/financial-networks/financial-network-topology.ttl) and settlement vocabulary |
| Mechanical clearing | [Eisenberg-Noe clearing](ontology/domains/financial-networks/financial-network-clearing.ttl), an optional conditional theory |
| Strategic repayment | [Strategic repayment](ontology/domains/financial-networks/financial-network-strategic-repayment.ttl), independently importable without mechanical clearing |
| Contingent financial support | [Conditional support](ontology/domains/financial-support/contingent-financial-support.ttl), reusable across facilities, guarantees and financing arrangements |

These are not exhaustive implementations of their disciplines. Econometrics, banking, asset pricing, monetary economics, corporate finance, public economics and further specialised economic and financial coverage remain areas for continued development. See the [domain architecture](docs/specifications/domains/architecture.md), [module discovery](docs/architecture/module-discovery-phase7.md), [generality review](docs/architecture/generality-review-phase8.md) and [modular competencies](docs/architecture/modular-competency-phase9.md).

Historical microeconomic increments remain documented in the [choice and production specification](docs/specifications/domains/microeconomics-phase32a.md), [theory semantics](docs/specifications/domains/microeconomics-phase32b.md), [consumer theory](docs/specifications/domains/microeconomics-phase32c.md) and [domain layout](docs/architecture/domain-layout-phase32d.md). Corresponding [SHACL shapes](constraints/domains/microeconomics/) and the [consumer-theory registry](registry/domains/microeconomics/microeconomics-consumer.json) remain separate from OWL imports.

### Permanent cross-domain epistemology extension

The foundational [epistemology module](ontology/foundations/epistemology.ttl) remains part of EFFO's historical foundation. The distinct [epistemic evaluation extension](ontology/extensions/epistemology/epistemic-evaluation.ttl) is a **permanent component of EFFO's integrated development architecture**, with its own [documentation](ontology/extensions/epistemology/README.md), [SHACL shapes](constraints/extensions/epistemology/epistemic-evaluation.ttl) and [term registry](registry/extensions/epistemology/epistemic-evaluation.json).

The extension records assessment contexts, evidence dependence, defeaters and context-specific method reliability. It supports theories and claims whose applicability depends on explicit model assumptions; evidential support, logical consequence, empirical corroboration, truth and knowledge are not interchangeable. No single philosophical theory of knowledge is imposed on every model or domain.

The versioned [integrated epistemic profile](ontology/profiles/effo-integrated-epistemic.ttl) imports this extension alongside model-dependent microeconomic theory. It is a canonical **development profile**, not a retroactive addition to the immutable five-module Alpha 11 foundation. See the [profile specification and validation boundaries](docs/validation/integrated-epistemic-profile.md) and the [original philosophy review](docs/reviews/2026-12-09-philosophy-epistemology-review.md).

## Getting started

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m scripts.inspect_ontology_modules
```

The [foundation entry point](ontology/effo.ttl) and [integrated core entry point](ontology/core/economic-financial-core.ttl) are Turtle/OWL ontologies. Resolve imports locally rather than assuming public namespace resolution is operational. See the [integrated core specification](docs/specifications/core/integrated-core.md) and [formal toolchain](docs/validation/formal_toolchain.md).

For a selected domain, use its ontology IRI. For example:

```bash
python -m scripts.inspect_ontology_modules \
  --select https://w3id.org/effo/ontology/profiles/effo-financial-networks
```

Repeat `--select` for additional modules; shared dependencies are deduplicated. This does not change any ontology or activate unrelated SHACL profiles.

### Alpha distribution candidates

The [alpha candidate guide](docs/releases/alpha-candidate.md) explains how to build a reproducible, commit-pinned ontology-only ZIP for one or more selected roots, with original OWL bytes, a local XML catalog, licence and SHA-256 manifest. Use a reviewed commit and retain the validation evidence for that same commit. Packaging does not certify a release. Public release versioning, publication and namespace deployment remain separate decisions.

## Modelling principles

- **Model dependence:** completeness, convexity, differentiability, rationality and equilibrium conditions are explicit assumptions where applicable, not universal defaults.
- **Epistemic discipline:** a formal consequence, an empirical finding, a forecast and an observed fact have different statuses; provenance is not proof of truth.
- **Separation of concerns:** OWL expresses semantic commitments; optional SHACL profiles check bounded data constraints; Python and formal reasoners handle additional computational and logical checks.
- **Modularity:** shared economic concepts belong in the core; specialised results belong in the appropriate domain modules. Avoid compulsory dependencies between competing theories.
- **Generality:** reuse economically meaningful concepts across problems rather than adding a class for each equation, variable or research application.
- **Traceability:** source references, model scope and validation evidence are kept separate from unsupported claims of completeness.

## Validation and project status

EFFO uses RDF/Turtle, OWL 2 DL, SHACL, Python tests and OWL API/HermiT. The [Foundation validation workflow](.github/workflows/foundation-validation.yml) runs the existing strict regression and reasoning checks and produces unified execution evidence. The [Modular competency validation workflow](.github/workflows/modular-competency-validation.yml) separately reasons over twelve reviewed independent and optional domain selections. Both workflows must pass on the same candidate commit.

```bash
python -m pytest -q
```

The Phase 2 integrated core milestone recorded **680 vocabulary resources across 14 ontology files**, including two aggregate entry points, within its bounded alpha scope. See the [Phase 2 milestone record](docs/validation/core/phase-2-milestone.md) for dated evidence and outstanding acceptance conditions. The [Phase 3.9 integration profile](ontology/profiles/effo-cross-domain-integration.ttl) and other historical profiles remain versioned development resources. The older [specialised-domain implementation catalogue](docs/validation/current-specialised-domains.md) records an earlier development stage; the domain table above reflects the later implemented scope.

A successful workflow is bounded evidence for the tested scope, not a proof of every possible combination, mathematical theorem, empirical claim or complete requirement coverage. The existing unified evidence's release blockers remain in force. EFFO is in alpha development; stable release, public namespace resolution and full release certification are not established by this README or by the packaging utility.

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
- [Alpha candidate preparation and acceptance](docs/releases/alpha-candidate.md)

## Contributing

Contributions to definitions, axioms, competency questions, interoperability mappings, tests and documentation are welcome. Read the [contribution guidelines](CONTRIBUTING.md).

## License

EFFO is released under the [MIT License](LICENSE).
