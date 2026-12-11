# EFFO Corporate Finance C1 - foundations and reuse audit

**Stage:** C1 (also called CF1 in the prospective roadmap). **Baseline inspected:** `9cf19a2bee085a19b502635548c81e413e2eae45` on `main`, 11 December 2026. **Scope:** design-time semantic reuse and focused synthetic competencies. This is not a full audit of every domain, an assertion of publication-grade reasoning accuracy, or a new release.

## Outcome

C1 does **not** mint a corporate-finance ontology class/property, alter the foundational/core vocabulary, create an OWL import, or impose a compulsory corporate objective. There is no demonstrated C1 competency gap that warrants a new TBox term yet. Two application-local RDF fixtures plus a focused test suite establish current reuse, flag potential later gaps, and defend the existing ontology / knowledge-graph distinction. See `corporate-finance-c1-competencies.json`.

This is deliberate: the economic ontology already supports a financial decision made by a `Firm` using `DecisionSituation` and `DecisionAlternative`. Treating the decision as corporate-financial can be a query or application-level classification, not necessarily a separate universal class. Chapter divisions in textbooks are not ontological partitions.

## Evidence from the supplied references

Page references below are printed page numbers where available, otherwise explicitly PDF page numbers. These are **design interpretations** of the books, not statements that the authors advocate any particular OWL modelling choice.

| Reference | Relevant discussion | Design consequence |
|---|---|---|
| Aswath Damodaran, *Applied Corporate Finance*, 4th ed., preface pp. 1-4, Chapter 1 pp. 1.1-1.3 (PDF pp. 2-5, 8-10) | Presents investment, financing and dividend/payout decisions as a coherent analytical framework. Discusses firms of different sizes, activities and locations. | Use the three decisions as useful competency examples, **not** an exhaustive enumeration, a fixed objective or three required OWL modules. |
| Damodaran, *Applied Corporate Finance*, 4th ed., solutions manual, Chapter 2 (PDF pp. 2-4) | Managerial incentives, lender/shareholder conflict, market information and conditions under which particular claims hold. | Distinguish parties, rights, financing claims, behaviour, and claimed consequences. Avoid automatic inference from the existence of finance to efficiency or shareholder benefit. |
| Berk, DeMarzo and Harford, *Fundamentals of Corporate Finance*, 5th Global ed., Chapter 1, and table of contents (PDF pp. 6-9) | Organisational forms, managers' investment and financing decisions, incentives and shareholder vs stakeholder interests. | `Firm` is broad; no one legal form, agency model or universal preference is mandatory. |
| Brealey, Myers, Allen and Edmans, *Principles of Corporate Finance*, 14th ed., preface pp. vii-x; Chapters 19-20, particularly p. 592 onward (PDF pp. 8-11, 622 onward) | Theory helps analyse unfamiliar situations and conflicts among different corporate objectives; authors acknowledge contested finance theory. | Preserve theoretical pluralism and conditional objectives, not a hard-coded obligation to maximise shareholder value. |
| Asquith and Weiss, *Lessons in Corporate Finance*, Chapters 2-5, 13-16 (contents PDF pp. 8-11; forecast discussion PDF pp. 50-52) | Case-based interactions between product-market strategy, financing, pro forma predictions, accounting measures and valuations. | Forecasts are not observations; investment, finance, reporting and strategy must be composable across domains. |
| Rosenbaum, Pearl and Gasparro, *Investment Banking Workbook*, introduction p. 1 (PDF p. 15) and contents (PDF pp. 7-8) | Comparable company, precedent transaction, DCF, LBO, M&A and IPO cases. | These are example methods/tasks with assumptions, not an exhaustive valuation taxonomy or fixed formulas inside the ontology. |

Guiding epistemic references: Jennifer Nagel, *Knowledge: A Very Short Introduction*, especially Chapters 4-7; Peter Godfrey-Smith, *Theory and Reality*, 2nd ed., especially Chapters 3, 10-13. The package follows the previously established EFFO guidance: evidence is not truth, a valid model inference is not its unconditional application, and source status is not independent verification.

## Existing reusable semantics verified in the live repository

