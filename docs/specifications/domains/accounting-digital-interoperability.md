# Accounting Phase 8: framework and digital taxonomy interoperability

## Scope and competency questions

This module records **attributed mappings**, not universal equivalences between EFFO and external accounting taxonomies. An accounting standard, an applicable reporting framework, a digital taxonomy release, a taxonomy entry point, an individual external tagging concept and a reported tagged fact are different things.

1. Which versioned external digital taxonomy release and entry point was selected for a statement line?
2. What source, reporting period and framework qualify an external concept mapping?
3. Can two different reporting taxonomies map the same line in different ways without contradiction? Yes.
4. Does a tagged fact prove its reported value or the existence of the underlying economic event? No.
5. Can early IFRS 18 reporters use different entry points from IAS 1 reporters in transition periods? Yes, where the applicable release and filing requirements permit this.
6. Do general records require all facts to be monetary, or enforce a universal account chart? No.

## Design boundaries

The module introduces five information-content classes: `AccountingTaxonomyRelease`, `AccountingTaxonomyConcept`, `AccountingTaxonomyMapping`, `AccountingTaggedFact` and `AccountingFrameworkApplicabilityAssessment`. `AccountingTaxonomyMapping` relates existing `AccountingStatementLine`, `AccountingFramework`, `TemporalContext` and `SourceVersion` concepts to external concept identifiers. External element identifiers are **strings** with an explicit release object. No third-party taxonomy's classes, schema elements or copyright text are copied into EFFO. A mapping is not `owl:sameAs` or `owl:equivalentClass`.

The generic SHACL profile checks structural and statement-context coherence. The separate synthetic benchmark optionally checks identifier presence and one monetary tagging pattern; it does not validate XBRL schema conformance, extension taxonomy calculations, full fact contexts, dimensional validity, presentation linkbases, rounding, filing rules, reporting-standard compliance or the economic truth of the data. Full technical XBRL validation requires a dedicated XBRL processor and jurisdiction-specific policies.

Reporting frameworks may change across jurisdictions, adoption dates, transition rules, regulatory filing requirements and taxonomy versions. **No universal effective-date assumption is encoded as OWL entailment.** An `AccountingFrameworkApplicabilityAssessment` records an attributed contextual interpretation rather than converting regulatory assertions into verified reality.

## Standards and versioning references (as at December 2026)

- IFRS Foundation, *IFRS Accounting Taxonomy* https://www.ifrs.org/issued-standards/ifrs-taxonomy/
- IFRS Foundation, *IFRS Accounting Taxonomy 2025 to remain current for 2026 reporting* (February 2026) https://www.ifrs.org/news-and-events/news/2026/02/ifrs-accounting-taxonomy-2025-to-remain-current-for-2026/
- IFRS Foundation, *IFRS 18 Presentation and Disclosure in Financial Statements*: annual reporting periods starting on/after 1 January 2027; earlier application permitted. https://www.ifrs.org/issued-standards/list-of-standards/ifrs-18-presentation-and-disclosure-in-financial-statements/
- XBRL International, *Taxonomy Publication Guidance* https://www.xbrl.org/guidance/taxonomy-publication/
- XBRL International, *Key Concepts: Taxonomies* https://www.xbrl.org/the-standard/what/key-concepts-in-xbrl/taxonomies/

The IFRS Foundation states that incorporating IFRS intellectual property into AI systems may require licensing. This implementation uses original EFFO descriptions and sample invented identifiers, and does not redistribute any IFRS Taxonomy content. Future ingestion or embedding of official material requires a separate rights review.

## Interoperability boundary

Phase 8 deliberately does not create a factual knowledge graph about banks or transform regulator filings into warranted economic claims. In EFFO, **authentic provenance, a technically valid tag, standards compliance and economic truth are four distinct assessments**.
