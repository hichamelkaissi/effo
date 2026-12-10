# EFFO accounting phase 2: accrual timing and framework-qualified measurement

## Scope and reusable competency questions

This is a source-led *ontology extension*, not a ledger of actual transactions and not an IFRS conformance implementation. It reuses `AccountingRecognitionRecord`, `AccountingFramework`, `MeasurementBasis`, `MonetaryMeasurement`, `TemporalContext` and `SourceVersion` from the published EFFO foundation.

1. Which accounting period receives a recognition decision, and which different period (if known) contains the cash flow?
2. Which framework and source justify a reported period allocation? Is the linked recognition record from a compatible framework?
3. What measurement was assessed for a given reporting period, under which framework, and using which recorded source?
4. Can a measurement remain uncertain even when it has been correctly attributed to a named framework? Yes. The ontology does not infer that its amount reflects economic value.
5. Can a framework introduce a novel recognition/measurement method without extending EFFO? Yes: use existing `AccountingFramework`, `MeasurementBasis` and supporting application records.
6. Can an entity report a monetary amount without establishing the existence or economic ownership of the reported asset? Yes; the assertion/assessment and the economic subject remain separate.

## Distinctions

- `AccountingPeriodAllocation` is an *information record* that attributes reporting or recognition to a period. It is not a cash payment, nor is a matched cash period mandatory.
- `AccountingMeasurementAssessment` is an *information record* about a monetary measurement. It is not a second `MonetaryMeasurement` class and does not assign intrinsic value.
- A linked `AccountingRecognitionRecord` must not explicitly specify a different framework from its linked allocation or assessment. This limited consistency rule does not say the accounting treatment complies with any standard.
- Existing statement lines may remain narrative or unmeasured; this module imposes no new universal constraint on the historical accounting data shapes.
- Source provenance is required for these NEW assessment records; credible/authentic publication does not automatically warrant the economic assertion.

## References consulted

- Geoffrey Whittington, *The Elements of Accounting: An Introduction* (Cambridge University Press, first published 1992), chapters 1–5: statements, double entry, revenues/expenses, accruals, prepayments and depreciation.
- Jerry J. Weygandt, Paul D. Kimmel and Donald E. Kieso, *Financial Accounting: IFRS Edition*, 3rd ed. (Wiley, 2015), chapters 2–4: recording, adjusting accounts, accounting cycle.
- Barry Elliott and Jamie Elliott, *Financial Accounting and Reporting*, 19th ed. (Pearson, 2019), chapters 1–3, 7, 9–11: cash/accrual accounting, presentation, conceptual framework, measurement and revenue.
- Alan Melville, *International Financial Reporting: A Practical Guide*, 8th ed. (Pearson, published 2022), chapters 2–4: IFRS conceptual framework, presentation and accounting estimates.
- IFRS Foundation, *Conceptual Framework for Financial Reporting*, 2018 revision, chapters 5–6 (recognition and measurement), https://www.ifrs.org/issued-standards/list-of-standards/conceptual-framework/.
- IFRS Foundation, IFRS 18 *Presentation and Disclosure in Financial Statements*, annual periods beginning on or after 1 January 2027 (earlier permitted), https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/.
- Stephen H. Penman, *Financial Statement Analysis and Security Valuation*, 4th ed., for the distinction between accounting measurements, analytical valuation estimates and market prices. Used as cross-domain conceptual motivation, not as IFRS authority.

These are bounded source references, not claims that the entire textbooks were encoded. IFRS 18's mandatory subtotals and format rules are NOT imposed on this generic module; eventual implementation should use separate effective-date-scoped optional validation profiles.

## Compatibility and validation

The ontology imports the previously released accounting ledger module, not macroeconomics. A new 42-document import-only aggregation profile imports the previously locked 40-document aggregation together with the new ontology. Historical modules and locks remain byte-identical. The new release lock is in `docs/validation/accounting-phase2-profile-lock.json`; conformance requires Python/SHACL and OWL/HermiT in CI. Local fallback checks are not evidence of real pySHACL conformance.
