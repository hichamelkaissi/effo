# Accounting Phase 9: integrated competency and release acceptance

## Scope

Phase 9 consolidates the **development validation contracts** of accounting Phases 1–8. It adds no new financial accounting class, no new model-specific algebra, no IFRS or XBRL normative rules and no unverified institutional data. The sole new OWL document is an axiom-free profile importing the Phase 8 accounting closure, giving a 55-document target if all previous locked releases are present.

The machine-readable `docs/validation/accounting-competency-matrix.json` records 22 bounded competency questions and their named regression tests; its entries are *test references*, not evidence of a passing CI run or a full accounting standards audit.

## Cross-domain acceptance requirements

- Every historical import module remains byte-for-byte identical to its recorded lock; Phase 9's OWL aggregation adds no vocabulary or new entailment.
- All eight domain modules remain separately testable; extension must not modify their source terms or force optional financial arithmetic on unselected frameworks.
- Numerical reporting equality, traditional double-entry, IAS/IFRS-specific arithmetic and XBRL tagging validity remain distinct from validation of a reported claim's economic truth.
- Two independent source versions may report different monetary quantities for the same period and framework; recording both is coherent. A disagreement is a subject for investigation, not automatic inference that one source is false or that another is trusted.
- The example contains only invented reporting observations, not actual company disclosures.

## Acceptance boundary

Passing Phase 9's **local focused tests** establishes at most that its own release metadata, competency references and selected synthetic records were correctly tested. Release acceptance additionally requires real pySHACL, formal OWL reasoning/HermiT on the full import closure, zero skipped tests in strict CI, existing regression acceptance, and unified-evidence verification. Verification against deployed taxonomies and the full text of individual IFRS standards is **outside** this module's remit.

The matrix retains `proposed_test_coverage_not_certification` even after individual tests pass, because completing a milestone is not a professional audit or financial reporting certification. No release-ready claim is made automatically by this package.

## Dependencies

The additive Phase 9 profile imports `effo-accounting-phase8-closure`, whose import closure includes the previous accounting domains. No historical ontology documents are changed by this integration release.

## Literature

Accounting foundations are described in the prior modules using Whittington, *The Elements of Accounting*; Weygandt, Kimmel and Kieso, *Financial Accounting: IFRS*; Elliott and Elliott, *Financial Accounting and Reporting*; Melville, *International Financial Reporting*; and Penman, *Financial Statement Analysis and Security Valuation*. Their concepts are used as conceptual references, not as reproduced copyrighted material or blanket certification of current IFRS rules.
