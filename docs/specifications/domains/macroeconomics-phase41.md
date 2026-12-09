# EFFO Phase 4.1 — Macroeconomic foundations and national accounting

## Scope and sources

This module expresses the **statistical measurement framework**, not a macroeconomic theory of behaviour. Sources:

- United Nations et al., *System of National Accounts 2025*, chapters 3–5, 7–15, 18–19; see especially chapter 4 for stocks, flows, accounting rules and chapter 5 for institutional sectors and residence. The supplied combined PDF is marked **“For Statistical Commission endorsement”**, with placeholder editorial references: treat this as the supplied edition of the standard and do not claim it is a final corrected publication.
- Office for National Statistics, *An introduction to the UK National Accounts*, 30 October 2026, Blue Book 2026, sections 2, 4–9 and 12–13. This explicitly states that UK accounts still follow ESA 2010; it is **not** evidence that the UK already implements every 2025 SNA revision.
- Romer (2019), *Advanced Macroeconomics*, introduction and chapter 10; Carlin and Soskice (2015), *Macroeconomics: Institutions, Instability, and the Financial System*; Galí (2015), *Monetary Policy, Inflation, and the Business Cycle* — theoretical motivations and contrasts, **not authorities on SNA accounting classification**.

## Competency questions

1. Which framework/edition, country/territory, sector, date and valuation basis defines an aggregate?
2. Is a recorded value an observed estimate, an imputation or a synthetic fixture?
3. Does a financial claim describe a stock at an instant, a transaction flow during a period or a holding gain/revaluation?
4. Does a national account's sector classification use the same standard edition as the account?
5. Is a macroeconomic relation a definitional identity, a statistically reconciled estimate or a model-dependent behavioural law?
6. Can SNA 2025 classifications be mapped explicitly to the ESA 2010-based UK Blue Book 2026 without asserting identity of the frameworks?

## Economic and epistemic boundaries

- `InstitutionalAccountingUnit` refers to actual/statistical units. It is **not** `ModelAgentRepresentation` or a representative household assumption.
- `GrossDomesticProduct`, `GrossNationalIncome` and `NetDomesticProduct` denote statistical aggregates in declared measurement settings. They are **not synonymous**.
- `CapitalAccount` and `FinancialAccount` have conceptually matching net lending/borrowing. ONS section 9 states published estimates may differ because of statistical adjustments. Never make absence of discrepancies an OWL axiom.
- `NationalAccountingFlow` and `NationalAccountingStock` are distinct analytical roles. Stock values are measured at an instant, flows over a period; they must not be used interchangeably.
- Price valuation at basic/producer/purchaser prices and nominal/chained-volume estimates must be explicitly identified. Chained-volume component additivity is **not guaranteed** in general.
- A recorded `AccountingIdentityAssessment` with `checked-arithmetically` is merely a **claim about a reported check**; this module does not independently compute the equation. Mathematical assessment is not empirical verification of data provenance.
- SNA 2025 has new treatments for assets such as data, some crypto assets, natural-resource depletion, and revised financial instrument disclosure; those are **not silently retrofitted** to the UK Blue Book 2026 ESA 2010 accounts.

## Next increments

National production/expenditure/income accounting identities with machine-checkable numeric arithmetic; financial balance-sheet reconciliation, other flows, macroeconomic model structures and monetary blocks are planned separately. Phase 4.1 lays the controlled common vocabulary, not a comprehensive implementation of 2025 SNA.
