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

**EFFO** is a modular **OWL 2 DL foundational ontology for economics and finance**, built to connect formal economic structure with disciplined reasoning about scientific knowledge. It represents agents, institutions, rights, transactions, markets, models, assumptions, evidence and claims using machine-interpretable semantics—without collapsing theory into observation or inference into fact.

EFFO is designed for problems that do not fit neatly inside one discipline. Its foundational vocabulary, independently selectable domain modules and epistemic extensions provide a coherent basis for **symbolic reasoning across established and unfamiliar theories**, including the representation of hypotheses and research claims from new sources. The same semantics can underpin **attributed, context-aware knowledge graphs**.

## What EFFO brings together

| Capability | What it enables |
| :--- | :--- |
| **Foundational semantic architecture** | Shared distinctions for entities, events, roles, relationships, time, value, measurements, actions and information content. |
| **Broad economics and finance coverage** | Independently composable modules spanning economic theory, financial institutions and markets, banking, regulation, risk, accounting, networks and beyond. |
| **Epistemic reasoning by design** | Explicit representation of propositions, sources, evidence, model assumptions, competing interpretations, defeaters and qualified assessments. |
| **Context-aware transfer** | Distinguish results established under one model or context from conclusions warranted in another; make transfer assumptions and bridge arguments explicit. |
| **Guarded generalisation and structural reasoning** | Represent structural correspondences, candidate explanations and conditional inferences without promoting resemblance or correlation into established causality. |
| **Open-world discipline** | Preserve unknowns, alternatives and incompleteness; absent evidence does not automatically imply falsehood. |
| **Knowledge-graph interoperability** | Modular RDF/OWL vocabularies, opt-in semantic profiles and qualified export structures for application-built knowledge graphs. |
| **Executable competency contracts** | Positive, adversarial and integration tests using RDF, SHACL, Python and OWL/HermiT to check specified entailments and safeguards. |

**The defining principle:** a claim may be precisely represented without being endorsed; a model may be valid under its assumptions without describing reality; and a conclusion may be inferable without yet being justified for a new context. EFFO makes those differences usable in formal knowledge representation.

## Architecture: semantics, evidence and reasoning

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

The **upper layer is EFFO itself**: reusable foundations, economic and financial semantics, and opt-in epistemic extensions. The **lower layer is an illustrative downstream workflow**: external systems extract or curate attributed claims from papers, reports or disclosures, examine evidence and assumptions, populate knowledge graphs, and apply validation or reasoning. EFFO supplies the formal vocabulary and reasoning contracts; it does not claim to be a document parser, an oracle of scientific truth or a pre-populated universal graph.

## Ontology coverage

### Foundations and economic-financial core

| Layer | Modules |
| :--- | :--- |
| **Foundational ontology** | [Entity](ontology/foundations/entity.ttl) · [Relation](ontology/foundations/relation.ttl) · [Epistemology](ontology/foundations/epistemology.ttl) · [Context](ontology/foundations/context.ttl) |
| **Economic and financial core** | [Agents](ontology/core/agents.ttl) · [Resources](ontology/core/resources.ttl) · [Rights and obligations](ontology/core/rights-obligations.ttl) · [Value and money](ontology/core/value-money.ttl) · [Activities](ontology/core/activities.ttl) · [Financial instruments](ontology/core/financial-instruments.ttl) · [Measurement](ontology/core/measurement.ttl) · [Decisions](ontology/core/decisions.ttl) |

Use the [foundation entry point](ontology/effo.ttl) or the [integrated economic-financial core](ontology/core/economic-financial-core.ttl). Specialist domains are opt-in: applications select the import closures they need, rather than loading every discipline by default.

### Specialist domains

EFFO's domain architecture currently spans **28 specialist areas**. These are evolving semantic modules with specific competency coverage, not a claim that any entire discipline has been exhaustively axiomatized.

