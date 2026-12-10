# Accounting Phase 4: presentation and disclosure

## Scope and references

General accounting concepts are informed by Whittington, *The Elements of Accounting* (Chs 2-6), Elliott and Elliott, *Financial Accounting and Reporting* (19th ed.), Melville, *International Financial Reporting* (8th ed.) and Weygandt, Kimmel and Kieso, *Financial Accounting: IFRS* (3rd ed.).

IFRS 18 Presentation and Disclosure in Financial Statements (IFRS Foundation, official standard page) takes effect for annual reporting periods beginning on or after **1 January 2027**, earlier application permitted, and replaces IAS 1. IFRS 19 on eligible subsidiaries' reduced disclosures is separate. Neither standard is fully implemented or verified by these modules.

## Competency questions

1. Which versioned source substantiates *that a disclosure was reported*, as distinct from whether its contents are true?
2. Is a disclosed statement line actually within the identified financial statement?
3. Under which identified accounting framework was a presentation assessment made?
4. Can an unfamiliar narrative disclosure topic or reporting convention be supplied without editing EFFO? Yes.
5. Can a framework-specific MPM metadata example be validated only when selected, while generic disclosure remains available? Yes.
6. Can a statement's reported grouping be represented without declaring an arithmetic subtotal correct? Yes: Phase 3 `AccountingStatementRelation` remains separate.

## Boundaries and epistemic safeguards

`AccountingDisclosureRecord` is an information record, not an underlying financial asset, an established economic truth, or a standards-compliance assertion. `AccountingPresentationAssessment` records framework-specific judgements and may be disputed or superseded; the Epistemic Guardian remains the independent validation layer for current supported inferences.

No fixed list of statement kinds, presentation captions, required IFRS 18 subtotals or disclosures is imposed by the base ontology. The optional `ifrs18-mpm-disclosure-example.ttl` is deliberately **not imported by default**, enforces only illustrative metadata, and must not be advertised as full IFRS 18 conformance.

Official references:
- https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/
- https://www.ifrs.org/issued-standards/list-of-standards/ifrs-19-subsidiaries-without-public-accountability-disclosures/
