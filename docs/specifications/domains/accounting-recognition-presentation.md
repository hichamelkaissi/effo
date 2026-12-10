# Accounting Phase 3: recognition transitions and financial-statement relationships

## Scope

Two reusable accounting *record* classes extend the existing ledger, recognition and accrual layers. They do not declare a derecognised asset to be non-existent, or a reported subtotal to be arithmetically correct. This is an ontology, not a populated reporting knowledge graph.

- `AccountingRecognitionTransition`: source-, period- and framework-qualified change between zero, one or two `AccountingRecognitionRecord` assessments. A before-only record supports a derecognition description; an after-only record supports initial recognition; before-and-after can record revision. A historical record is preserved, not overwritten. Actual compliance with a standard depends on the selected accounting framework and its effective version.
- `AccountingStatementRelation`: identifies a parent presentation line, one or more component lines, their common financial statement and a versioned source. The components can be narrative or quantitative, and their classification is open-ended. Any arithmetic or a rule-specific subtotal must be validated in an opt-in profile.

## Competency questions

1. Which framework, reporting period and source document a change in recognition?
2. Is the prior recognition assessment preserved after later derecognition or reconsideration?
3. Can initial recognition occur without a previous record, and can derecognition be represented without inventing a succeeding positive recognition assessment?
4. Which statement lines are grouped by a statement presentation record, with identifiable source provenance?
5. Can a future reporting convention use a new line-group relationship without revising the ontology?
6. Does an economic assertion become true merely because an accounting report contains it? No.

## Literature and standards

- Geoffrey Whittington, *The Elements of Accounting: An Introduction* (first published 1992), Chapters 2-5, on accounting identity, double-entry relationships and the distinction between records and underlying economic events.
- Barry and Jamie Elliott, *Financial Accounting and Reporting*, 19th edition (2019), Chapters 3, 7 and 11, for financial-statement structure, the reporting conceptual framework and revenue recognition.
- Alan Melville, *International Financial Reporting: A Practical Guide*, 8th edition (2022), Chapters 2-4, for the conceptual framework, presentation and accounting-policy changes.
- Weygandt, Kimmel and Kieso, *Financial Accounting: IFRS Edition*, 3rd edition (2015), Chapters 1-4, for the accounting cycle, adjustments and financial statement preparation.
- IASB, *Conceptual Framework for Financial Reporting* (2018), Chapter 5 (recognition and derecognition), Chapter 7 (presentation and disclosure): https://www.ifrs.org/issued-standards/list-of-standards/conceptual-framework/
- IFRS 18 *Presentation and Disclosure in Financial Statements*, effective for annual periods from 1 January 2027 (earlier application permitted), illustrates why framework and reporting-version-specific presentation constraints must remain optional: https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/

The Conceptual Framework provides general concepts and does not override specific IFRS Standards. IFRS 18 is not imposed on earlier-period or non-IFRS reporting. No text from these copyrighted sources is reproduced.

## Invariants and validation

- No amendments to the 42 historical ontology documents or architecture lock.
- Independent accounting module imports only the Phase 2 accounting layer. The 44-document import-only aggregate imports the 42-document historical closure and the new accounting module.
- Positive and negative tests verify optional before/after recognition, consistent framework, attributable statements, narrative lines, unknown future treatments, and direct SPARQL execution.
- Future rule-specific recognition decisions, derecognition conditions and arithmetic reporting requirements should be separate opt-in, versioned profiles.
