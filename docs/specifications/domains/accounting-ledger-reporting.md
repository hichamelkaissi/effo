# Accounting ledger and reporting — initial reusable domain module

## Scope and distinction

This is a *domain ontology*, not a chart of accounts or company knowledge graph. It adds only the generic constructs needed to distinguish a journal entry, its postings, the accounts to which they relate, and period-specific financial-statement presentation. It explicitly reuses existing `AccountingFramework`, `AccountingRecognitionRecord`, `MonetaryMeasurement`, `QuantityValue`, `Context`/`TemporalContext`, and `SourceVersion`.

A journal entry is **not** the underlying event; an accounting assertion is not proof the event occurred; a reported financial statement is not the underlying enterprise or its economic value. Assets, liabilities, equity and income are framework-qualified when recognised in accounts; an economic claim or obligation is not automatically a recognised accounting item.

## Competency questions

1. Which journal entry and versioned source records a posting to a chosen ledger account?
2. Which framework qualifies the entry, and which reporting period is attributed to it?
3. Which reporting statement presents a line, with which monetary measurement and reporting source?
4. Is an accounting entry attributed to a real occurrence or is that link absent/unresolved?
5. Can a researcher add an unfamiliar account classification or a new accounting framework without editing EFFO? Yes: no global chart-of-accounts or name enumeration is imposed.
6. Can a statement line be linked to an `AccountingRecognitionRecord` independently of the economic thing purportedly recognised? Yes.

## Deliberate exclusions

- No automatic balancing check or fixed number of postings: these belong to an **opt-in**, convention- and currency-aware double-entry validation profile, not the general ontology.
- No claim to implement IFRS, UK GAAP, US GAAP or an XBRL taxonomy. Those will require separately validated, versioned interoperability layers.
- No automatic inference that a posted asset is economically owned, a revenue item is earned, a financial report is true, or a source is trustworthy.
- No assumptions that every posting is a debit or credit, every statement line has a monetary amount or maps to exactly one ledger account, or every reporting framework is equivalent. Narrative disclosure lines are permitted; numerical lines should use the existing framework-qualified monetary measurement vocabulary.

## Acceptance and provenance

- The accounting module imports EFFO economic-financial core directly, *not* any growth-model ontology. A new, axiom-free current-release aggregation profile imports both the historical Diamond head and the accounting module, giving a 40-document acyclic locally resolvable closure with all old document hashes frozen.
- SHACL checks completeness of supplied record types and source/framework/period identity; it does **not** assess economic truth, determine accounting compliance or declare the reported amount accurate.
- The synthetic fixture is a teaching and validation instance, not a repository claim about a real organisation. Negative SHACL checks use the real pySHACL engine in CI; local tests skip those checks when the pinned library is unavailable.