| Question family | Existing terms / module |
|---|---|
| Organisations, firms and actors | `Firm`, `Organisation`, `EconomicAgent`, `EconomicRoleAssignment` - `ontology/core/agents.ttl` |
| Resources, investment and prospective plans | `EconomicResource`, `ActivityPlan`, `InvestmentActivity`, `realisesActivityPlan` - core resources and activities |
| Decision alternatives and execution | `DecisionSituation`, `DecisionAlternative`, `ObservedChoiceRecord`, `feasibleAlternative` - core decisions |
| Financing and entitlements | `FinancialInstrument`, `BondInstrument`, `EquityInstrument`, `FinancialPosition`, `DirectedClaim`, `EconomicObligation`, `BeneficialInterest`, `ContractualCashFlow` - financial instruments and rights |
| Competing values and valuation | `ValuationRecord`, `PriceRecord`, `valueBasis`, `valuationMethod` - value and money; optional asset-pricing payoff modules |
| Quantification and reports | `MeasurementBasis`, `StockMeasurement`, `FlowMeasurement`, `AccountingFinancialStatement` - measurement and accounting |
| Forecasts and scientific models | `EconomicForecastRecord`, `RealisedOutcomeRecord`, `ModelSpecification`, `Proposition`, `conditionalObjective` - core decisions and foundational context/epistemology |
| Attribution, context and challenge | `AssertionRecord`, `SourceVersion`, `hasApplicability`, `EvidenceAssessment`, Guardian warrants - foundation and optional epistemic extension |

### What C1 does **not** conclude

- It does **not** classify all organisations as `Firm` or all financing instruments as either debt or equity. EFFO permits incompletely classified cases.
- It does **not** say shareholder wealth maximisation, NPV superiority, efficiency, CAPM, Modigliani-Miller or any other theorem is universally true.
- It does **not** require that every plan be executed, every recorded approval imply financing or every contractual flow be paid.
- It does **not** infer that multiple valuations are equal, a model estimate matches a market quotation, or a forecast has been realised.
- It does **not** interpret silence as evidence that an event did not occur; fixture absence checks test what a given RDF dataset **states**, not formal OWL negation or closed-world truth.
- It does **not** claim the underlying papers/books have been entered into the ontology. They are external sources for design and examples.

## Competency contexts

**A. Ordinary firm:** documented financing alternatives, an observed board choice, a planned investment, a distinct prior investment, a debt instrument, an instrument-specific position, a scheduled contractual flow, a distinct financial-statement measurement, payout/retention alternatives, conflicting valuation models, and an attributed forecast. The record permits querying and selected RDFS subclass reasoning without asserting payment, optimality or realised future results.

**B. Previously unseen interdisciplinary case:** a community energy consortium adopts a non-canonical financial instrument and an unclassified model. Shareholder-oriented and community-oriented conditional recommendations coexist. Source and target applicability contexts remain distinct; evidence in one context does not automatically support the target claim.

**Important:** the second fixture does not purport to contain a real source paper, to prove that a new instrument is legally enforceable, or to establish independent empirical verification. Its novelty is **structural** and application-local, not a claim of measured out-of-distribution LLM performance.

## Deferred gaps - test before inventing

1. Is an explicit generic relation needed to connect financing sources, uses and resource allocations across multiple activities, beyond existing instrument, position, activity, obligation and decision links? Require multiple counterexamples before minting a property.
2. What is the smallest representation of a **financial policy** across repeated decisions, if `ModelSpecification`, `ActivityPlan` and `DecisionSituation` genuinely cannot answer a competency question?
3. Can a domain-neutral comparison of several corporate objective theories be represented using existing `Proposition`, `conditionalObjective`, `ModelSpecification` and `EvidenceAssessment`, or is a general missing relation established?

Do not respond to these questions with named textbook classes, per-equation fields, mandated value-maximisation, obligatory capital-structure partitions or tight SHACL cardinalities.

## Validation and acceptance

The submitted tests check RDF structure, SPARQL answers, source/target distinctions, open-ended novel cases and a limited, sound RDFS subclass closure against **live ontology declarations** when run inside the repository. They do not perform OWL 2 DL HermiT classification or SHACL evaluation, so existing Foundation/Modular workflows must remain the formal ontology check. C1 does not modify those workflows.

Only advance to C2 once the new tests and both existing GitHub Actions workflows pass; then choose a narrower competency around capital allocation and financing sources, retaining freedom for genuinely novel arrangements.
