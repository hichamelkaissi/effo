# EFFO specialist-domain expansion: scope-locked roadmap

This document records the fourteen agreed workstreams in development priority order. **Scope-locked** means they are committed to the programme, not that the ontology contains a closed list of permissible economic theories, instruments or domains. New workstreams may be proposed via a versioned governance revision. The canonical machine-readable list is `registry/governance/locked-specialised-domain-roadmap.json`.

| Priority | Domain | Intended coverage |
|---|---|---|
| 1 | Accounting and financial reporting | Assets, liabilities, equity, income, expenses, double-entry records, financial statements, recognition, measurement |
| 2 | Corporate finance | Capital structure, firm valuation, financing decisions, investment and distribution policy |
| 3 | Banking and financial intermediation | Deposits, lending, bank balance sheets, liquidity, maturity transformation, interbank exposures |
| 4 | Financial instruments and markets | Debt, equity, securities, issuance, ownership, trading and settlement |
| 5 | Fixed income and credit | Bonds, interest rates, term structures, credit risk, default and recovery |
| 6 | Derivatives | Forwards, futures, options, swaps, underlyings, contractual terms and contingent payoffs |
| 7 | Asset pricing and portfolio theory | Returns, risk premia, arbitrage, diversification and portfolio choice |
| 8 | Risk management | Market, credit, liquidity, operational and systemic risk |
| 9 | Market microstructure | Orders, quotes, execution, price formation, exchanges and clearing |
| 10 | Financial institutions and regulation | Institutional roles, regulatory capital, supervision and jurisdiction-scoped requirements |
| 11 | Insurance and pensions | Insurance contracts, premiums, claims, reserves and pension obligations |
| 12 | Payments and financial infrastructure | Payment obligations, payment systems, settlement, collateral and clearing |
| 13 | International finance | Exchange rates, international capital flows, sovereign debt and balance of payments |
| 14 | Public economics and fiscal policy | Taxation, public expenditure, government debt and fiscal institutions |

## Invariants for all fourteen workstreams

- Prefer existing EFFO foundational concepts; create a term only if it enables a distinct competency question, inference or validation.
- An ontology declares economic structures and distinctions, not a dataset of transactions, products, model instances, publications or firm accounts.
- No permanent catalogue of all financial contracts, research models, equations, parameter names or accounting standards.
- Distinguish economic assets/obligations from recognition and valuation under a specified accounting framework, reporting entity, period and measurement basis.
- Keep attribution/authenticity distinct from warranted inference, institutional reliance and empirical truth.
- Preserve historical OWL IRIs, existing import locks and explicit opt-in benchmark constraints.
- Evaluate FIBO, IFRS and XBRL for interoperability with versioned mappings, never by unverified equivalence assertions. This roadmap does not claim that such mappings are already validated.
- Each incremental domain may have multiple modules or reuse an older module; one workstream does not mandate one OWL file.

## Current implementation boundary

Accounting's first module supplies reusable ledger, posting, journal and reporting-presentation semantics. It intentionally builds upon existing `AccountingFramework`, `AccountingRecognitionRecord`, `MonetaryMeasurement`, `QuantityValue` and `SourceVersion` terms rather than redefining them. IFRS/GAAP account mappings and transaction datasets are outside this patch. The other thirteen workstreams remain future scope, not falsely labelled implemented.

Implementation integration: accounting imports economic-financial core directly; `ontology/profiles/effo-current-domain-closure.ttl` aggregates unrelated domains only for complete local reasoning.

Future independent domains should import only their actual semantic dependencies (typically core). Each subsequent release can introduce a **new versioned aggregation ontology** importing the preceding aggregation root and the newly introduced domain; historical aggregation files and profile locks must remain byte-for-byte frozen. The aggregate is a validation/distribution entry point, not an ontological claim that one domain depends on another.
