# IEF3: External accounts, positions and valuation

## Scope and principle

This module introduces a small reusable vocabulary for **descriptions** of external-account statements, account components, balances, position snapshots, position changes and conditional reconciliation records. It is an OWL ontology extension, **not** a populated knowledge graph. It imports IEF1 and leaves IEF2, national accounts, accounting and monetary modules unchanged. Subsequent applications may compose them with explicit correspondences; there is no blanket `owl:equivalentClass` mapping.

## Grounding in provided references

- Schmitt-Grohe, Uribe and Woodford, *International Macroeconomics* (uploaded 2016 text), ch. 1 sections 1.1, 1.5 and 1.6: double-entry presentation, current account and net international investment position (NIIP), exchange-rate and asset-price valuation changes. The text explicitly distinguishes **stock** NIIP from **flow** CA and gives a simplified `change in NIIP = CA + valuation changes` example. The simplified classroom identity **must not be globally asserted** as equivalent to every versioned BPM/SNA compilation, including changes in volume, coverage, statistical discrepancies and capital transfers.
- Krugman, Obstfeld and Melitz, *International Economics: Theory and Policy*, ch. 13 and ch. 20: national-income and balance-of-payments presentations; financial integration. Historical textbook presentations are not automatically up-to-date accounting standards.
- Madura, *International Financial Management*, ch. 2: international flow of funds; financial-account distinctions and international financial flows.
- Obstfeld and Rogoff, *Foundations of International Macroeconomics*, ch. 1 and ch. 5: intertemporal external borrowing and international asset-market modelling; conditional theory is separate from accounting records.
- Feenstra, *Advanced International Trade*, ch. 4 and appendices: why recorded gross trade, value added, sourcing and production structure differ; do not infer a gross-trade figure from a production-network relation.
- Reinhart and Rogoff, *This Time Is Different*: historical crisis/debt evidence; never automatically identify an observed accounting imbalance as sovereign insolvency or predict crisis.

The methodological principles from Nagel's *Knowledge* and Godfrey-Smith's *Theory and Reality* require separating an assertion, its source, its justification, a mathematical identity under a specified formalism, and empirical truth. Dataset examples are deliberately synthetic.

## Competency and negative questions

1. Can a source-qualified component be linked to an account statement without asserting a realised payment or cross-border transaction?
2. Can a position snapshot be classified as an IEF1 external position while remaining distinct from a flow?
3. Can valuation changes be described separately from transactions and from stock positions?
4. Can a recorded opening/closing position be compared with declared net transactions, valuation and other changes **only** under a nominated convention and aligned scope, interval and unit?
5. Will a missing other-changes term **prevent** numeric acceptance, rather than silently assuming zero?
6. Can the same algebraic pattern be reused in a nonfinancial inventory or capacity application through explicit context-specific mapping, without declaring that application to be international economics?
7. Are contradictory, missing, non-decimal or duplicate amounts rejected by a read-only assessment rather than silently resolved?

## Arithmetic evaluation contract

The optional Python assessment supports just one explicit named signed example convention:

`closing = opening + transactions + valuation + other_changes`.

All five supplied amounts must be `xsd:decimal`; no omitted term is assumed to be zero. Each record must declare its opening and closing snapshots, period, scope, source, framework, context and common unit. Numeric equality is **only** a reported internal reconciliation conditional on these provided references, not evidence of actual residence classifications, compatible underlying observations, accounting correctness or scientific truth. Measurement compatibility and the chosen equation's applicability require independent checking. The output distinguishes `balanced`, `discrepancy` and `not_evaluable`.

No alternative, source-specific current-account / financial-account sign convention is silently selected. No real-world results, economic causal relationships, equilibrium properties, net lending quantities or crisis diagnoses are inferred. This makes the concepts reusable beyond international finance without collapsing theory, observation, and metadata.

## Acceptance

`python -m pytest -q tests/domains/international_economics_finance/test_ief1_international_relations.py tests/domains/international_economics_finance/test_ief2_trade_production.py tests/domains/international_economics_finance/test_ief3_external_accounts.py`

`python -m scripts.ief3_competency --strict --output validation-results/ief3-competency.json`

The workflow additionally runs pySHACL against a complete illustrative record. A separate independent OWL 2 DL/HermiT import-coherence run and real-paper benchmark remain necessary; the local RDFS subset and the sample numeric calculations do **not** establish them.