| Area | Representative ontology modules | Scope |
| :--- | :--- | :--- |
| **Microeconomics** | [microeconomics consumer](ontology/domains/microeconomics/microeconomics-consumer.ttl) · [microeconomics general equilibrium](ontology/domains/microeconomics/microeconomics-general-equilibrium.ttl) | Consumer and production theory, uncertainty, welfare and equilibrium |
| **Game theory** | [game theory](ontology/domains/game-theory/game-theory.ttl) · [game information structures](ontology/domains/game-theory/game-information-structures.ttl) | Strategic interaction, information, signalling, equilibrium refinements and global games |
| **Macroeconomics** | [macroeconomic models](ontology/domains/macroeconomics/macroeconomic-models.ttl) · [national accounts foundations](ontology/domains/macroeconomics/national-accounts-foundations.ttl) | Growth, macroeconomic models, national accounts and model evolution |
| **Accounting** | [accounting identities cashflows](ontology/domains/accounting/accounting-identities-cashflows.ttl) · [accounting digital interoperability](ontology/domains/accounting/accounting-digital-interoperability.ttl) | Recognition, reporting, reconciliation, cashflows and digital interoperability |
| **Banking** | [banking intermediation](ontology/domains/banking/banking-intermediation.ttl) · [banking balance sheet liquidity](ontology/domains/banking/banking-balance-sheet-liquidity.ttl) | Intermediation, funding, balance sheets, liquidity and institutional oversight |
| **Monetary economics** | [monetary arrangements](ontology/domains/monetary-economics/monetary-arrangements.ttl) · [central bank operations](ontology/domains/monetary-economics/central-bank-operations.ttl) | Money creation, monetary arrangements, central banking and liquidity support |
| **Public economics** | [collective provision assessments](ontology/domains/public-economics/collective-provision-assessments.ttl) · [expenditure distribution assessments](ontology/domains/public-economics/expenditure-distribution-assessments.ttl) | Tax incidence, collective provision, redistribution and fiscal assessments |
| **International economics and finance** | [external accounts positions valuation](ontology/domains/international-economics-finance/external-accounts-positions-valuation.ttl) · [international crises integration](ontology/domains/international-economics-finance/international-crises-integration.ttl) | Trade, external accounts, exchange rates, capital flows and crises |
| **Financial institutions and regulation** | [institutional functions](ontology/domains/financial-institutions-regulation/institutional-functions.ttl) · [institutional information exchange](ontology/domains/financial-institutions-regulation/institutional-information-exchange.ttl) | Institutional functions, regulation, intermediation and information exchange |
| **Financial instruments and markets** | [instrument issuance](ontology/domains/financial-instruments-markets/instrument-issuance.ttl) · [clearing settlement](ontology/domains/financial-instruments-markets/clearing-settlement.ttl) | Issuance, trading, market information, clearing and settlement |
| **Financial networks** | [financial network topology](ontology/domains/financial-networks/financial-network-topology.ttl) · [financial network clearing](ontology/domains/financial-networks/financial-network-clearing.ttl) | Network exposures, topology, clearing and strategic repayment |
| **Financial support** | [contingent financial support](ontology/domains/financial-support/contingent-financial-support.ttl) | Contingent support and commitment structures |
| **Asset pricing** | [asset pricing payoffs](ontology/domains/asset-pricing/asset-pricing-payoffs.ttl) · [asset pricing portfolio](ontology/domains/asset-pricing/asset-pricing-portfolio.ttl) | Payoffs, portfolios, pricing mechanisms and intertemporal claims |
| **Corporate finance** | [corporate finance allocation](ontology/domains/corporate-finance/corporate-finance-allocation.ttl) · [corporate finance governance](ontology/domains/corporate-finance/corporate-finance-governance.ttl) | Capital allocation, corporate claims, valuation scenarios and governance |
| **Derivatives** | [options contingent rights](ontology/domains/derivatives/options-contingent-rights.ttl) · [swaps multiperiod performance](ontology/domains/derivatives/swaps-multiperiod-performance.ttl) | Options, forwards, futures, swaps and contingent obligations |
| **Fixed income and credit** | [debt cash flow obligations](ontology/domains/fixed-income-credit/debt-cash-flow-obligations.ttl) · [interest rate term structures](ontology/domains/fixed-income-credit/interest-rate-term-structures.ttl) | Debt cash flows, term structures and obligation-performance assessments |
| **Market microstructure** | [market mechanisms](ontology/domains/market-microstructure/market-mechanisms.ttl) · [execution liquidity](ontology/domains/market-microstructure/execution-liquidity.ttl) | Trading interests, execution, market mechanisms and liquidity |
| **Risk management** | [risk measurement](ontology/domains/risk-management/risk-measurement.ttl) · [stress analysis](ontology/domains/risk-management/stress-analysis.ttl) | Risk measurement, aggregation, stress analysis and situations |
| **Statistics and econometrics** | [statistical inference](ontology/domains/statistics/statistical-inference.ttl) · [causal identification](ontology/domains/statistics/causal-identification.ttl) | Estimation, inference, evaluation and causal identification |
| **Machine learning** | [learning tasks](ontology/domains/machine-learning/learning-tasks.ttl) · [model explanations](ontology/domains/machine-learning/model-explanations.ttl) | Learning tasks, sequential decisions and model explanation |
| **Actuarial finance and insurance** | [foundations](ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-foundations.ttl) · [reinsurance and risk-sharing](ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-reinsurance-risk-sharing.ttl) | Risk pooling, contingencies, valuation, claims and insurance governance |
| **Behavioural economics** | [foundations](ontology/domains/behavioural-economics/behavioural-economics-foundations.ttl) · [cognition and beliefs](ontology/domains/behavioural-economics/behavioural-economics-cognition-beliefs.ttl) | Behaviour, beliefs, learning, intertemporal and social choice |
| **Development economics** | [foundations](ontology/domains/development-economics/development-economics-foundations.ttl) · [poverty and inequality](ontology/domains/development-economics/development-economics-poverty-inequality.ttl) | Development mechanisms, institutions, inclusion, migration and evaluation |
| **Financial mathematics** | [foundations](ontology/domains/financial-mathematics/financial-mathematics-foundations.ttl) · [arbitrage and pricing](ontology/domains/financial-mathematics/financial-mathematics-arbitrage-martingales-pricing.ttl) | Models, stochastic structures, valuation, risk and model-dependent results |
| **Financial technology and digital finance** | [FT1–FT10 entry point](ontology/domains/financial-technology-digital-finance/financial-technology-digital-finance.ttl) · [FT10 epistemic integration](ontology/domains/financial-technology-digital-finance/financial-technology-digital-finance-epistemic-integration.ttl) | Payments, platforms, digital assets, DeFi, AI, RegTech and guarded KG reasoning |
| **Industrial organisation** | [foundations](ontology/domains/industrial-organisation/industrial-organisation-foundations.ttl) · [vertical platforms](ontology/domains/industrial-organisation/industrial-organisation-vertical-platforms.ttl) | Firm strategy, market structure, pricing, competition and platforms |
| **Institutional economics and economic history** | [foundations](ontology/domains/institutional-economics-economic-history/institutional-economic-history-foundations.ttl) · [rights and enforcement](ontology/domains/institutional-economics-economic-history/institutional-economic-history-rights-enforcement.ttl) | Institutions, economic evolution, path dependence and historical evidence |
| **Labour economics** | [foundations](ontology/domains/labour-economics/labour-economics-foundations.ttl) · [matching](ontology/domains/labour-economics/labour-economics-matching.ttl) | Labour supply, demand, matching, bargaining, human capital and inequalities |

