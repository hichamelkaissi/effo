# Phase 3.1 — specialised-domain architecture and requirements

Status: **design candidate**, 9 December 2026. Built against the supplied Phase 2 integrated-core alpha repository. No production OWL is changed and no domain requirement has been certified. Stable release remains blocked independently.

## Architecture rules

1. Every specialised module imports only the shared integrated core and other earlier domain modules needed for its semantics. No foundation or core module imports a specialist module.
2. The shared core owns economic actor, role, instrument, measurement and epistemic distinctions. Domain modules must not redefine their canonical identity.
3. The module identity, version IRI, namespace resolution and dependency lock must be approved before creating production module imports. Paths in the manifest are **proposals**, not existing files.
4. Mathematical models, parameter estimates, accounting classifications and legal/regulatory claims are qualified by assumptions, context, provenance and applicability; no unrestricted universal assertions from a single model.
5. Historical observations, forecasts, hypothetical results, institutional rules and claims by authors remain separate from facts about the world.
6. Each domain needs positive, adversarial, entailment, non-entailment, competency and unchanged-Phase-2 regression evidence. Semantic conservativity is not presumed.
7. No LLM-generated extracted knowledge automatically enters EFFO canonical vocabulary. The ontology remains standalone; knowledge-graph population and OmniFin training are separate.

## Proposed dependency order

| Identifier | Specialist domain | Specialist prerequisites | Requirements | Competency questions |
|---|---|---|---:|---:|
| DOM-01 | Microeconomics | Core only | 3 | 2 |
| DOM-02 | Game theory and strategic interaction | microeconomics | 3 | 2 |
| DOM-03 | Macroeconomics | microeconomics | 3 | 2 |
| DOM-04 | Accounting and financial reporting | Core only | 3 | 2 |
| DOM-05 | Econometrics and statistical inference | microeconomics | 3 | 2 |
| DOM-06 | Money and monetary economics | macroeconomics | 3 | 2 |
| DOM-07 | Banking and intermediation | accounting, monetary-economics | 3 | 2 |
| DOM-08 | Asset pricing and investments | microeconomics, econometrics | 3 | 2 |
| DOM-09 | Corporate finance | accounting, asset-pricing | 3 | 2 |
| DOM-10 | Public economics and fiscal policy | microeconomics, macroeconomics | 3 | 2 |
| DOM-11 | Financial networks | banking, game-theory | 3 | 2 |
| DOM-12 | Systemic risk and financial contagion | financial-networks, macroeconomics | 3 | 2 |

Dependencies are architectural design proposals, not external standards endorsements. Acyclicity is checked in the accompanying manifest.

## Suggested implementation waves

**Wave A — foundational specialist semantics:** microeconomics, accounting, econometrics and game theory. These enable choice, reporting, measurement and strategic models without constructing a circular dependency.

**Wave B — intermediate disciplines:** macroeconomics, asset pricing, monetary economics, corporate finance and public economics.

**Wave C — institutional and systemic disciplines:** banking, financial networks and systemic risk.

The order is topological, not a ranking of academic importance. Banking depends on accounting and monetary economics; financial networks depends on banking and strategic interaction; systemic risk depends on financial networks and macroeconomics.

## Primary-source work before OWL implementation

Reference identification and direct verification are **not completed** in this package. Before accepting any module, prepare a source ledger with bibliographic identifiers, exact edition, inspected sections, claims supported, and licensing. Candidate literature categories include microeconomic theory; macroeconomic theory; graduate econometrics; financial accounting principles and primary reporting standards; monetary economics and central-banking documentation; financial economics and asset pricing; bank regulation and financial-network modelling. The existing `docs/references/` is a starting point, not blanket support for all new domain semantics.

## Phase 3.1 acceptance boundaries

Phase 3.1 is a *design* milestone when its module boundaries, dependencies, competency questions and source-acquisition plan have been reviewed. It is not a working specialised ontology, and no new OWL/SHACL/test pass counts are claimed here. The Phase 2 record's `release_ready: false` must be preserved.

## Proposed next implementation milestone

**Phase 3.2a — Microeconomics ontology design and executable acceptance contract.** Define identities for agent choices, allocation, preference relations, feasibility sets and equilibrium definitions. Review against the shared-core decision and activity distinctions; inspect graduate primary texts; then add a versioned module and bounded positive/adversarial tests. Accounting could be developed in parallel under separate module ownership, provided no shared-core changes are made without review.
