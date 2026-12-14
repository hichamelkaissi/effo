# EFFO — Economic & Financial Foundational Ontology

<p align="center">
  <img src="assets/logo.png" alt="EFFO - Economic & Financial Foundational Ontology" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml/badge.svg" alt="Foundation validation" /></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/modular-competency-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/modular-competency-validation.yml/badge.svg" alt="Modular competency validation" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-0B315C.svg" alt="MIT licence" /></a>
  <img src="https://img.shields.io/badge/Status-Alpha-247F83.svg" alt="Alpha development" />
</p>

<p align="center"><strong>Formal semantics · Modular economics and finance · Epistemic discipline · Symbolic reasoning · Knowledge-graph interoperability</strong></p>

**EFFO** is an open-source, modular **OWL 2 DL ontology** for expressing economic and financial entities, relationships, decisions, models, assumptions and claims in a machine-interpretable form. Its foundations and extensions also support problems that cross disciplinary boundaries, including unfamiliar theories and new scientific claims.

> [!IMPORTANT]
> **An ontology is not a populated knowledge graph, a numerical model or a truth oracle.** EFFO provides semantic distinctions and reasoning structures. A mathematically valid model result, a well-sourced assertion, an empirical observation and an established real-world fact must not be silently treated as equivalent. Conclusions depend on the assumptions, evidence and contexts that justify them.

## What makes EFFO different?

| Capability | Design principle |
| :--- | :--- |
| **Foundational and modular** | Reuse common concepts without requiring every specialist domain to be imported. |
| **Cross-domain reasoning** | Combine concepts from multiple disciplines in one problem while preserving their different roles. |
| **Epistemologically aware** | Represent scientific claims, assumptions, evidence, provenance, objections and context-qualified assessments. |
| **Contextual applicability** | Keep an inference valid in its original setting distinct from whether its conclusion is justified elsewhere. |
| **Theory-neutral by default** | Do not impose one equilibrium, valuation method, financing objective or empirical model on all applications. |
| **Knowledge-graph ready** | Supply reusable RDF/OWL semantics for independently constructed, provenance-aware knowledge graphs. |
| **Tested semantics** | Check selected module closures with Python, SHACL and OWL 2 DL/HermiT competency validation. |

## Architecture and epistemological reasoning

```mermaid
%%{init: {"theme":"base","themeVariables":{"edgeLabelBackground":"#ffffff00","lineColor":"#788594"}}}%%
flowchart TB
    subgraph ONTOLOGY["EFFO - formal ontology"]
        direction LR
        F["Foundations<br/>entity · relation · time · context"]
        C["Economic & financial core<br/>agents · resources · rights · value"]
        D["Opt-in domains<br/>economics · accounting · finance · networks"]
        E["Epistemic semantics<br/>models · claims · evidence · defeaters"]
        F -->|"supports"| C
        C -->|"reused by"| D
        F -->|"supports"| E
        E -. "qualifies claims" .-> D
    end

    subgraph APPLICATION["Illustrative downstream application — not built into EFFO"]
        direction LR
        S["Papers · disclosures<br/>observations · new claims"]
        A["Attributed statements<br/>and candidate assertions"]
        J["Epistemological assessment<br/>evidence · inference · assumptions<br/>scope · defeaters · transfer"]
        K["Contextual, provenance-aware<br/>knowledge graph"]
        R["OWL reasoning · SHACL checks<br/>queries and applications"]
        S --> A
        A --> J
        J --> K
        K --> R
    end

    E -. "evaluation vocabulary" .-> J
    C -. "shared semantics" .-> K
    D -. "optional semantics" .-> K

    style F fill:#0C2D57,stroke:#0C2D57,stroke-width:2px,color:#ffffff
    style C fill:#15416C,stroke:#15416C,stroke-width:2px,color:#ffffff
    style D fill:#17527A,stroke:#17527A,stroke-width:2px,color:#ffffff
    style E fill:#168285,stroke:#126366,stroke-width:2px,color:#ffffff
    style S fill:#4E6478,stroke:#354657,stroke-width:2px,color:#ffffff
    style A fill:#4E6478,stroke:#354657,stroke-width:2px,color:#ffffff
    style J fill:#168285,stroke:#126366,stroke-width:2px,color:#ffffff
    style K fill:#165D73,stroke:#164A5B,stroke-width:2px,color:#ffffff
    style R fill:#165D73,stroke:#164A5B,stroke-width:2px,color:#ffffff
    linkStyle default stroke:#788594,stroke-width:2px
```