The [offline coherence scanner](scripts/check_ontology_coherence.py) rejects duplicate class/property declarations across modules, which can otherwise create unintended intersections of RDFS domains. Shared labels are reported for review rather than treated as equivalent. Existing specialised reasoning profiles remain **opt-in selected closures**, not declarations that every specialist domain has been imported or jointly OWL-validated.

### Epistemology, generalisation and qualified knowledge graphs

The [epistemic evaluation](ontology/extensions/epistemology/epistemic-evaluation.ttl) and [epistemic guardian](ontology/extensions/epistemology/epistemic-guardian.ttl) extensions provide vocabulary for assessing claims against evidence, models, assumptions and objections. Additional modules cover [representation–referent bridges](ontology/extensions/epistemology/representation-referent-bridges.ttl), [scoped interpretations](ontology/extensions/epistemology/scoped-referent-interpretations.ttl), [guarded cross-domain generalisation](ontology/extensions/epistemology/guarded-cross-domain-generalisation.ttl), [mechanism composition](ontology/extensions/epistemology/scoped-mechanism-composition.ttl) and [conditional inference](ontology/extensions/reasoning/scoped-conditional-inference.ttl).

The [integrated epistemic profile](ontology/profiles/effo-integrated-epistemic.ttl) provides an opt-in composition. Its [SHACL constraints](constraints/extensions/epistemology/) complement, rather than replace, OWL semantics.

