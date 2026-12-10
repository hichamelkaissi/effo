# Accounting Phase 5: opt-in integrity and reconciliation

This domain defines a **reconciliation assessment**, not a real company's reconciled accounts. It reuses EFFO's `AccountingJournalEntry`, `AccountingPosting`, `AccountingLedgerAccount`, `AccountingFinancialStatement`, `AccountingFramework`, `QuantityValue`, `TemporalContext` and `SourceVersion`.

## Competency questions

1. Which reported and independently calculated accounting quantities were compared, under which framework and period?
2. What statement, account and versioned evidence support the existence of the reconciliation record?
3. Does a particular **opted-in conventional double-entry profile** reject invalid directions, missing numeric amounts or mixed currencies?
4. Does an **opted-in exact-equality comparison** detect different reported and calculated monetary values?
5. Can an unfamiliar chart of accounts or accounting convention be represented with the *general* ontology? Yes, there is no closed global account-code enumeration or debit/credit rule.

## Scope and epistemic safeguards

The default SHACL validates source and framework identity, not numerical equality or the correctness of reported amounts. The optional profile is an example of conventional single-currency double-entry accounting; it is not universally applicable. Positive amounts, debit/credit directions, same currency and matching totals are application assumptions, not OWL axioms. Neither balanced journals nor matching statements demonstrate that the underlying events occurred or that figures comply with IFRS.

The validation benchmark is not an IFRS-compliance certification or an alternative to an accounting audit. Foreign exchange, rounding, adjustments, offsets, materiality, and framework-specific statement identities require additional *versioned and explicitly selected* profiles.

## References

- Geoffrey Whittington, *The Elements of Accounting*, chapters 2–5 (logical relationships, double entry, accruals).
- Weygandt, Kimmel and Kieso, *Financial Accounting: IFRS Edition* (3rd ed.), chapters 2–4.
- Barry and Jamie Elliott, *Financial Accounting and Reporting* (19th ed.), chapters 1–3.

Original 46-document import lock unchanged. Current release uses 48-document aggregate. Historical architecture lock protects the 40-module baseline. No individual transactions or external standard texts are packaged in this ontology.