**How to read this diagram:** Solid arrows in the ontology layer show *conceptual reuse*, not a requirement to load every module. Dashed arrows identify optional cross-cutting semantics. The lower pipeline is an **illustrative application workflow**, not a claim that EFFO itself parses papers, verifies truth or automatically builds knowledge graphs.

**The epistemological step matters.** When a claim is extracted from a new paper or report, an application should preserve who asserted it, its model and assumptions, the evidence and inference offered, relevant defeaters, and whether the grounds extend to the intended context. If one transfer argument fails, a narrower result or independently supported conclusion may still hold. Assessment is not the same as certification of truth.

## Ontology modules

### Foundational ontology

| Module | Covers |
| :--- | :--- |
| [Entity](ontology/foundations/entity.ttl) | Entities, identity, roles and information content |
| [Relation](ontology/foundations/relation.ttl) | Relations, propositions and formal representations |
| [Epistemology](ontology/foundations/epistemology.ttl) | Scientific modelling, evidence and the status of claims |
| [Context](ontology/foundations/context.ttl) | Time, provenance, applicability and contextual qualifications |

The [foundation entry point](ontology/effo.ttl) supplies the foundational import closure. The [economic and financial core entry point](ontology/core/economic-financial-core.ttl) provides an additional integrated selection.

### Economic and financial core

| Module | Covers |
| :--- | :--- |
| [Agents and institutions](ontology/core/agents.ttl) | Agents, organisations, institutions and roles |
| [Resources and capital](ontology/core/resources.ttl) | Economic resources, goods, services and uses |
| [Rights and obligations](ontology/core/rights-obligations.ttl) | Claims, entitlements, obligations and agreements |
| [Value and money](ontology/core/value-money.ttl) | Monetary values, prices, costs and valuations |
| [Activities and exchange](ontology/core/activities.ttl) | Economic activity, transactions, payments and settlement |
| [Financial instruments](ontology/core/financial-instruments.ttl) | Instruments, positions, contingent flows and exposures |
| [Economic measurement](ontology/core/measurement.ttl) | Stock-flow distinctions, quantities, rates and aggregation |
| [Preferences and decisions](ontology/core/decisions.ttl) | Decision alternatives, preferences, objectives and expectations |

### Optional and specialised domains

These are **bounded alpha implementations**, not claims that any discipline has been completely encoded. Select and combine the modules relevant to a problem, respecting their actual declared imports.

| Domain | Example entry point |
| :--- | :--- |
| Microeconomics | [Consumer theory](ontology/domains/microeconomics/microeconomics-consumer.ttl) · [General equilibrium](ontology/domains/microeconomics/microeconomics-general-equilibrium.ttl) |
| Game theory | [Game theory](ontology/domains/game-theory/game-theory.ttl) · [Information structures](ontology/domains/game-theory/game-information-structures.ttl) |
| Macroeconomics | [Macroeconomic models](ontology/domains/macroeconomics/macroeconomic-models.ttl) · [National accounts](ontology/domains/macroeconomics/national-accounts-foundations.ttl) |
| Accounting | [Independent accounting profile](ontology/profiles/effo-accounting.ttl) |
| Financial networks | [Independent financial-network profile](ontology/profiles/effo-financial-networks.ttl) · [Topology](ontology/domains/financial-networks/financial-network-topology.ttl) |
| Financial support | [Contingent financial support](ontology/domains/financial-support/contingent-financial-support.ttl) |
| Statistics and econometrics | [Statistical inference](ontology/domains/statistics/statistical-inference.ttl) · [Causal identification](ontology/domains/statistics/causal-identification.ttl) |
| Asset pricing | [Payoffs](ontology/domains/asset-pricing/asset-pricing-payoffs.ttl) · [Portfolios](ontology/domains/asset-pricing/asset-pricing-portfolio.ttl) · [Mechanisms](ontology/domains/asset-pricing/asset-pricing-mechanisms.ttl) |
| Corporate finance | [Allocation](ontology/domains/corporate-finance/corporate-finance-allocation.ttl) · [Claims](ontology/domains/corporate-finance/corporate-finance-claims.ttl) · [Valuation scenarios](ontology/domains/corporate-finance/corporate-finance-valuation-scenarios.ttl) · [Governance](ontology/domains/corporate-finance/corporate-finance-governance.ttl) |