Crucially, EFFO can preserve:
- **Attribution:** who claimed what, from which versioned source.
- **Interpretation:** which referent, model and context a proposition concerns.
- **Inference:** which premises, mechanisms and warrants support a candidate conclusion.
- **Qualification:** what is contested, missing, conditional, revised or context-bound.
- **Transfer:** whether evidence for one setting can justify an inference elsewhere.
- **Export:** how qualified assertions enter downstream knowledge graphs without becoming unconditional real-world facts.

These distinctions allow the same ontology to accommodate rival hypotheses, changing models and structurally novel problems without hardcoding a single economic theory as universal truth.

## Get started

EFFO targets Python 3.12 in CI.

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m scripts.inspect_ontology_modules
```

Inspect the independent financial-network profile and its import closure:

```bash
python -m scripts.inspect_ontology_modules --select https://w3id.org/effo/ontology/profiles/effo-financial-networks
```

The [module inspector](scripts/inspect_ontology_modules.py) and [alpha-candidate packager](scripts/build_alpha_candidate.py) support explicit module selection and reproducible candidate assemblies. Packaging is not itself a release certificate.

For cross-domain queries, opt into the [core scope and proposition mappings](ontology/extensions/epistemology/core-scope-proposition-mappings.ttl), [transfer-review scope mapping](ontology/extensions/epistemology/transfer-review-scope-mapping.ttl), or [accounting framework mappings](ontology/extensions/epistemology/accounting-framework-query-mappings.ttl). Their shared predicates support retrieval through subproperty entailment. Continue writing specialised predicates where a data contract requires them, such as the journal-entry framework path.

## Validation and developer workflows

EFFO maintains several complementary validation boundaries: import closure and semantic integrity, RDF/SHACL instance constraints, independent OWL 2 DL reasoning, and positive and adversarial reasoning competencies.

When a graph opts into [documentary source role review](constraints/profiles/epistemology/documentary-source-role-review.ttl) or [supported transfer with asserted evidence](constraints/profiles/epistemology/supported-transfer-asserted-evidence.ttl), run these shapes on asserted data before domain or range materialisation. Include the named class hierarchy so explicitly typed subclasses can be recognised. Use `hasDocumentarySource` for a versioned document attached to a review outside the assumption-assessment role; `assessmentSource` is specific to that role. Apply the supported-transfer shapes alongside the [base epistemic validation](constraints/extensions/epistemology/epistemic-evaluation.ttl).

The optional [contextual review recorded-grounds shapes](constraints/profiles/epistemology/contextual-review-recorded-grounds.ttl) supplement the [contextual applicability profile](constraints/profiles/epistemology/contextual-applicability-review.ttl). They check self-premises and shared evidence identities on recorded warrant chains. Acceptance establishes the specified graph condition; evidential independence still requires provenance review.

```bash
python -m pip install -r requirements-ci.txt
python scripts/run_strict_validation.py
```

| CI responsibility | Workflow |
| :--- | :--- |
| Foundation, Python and OWL evidence | [Foundation validation](.github/workflows/foundation-validation.yml) |
| Independent module reasoning | [Modular competency validation](.github/workflows/modular-competency-validation.yml) |
| Symbolic reasoning and transfer | [Symbolic reasoning acceptance](.github/workflows/symbolic-reasoning-acceptance.yml) |
| Interpretation, epistemic composition and KG qualification | [Epistemic stack acceptance](.github/workflows/epistemic-stack-acceptance.yml) |
| International economic and financial competencies | [International economics acceptance](.github/workflows/international-economics-acceptance.yml) |
| Specialist domain audits | [Specialist domain audits](.github/workflows/specialist-domain-audits.yml) |

The Foundation Python/SHACL job now defaults to **four pytest-xdist workers** using `loadfile` scheduling. Override with `EFFO_PYTEST_WORKERS=2`, `6` or `8` locally, or use the Foundation workflow's manual `python_workers` input. Higher parallelism is a benchmark option, not a guarantee of faster runs: compare `validation-results/pytest-timings.json` and runner memory before raising the default further. Every worker setting retains strict test collection, JUnit reconciliation and no-skip acceptance checks.

The test infrastructure supports **functional group selection** without erasing historical competency identifiers:

```bash
python -m pytest -q -m effo_ontology
python -m pytest -q -m effo_domains
python -m pytest -q -m effo_reasoning
python -m pytest -q -m effo_epistemology
python -m pytest -q -m effo_integration
```

Additional markers include `effo_validation` and `effo_crosscutting`. These local selections **do not replace the complete acceptance suite**. The strict runner checks test collection and execution evidence; OWL/HermiT remains an independent reasoning gate.

Historical accounting closure checks have been consolidated into [one phase-aware validator](scripts/check_accounting_profiles.py), while preserving the underlying source locks:

```bash
python -m scripts.check_accounting_profiles --all
python -m pytest -q tests/domains/accounting/test_accounting_profile_unification.py
```

A read-only [test-suite inventory](scripts/test_suite_inventory.py) identifies functional groupings and candidate duplications. Generated reports belong in CI artefacts, not in the active semantic repository; archival restoration metadata is kept under [validation archives](docs/validation/archive/).

## Repository map

| Path | Purpose |
| :--- | :--- |
| [`ontology/`](ontology/) | Authoritative OWL/Turtle vocabularies, foundations, domains and optional profiles |
| [`constraints/`](constraints/) | SHACL validation and advisory review profiles |
| [`mappings/`](mappings/) | Optional cross-model alignments |
| [`registry/`](registry/) | Machine-readable semantic registries |
| [`tests/`](tests/) | Competency examples, adversarial cases and regression fixtures |
| [`scripts/`](scripts/) | Module inspection, validation and packaging utilities |
| [`tools/owl-validation/`](tools/owl-validation/) | OWL API / HermiT verification |
| [`docs/specifications/`](docs/specifications/) | Machine-readable specifications and contracts |
| [`docs/validation/`](docs/validation/) | Versioned validation locks and historical evidence |

## Development and contribution

To migrate a Turtle data graph written against EFFO commit `5681352`, run
`python -m scripts.ontology_consolidation_v1 legacy.ttl migrated.ttl`.
For a graph written against `3432c4f` after the first consolidation, add
`--from-baseline 3432c4f`. For graphs written after PR #18, use
`--from-baseline 1b7bf1e`. The migration replaces retired classes and predicates
and records types previously inferred from their domains and ranges. It preserves
the original scope of consolidated assessments as `dcterms:description`. When
multiple former predicates on a record share one replacement, RDF statement
metadata retains the original path for each value. For
records covered by an existing specialist SHACL profile, it adds
`dcterms:requires` pointing to the profile's shape. Use the same marker on
new records that should receive those checks, and enable SHACL Advanced
Features when validating them. The
[migration registry](registry/governance/ontology-consolidation-v1.json)
lists the exact mappings, relocated terms and retained specialist relations.

EFFO is an **active alpha ontology** with a broad modular foundation and a substantial suite of engineered competency checks. Its architecture is explicitly designed for extension to new economic, financial and cross-disciplinary problems. Scientific generalisation over independently selected unseen papers, exhaustive coverage of all module compositions and production-release certification are distinct evaluations—not claims inferred from passing authored tests.

Contributions that strengthen semantic coherence, epistemic expressiveness, cross-domain interoperability, computational reasoning and reproducible validation are welcome.

**Licence:** [MIT](LICENSE). 
