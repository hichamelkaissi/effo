# AP3 — Risk, returns and portfolio choice

Status: alpha development, bounded validation candidate. Baseline: `9187d32e2a39a3321a0392b152366bcf95ac5019`.

## Scope and reuse

The optional `asset-pricing-portfolio` ontology adds three information-content classes and eight object properties. It imports the existing core decisions module, whose closure includes measurement, financial instruments and the foundation. It does not import AP2, statistics, accounting, microeconomics, game theory or financial networks. AP2 and AP3 can be selected together without modifying either. The five-document foundation and the historical 55-document specialised closure are unchanged.

- `PortfolioSpecification` describes a collection or allocation, not a holding, actual transaction, or optimality result. `portfolioComponent` links to a `PortfolioComponentSpecification`, which can describe an `allocationSubject` (any Entity) and an `allocationMagnitude` (information content such as a quantity or a model-local symbol). The component record qualifies the allocation rather than attaching a global weight to an asset. `QuantityValue` supplies kind, unit and magnitude when known. A weight may be negative, symbolic, absent, or part of an incomplete description. No normalisation, non-negativity, uniqueness or sum constraint is universal.
- `ReturnSpecification` describes a return or performance measure through `returnSubject`, `returnRepresentation` and `returnBasis`. Conventions are application-defined, not a fixed enumeration. Existing `referencePeriod`, `MathematicalSymbol`, `MathematicalExpressionRecord`, `QuantityValue` and model context provide temporal and mathematical qualification. `forecastReturnSpecification` and `outcomeReturnSpecification` connect the definition to existing forecast and realised-outcome records separately. A shared definition does not equate the records or their values. For non-rate measures, use appropriate qualified quantity representations rather than coercing them into rate fractions.
- `DecisionSituation`, `DecisionAlternative`, `feasibleAlternative`, `PreferenceRelationRecord`, `UtilityRepresentation`, `OptimisationProblem`, `ModelSpecification` and `specificationComponent` already support model-local choice. A portfolio description may also be explicitly typed as a decision alternative when appropriate. Feasibility, preference and optimality claims are separate from actual choice. No new utility, optimisation or risk taxonomy is introduced.
- `UncertaintyDescription`, `uncertaintyTarget`, `EvidenceAssessment`, `assessmentTarget`, `AssessmentMethod` and the optional statistical and epistemic modules provide uncertainty and evaluation. Existing `FinancialRiskEstimate` is a bounded adverse-outcome probability estimate, not a universal risk measure. Volatility, tail risk, ambiguity and alternative measures may be represented as scoped expressions, method descriptions and qualified claims. No equivalence of these measures is asserted.

## Epistemic commitments

Inspired by Jennifer Nagel, *Knowledge: A Very Short Introduction* (2014), especially testimony and the distinction between justified belief and knowledge, and Peter Godfrey-Smith, *Theory and Reality* (2nd ed.), especially confirmation, falsification and underdetermination. These are design commitments, not a formalisation of either author's entire philosophy. A portfolio specification is not an actual holding. An expected return is not a realised return. A risk assessment does not certify the true risk. A conditional mathematical optimum is not a universally optimal action. A reported outcome remains an attributed record; provenance is not proof. Incomplete information does not imply zero allocations or false claims. Existing assertion, provenance, evidence-dependence and defeater semantics remain available without compulsory imports.

## Reference scope

- Cochrane, *Asset Pricing*, revised ed. (2005), chs. 1, 5–6: return and payoff relationships, mean-variance and beta representations.
- Back, *Asset Pricing and Portfolio Choice Theory*, 2nd ed. (2017), chs. 3, 5–6: discount factors, mean-variance analysis and factor models.
- Campbell, *Financial Decisions and Markets*, ch. 2 (combining risky assets) and ch. 9 (intertemporal portfolio choice): conditional justification of mean-variance analysis, short-sale/leverage restrictions and rebalancing.
- Campbell, Lo and MacKinlay, *The Econometrics of Financial Markets* (1997), §§1.4–1.5: return conventions, distributions and market-efficiency testing.
- Duffie, *Dynamic Asset Pricing Theory*, uploaded provisional manuscript (1999), ch. 9: dynamic portfolio and consumption choice. The manuscript is not treated as the final published edition.

The references motivate representational distinctions; their model assumptions are not promoted to OWL axioms. No textbook formula is encoded as an unconditional law.

## Competencies and validation boundaries

AP3 fixtures represent signed, non-normalised portfolio weights, a symbolic alternative, a novel application-local subclass, a shared return definition with conflicting forecast and realised values, and a non-financial project allocation. The optional structural profile validates only supplied links and excludes actual occurrences from specification records. It does not test economic feasibility, completeness, numerical calculations or empirical validity. RDF retrieval tests are not OWL non-entailment proofs. HermiT checks the independent closure, positive typing, selected non-entailments, consistent extension of incomplete records, and the optional AP2/AP3 union. No claim of generalisation to every unseen paper follows from these finite synthetic cases.

The live inventory increases from 68 to 69 ontology documents. The AP3 closure contains 14 documents; the AP2 closure remains 12. The formal evidence contract adds eight required controls to the previous 234, preserving prior question and requirement mappings. Historical adapters are archived byte-for-byte. No existing ontology or constraint document is replaced. Existing modular competency and offline workflows remain intact. Full CI acceptance remains required.