### Cross-domain epistemology

The [epistemic evaluation extension](ontology/extensions/epistemology/epistemic-evaluation.ttl) and [epistemic guardian extension](ontology/extensions/epistemology/epistemic-guardian.ttl) support evidence-sensitive and defeasible assessment. Their corresponding [SHACL profiles](constraints/extensions/epistemology/) are separate from OWL imports. The [integrated epistemic profile](ontology/profiles/effo-integrated-epistemic.ttl) is an optional development composition, not a universal import for every domain.

EFFO can represent a model result without asserting its empirical validity; a source attribution without endorsing its truth; and a conclusion supported independently of an unsuccessful contextual transfer. The ontology does not impose one philosophical theory of knowledge as a compulsory axiom.

### Using the review profiles

For evidence and model-aware evaluation, load the [integrated epistemic profile](ontology/profiles/effo-integrated-epistemic.ttl) with its OWL imports. Its closure supplies the foundation axioms for `EvidenceItem`, `ModelSpecification` and `SourceVersion`. Users composing smaller graphs can load [context](ontology/foundations/context.ttl) alongside the epistemic-evaluation extension.

Corporate finance reached C6 on 12 December 2026. The [C6 review manifest](docs/specifications/domains/corporate-finance-c6-review-profile.json) lists the six SHACL files used together on the corporate and coastal case studies. Merge those shapes and run pySHACL on the instance data with its required type information. The corporate integration query retrieves reviews for inspection, including held reviews. An agent acting on readiness must check the review outcome and validate the graph. [Executable examples](tests/test_corporate_finance_c6.py)

For a supported transfer, the target inference uses the original result and a sourced bridge. When an intermediate inference supplies a premise, link the consuming warrant to that specific inference with `<urn:effo:contextual-applicability-review:premiseWarrant>`. Record all such inferential dependencies in the submitted route. Independent support needs its own grounds in the target inquiry. Separate observations can come from the same document. The checks operate on the dependencies and evidence identities supplied in the graph. [Contextual review policy](constraints/profiles/epistemology/contextual-applicability-review.ttl)

An agent adopting an assessment of a revised model can apply the [model-revision adoption profile](constraints/profiles/epistemology/model-revision-adoption.ttl) alongside the base Guardian and model-evolution shapes. Mark the impact as `AdoptedRevisionImpact` in the `urn:effo:model-revision-adoption:` namespace and supply its `revision`, `context` and `warrant` in that namespace. Record any known open objections with `openDefeater`. The warrant must concern the exact claim and an inquiry about the revised child model. Ordinary attributed assessments can record what an author concluded.

## Getting started

The repository targets Python 3.12 in CI. From a local checkout:

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m scripts.inspect_ontology_modules
```

Inspect a particular independently selectable root and its local import closure:

```bash
python -m scripts.inspect_ontology_modules \
  --select https://w3id.org/effo/ontology/profiles/effo-financial-networks
