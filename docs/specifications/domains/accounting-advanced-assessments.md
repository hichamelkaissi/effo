# EFFO Accounting Phase 7 — Advanced accounting assessments

## Scope

This is a **source-qualified ontology of accounting assessments**, not a set of complete IFRS accounting policies, nor a financial statement database. It extends the accepted Phase 5 domain and prepared Phase 6 accounting identities/cash-flow module. Its goal is to model how institutional sources **report** five categories of advanced accounting treatment while keeping underlying economic, legal and valuation assertions disputable.

Six information-record classes are introduced:

1. `AccountingConsolidationAssessment`: asserted group perimeter, parent/member references, reported combined quantities and explicit elimination records. A group inclusion is **not automatically proof of control**, and ownership is not inferred from reported consolidation.
2. `AccountingConsolidationElimination`: independently sourced recorded elimination or adjustment; not necessarily an intercompany transaction.
3. `AccountingLeaseAssessment`: recorded lease documentation, right-of-use asset, liability and payment schedule as distinct informational objects. The right-of-use asset and lease liability need **not** have identical carrying values.
4. `AccountingProvisionAssessment`: a source-specific reported provision or contingent item and related disclosure. It does not automatically establish a present legal or constructive obligation, probable settlement or reliable measurement.
5. `AccountingTaxAssessment`: reported tax base, carrying amount, temporary difference, tax-rate assumption and tax amount, without universal deferred-tax recognition. Tax asset/liability direction and exceptions must be separately evaluated.
6. `AccountingImpairmentAssessment`: carrying amount, value in use, fair value less costs of disposal, recoverable amount and reported impairment loss. These are *estimates or reported figures*, not verified economic value.

## Competency questions

- Which source, framework, period and statement substantiate a reported consolidation perimeter, and which companies and adjustments were included?
- Can EFFO report a group inclusion without inferring actual economic control or legal ownership?
- Can an assessed lease asset differ from the liability, without suggesting either number is intrinsically correct?
- Can provisions, contingent liabilities and unrecognised possible obligations be recorded without treating them as the same fact?
- Can a reported tax difference remain distinct from an enacted tax law or automatically valid deferred-tax liability?
- Can an impairment assessment distinguish reported assumptions from an independently warranted economic valuation?
- Can narrowly selected numeric profiles reject inconsistent figures without imposing those assumptions on all users?

## Validation boundary

The general SHACL validates source, framework and period identity, and statement alignment **only**. The optional teaching profile illustrates:

- single-currency, one-parent/one-member additive consolidation with signed elimination;
- non-negative conventional lease liability and provision estimate;
- arithmetic carrying amount less tax base for a selected example;
- simplified impairment arithmetic: recoverable=max(value-in-use,fair-value-less-disposal-costs); loss=max(0,carrying-recoverable).

These examples **are not** full IFRS compliance validators. In particular, IFRS 10 control tests, consolidation exceptions, goodwill and non-controlling interests; IFRS 16 initial and subsequent measurement; IAS 37 recognition criteria; IAS 12 deferred-tax exceptions and offsetting; and IAS 36 scoped asset/CGU assumptions and exceptions are not implemented as general rules. Do not promote the optional arithmetic to globally binding OWL axioms. Do not infer economic truth from a formally valid accounting record.

## Source scope

- IFRS Foundation: [IFRS 10](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-10-consolidated-financial-statements/)
- IFRS Foundation: [IFRS 16](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-16-leases/)
- IFRS Foundation: [IAS 37](https://www.ifrs.org/issued-standards/list-of-standards/ias-37-provisions-contingent-liabilities-and-contingent-assets/)
- IFRS Foundation: [IAS 12](https://www.ifrs.org/issued-standards/list-of-standards/ias-12-income-taxes/)
- IFRS Foundation: [IAS 36](https://www.ifrs.org/issued-standards/list-of-standards/ias-36-impairment-of-assets/)
- Melville, *International Financial Reporting* (8th ed.), chapters 5–9, 12, 15, 18–20.
- Elliott & Elliott, *Financial Accounting and Reporting* (19th ed.), chapters 13–19, 22–25.
- Penman, *Financial Statement Analysis and Security Valuation*, for reported amounts versus analytical valuation.

This is a Phase 7 **initial shared semantic layer**, not exhaustive implementation of each listed accounting topic. Detailed, effective-date-specific conformance profiles remain Phase 8 work; broader competency testing is in Phase 9.

## Release integrity

Imports the Phase 6 accounting module. The Phase 7 aggregate is axiom-free and imports the Phase 6 release plus the new domain module. Earlier ontologies are neither modified nor duplicated. The new compact delta lock adds two entries to the 50-document closure to target **52** OWL documents. CI reasoning and full-suite validation remain necessary before acceptance.
