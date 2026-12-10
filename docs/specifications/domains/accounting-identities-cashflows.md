# Accounting Phase 6: statement identities and cash-flow relationships

## Scope

This module adds `AccountingStatementIdentityAssessment`, `AccountingIdentityTerm`, and
`AccountingStockFlowBridge`, three **information-record classes** that reuse the
Phase 1-5 vocabulary. They are not physical transactions, universal accounting
truths, an IFRS-compliance engine or a completed financial report. No existing
ontology terms are amended.

An identity assessment associates a reported total with a set of signed terms.
For example, under a specifically chosen accounting convention, assets may be
compared against liabilities plus equity. The expression is a *reported or
assessed identity*, not an unconditional inference about economic holdings.

A stock-flow bridge relates an opening balance, closing balance, signed net
period flow, and any separately reported adjustments. In the cash and cash-
equivalent setting, exchange-rate effects may need to be reported separately
from cash flows. This module does not identify those adjustments automatically.

## Competency questions

1. What reporting framework, period and versioned source support the proposed identity?
2. Which signed components, measurement units and reported totals were compared?
3. Can an opt-in decimal arithmetic check distinguish balanced from unbalanced accounts?
4. What reported opening and closing cash amounts are linked by the net cash flow and disclosed adjustments?
5. Can a currency mismatch or arithmetic difference fail the selected profile without making the same graph invalid under generic EFFO semantics?
6. Does equation balance imply economic truth, reliable valuation, occurrence of transactions or IFRS compliance? **No.**
7. Can novel account captions, future standard amendments and new statement identities be represented without changing the ontology? **Yes.**

## Design decisions

- General SHACL shapes require identifiable source, framework, period and quantity records.
- Optional exact-arithmetic shapes require xsd:decimal monetary quantities with an identical unit, explicit +1/-1 coefficients for identity components and exact equality.
- No global OWL axiom requires assets = liabilities + equity. This and other identities are convention-qualified rules, not statements about all economic states.
- Bridge amounts are **signed**. Net flow and non-cash adjustments are distinct fields; adjustment values can be negative. A change in reported monetary units requires a separate conversion approach and cannot be inferred from the ontology.
- Period compatibility is checked against the associated reported statement; opening-balance dates and other multi-period semantics remain future optional profiles.
- An arithmetic reconciliation can pass even when the supporting report is fictional, fraudulent, mistaken or incomplete. Economic truth remains independently adjudicated.
- A single currency and exact decimal precision are only benchmark assumptions. Rounding tolerance, materiality, alternative sign conventions, multi-currency conversion and detailed IAS 7 classification are not implemented here.

## Source boundaries

Whittington chapters 2-6 motivate double entry and statement structure.
Elliott and Elliott chapters 3 and 5, and Melville chapter 16, motivate
statement identities and cash-flow presentation. Penman chapter 2 motivates
separating accounting statements from financial analysis and valuation.
The IAS 7 distinction between foreign-exchange effects and operating,
investing and financing flows informs the synthetic example; this module does
not reproduce IAS 7 or claim complete IFRS conformity.

Official reference: https://www.ifrs.org/issued-standards/list-of-standards/ias-7-statement-of-cash-flows/

## Acceptance

- Extends the 48-document Phase 5 closure to a proposed 50-document Phase 6 closure.
- A compact new delta lock references the immutable previous 48-document lock.
- No old OWL document, closure, architecture lock, README or workflow is modified.
- Unit tests cover positive and negative arithmetic cases, framework/period mismatch,
  optional-profile isolation, and real pySHACL when installed.
- Full project regression and HermiT acceptance must occur on GitHub CI **before**
  this package is treated as an accepted release.