```

For reproducible candidate packaging, use [`scripts/build_alpha_candidate.py`](scripts/build_alpha_candidate.py), which requires explicit `--select` and `--output` arguments. Candidate packaging is **not** release certification.

## Validation

EFFO uses **RDF/Turtle**, **OWL 2 DL**, **SHACL**, Python tests and **OWL API/HermiT**. Its validation workflows exercise positive and adversarial cases, import-closure contracts and bounded cross-domain competencies.

```bash
python -m pip install -r requirements-ci.txt
python scripts/run_strict_validation.py
```

- [Foundation validation](.github/workflows/foundation-validation.yml): Python/SHACL regressions, OWL/HermiT checks and unified execution evidence.
- [Modular competency validation](.github/workflows/modular-competency-validation.yml): independent and opt-in module reasoning checks.
- [Symbolic reasoning](.github/workflows/symbolic-reasoning-acceptance.yml) and [epistemic composition/KG qualification](.github/workflows/epistemic-stack-acceptance.yml): standalone contextual, abductive and warrant-guarded reasoning checks.
- [International economics](.github/workflows/international-economics-acceptance.yml) and [specialist domain audits](.github/workflows/specialist-domain-audits.yml): grouped domain competency validation.

### Unified historical accounting-lock validation

The original phase-2 through phase-9 accounting closure and competency locks are
checked by **one** read-only entry point:

```bash
python -m scripts.check_accounting_profiles --all
python -m pytest -q tests/test_accounting_profile_unification.py
```

The historical lock JSON files, ontology sources, import checks and original
source digests have **not** been altered. Phase-specific executable scripts have
been retired; prior implementations remain recoverable from Git history.
This is an engineering audit, not evidence of financial reporting truth or
successful reasoning over genuinely unseen research.

### Lean functional test groups

Tests are organised by **semantic responsibility**, with automatic pytest markers that retain historical test IDs and all authored positive and adversarial cases. Fast local checks can use:

```bash
python -m pytest -q -m effo_ontology
python -m pytest -q -m effo_domains
python -m pytest -q -m effo_reasoning
python -m pytest -q -m effo_epistemology
python -m pytest -q -m effo_integration
```

The remaining groups are `effo_validation` and `effo_crosscutting`. A selected group is **not** full acceptance. Release validation still collects and executes the entire suite, with strict JUnit-to-collection verification and independent OWL/HermiT checks. Group membership is a maintenance convenience, not an ontology class or domain restriction.

For conservative bounded xdist benchmarking, the Foundation workflow defaults to two workers; manual runs may select 2, 4, 6 or 8 workers when runner resources permit. Locally set `EFFO_PYTEST_WORKERS=4` before running `scripts/run_strict_validation.py` if benchmarking four workers. Measure elapsed time and memory before changing the default.

Run `python -m scripts.test_suite_inventory` for a read-only inventory of functional test groups and potential duplicate implementations. Retired pytest output reports are recorded, with restoration hashes, in `docs/validation/archive/retired-pytest-reports-2026-12-14.json`. Unseen-paper understanding and scientific generality still require independently selected, adjudicated evaluation.

Passing tests demonstrate the **specified properties of the tested configurations**. They do not establish that every combination is consistent, that all scientific claims are true, or that EFFO is production-complete.

## Repository structure

| Location | Purpose |
| :--- | :--- |
| [`ontology/`](ontology/) | Authoritative OWL/Turtle semantics and optional profiles |
| [`constraints/`](constraints/) | SHACL validation shapes and opt-in review profiles |
| [`mappings/`](mappings/) | Optional RDFS alignments between EFFO model terms |
| [`registry/`](registry/) | Machine-readable semantics and governance registries |
| [`tests/`](tests/) | Fixtures, expected inferences and adversarial regression tests |
| [`scripts/`](scripts/) | Module discovery, validation and candidate packaging tools |
| [`tools/owl-validation/`](tools/owl-validation/) | Java OWL validation and HermiT integration |
| [`docs/specifications/`](docs/specifications/) · [`docs/validation/`](docs/validation/) | **Machine-readable** requirements, locks and test contracts (not academic documentation) |

Academic source books, downloaded research papers and populated knowledge graphs are **not bundled** in this repository. Application-specific assertions and bibliographies belong in separately attributed datasets and projects.

## Development status and licence

EFFO is in **alpha development**. Some domains are intentionally partial, and validation is limited to its recorded competency scope. Stable release certification, universal model coverage and independent validation of arbitrary research claims are not implied.

Contributions to reusable semantics, new-domain competency questions, interoperability mappings and validation tests are welcome. EFFO is released under the [MIT Licence](LICENSE).
