# Asset pricing AP1 — reuse and scope review

Status: bounded development audit; not release certification. Baseline: `757598c8d41bd8d4f081b8bebdf98b335c5c2c37` (E7). AP1 adds no ontology vocabulary, imports, SHACL shapes, theory axioms or runtime dependencies. It preserves all historical ontology documents, profiles and validation contracts. The review covers the foundation and core, selected microeconomic, game-theoretic and financial-network modules, and the statistical and epistemic evaluation extensions; it is not a proof of repository-wide absence of every potential overlap.

## Reference basis

The following sections of the supplied references informed this review. Page numbers are printed book pages, not PDF indices. No textbook content is distributed with EFFO.

| Reference | Sections | Implication for EFFO |
|---|---|---|
| John H. Cochrane, *Asset Pricing*, revised edition (2005) | §§1.1–1.3, 2.1, 3.1–3.5, 4.1–4.2 (especially pp. 62–67), 8.1–8.3; Parts II and IV | Prices, payoffs, returns and discount factors have different roles. The representation and uniqueness of discount factors depend on the payoff space and premises. A theorem is not an empirical assertion. |
| Kerry E. Back, *Asset Pricing and Portfolio Choice Theory*, 2nd ed. (2017) | Ch. 2; §§3.1–3.4 (pp. 53–61); Chs. 8–10; §21.1 and Ch. 25 | Portfolio choice, pricing and preference assumptions are distinct. Finite-state completeness is a model property; heterogeneous beliefs and alternative preferences must remain possible. |
| Darrell Duffie, *Dynamic Asset Pricing Theory*, supplied provisional manuscript, 5 October 1999 | §§1A–1D (pp. 9–14), 2A–2C (pp. 29–31), Ch. 6 | State prices, no-arbitrage, optimality and equilibrium provide different conditional routes to pricing representations. Dynamic models require information and timing qualifications. The supplied draft is not treated as the final published edition. |
| John Y. Campbell, *Financial Decisions and Markets: A Course in Asset Pricing* (2018) | §§1.4, 3.3, 4.1–4.5 (especially pp. 90–92, 112), Chs. 5–7 | Allow incomplete markets, limits to arbitrage, different beliefs and different empirical explanations. A benchmark or fitted discount factor is not an observed fact. |
| John Y. Campbell, Andrew W. Lo and A. Craig MacKinlay, *The Econometrics of Financial Markets* (1997) | §§1.4.1 (pp. 9–13), 1.5.2 (pp. 24–25), Chs. 5–8 | Return conventions and horizons matter. The joint-hypothesis problem prevents automatic attribution of a failed efficiency test to market inefficiency rather than the maintained pricing model. |

The references guide scope; the ontology does not encode their assumptions as universal axioms. Named theories and equations can be represented as attributed model specifications and mathematical content rather than mandatory ontology subclasses.

## Permanent epistemological commitments

Jennifer Nagel, *Knowledge: A Very Short Introduction*, chs. 4 (Gettier's challenge), 5 (internalism and externalism), 6 (testimony) and 7 (contextual standards), and Peter Godfrey-Smith, *Theory and Reality*, 2nd ed., chs. 3 (evidence and induction), 4 (conjecture and refutation), 10 (scientific realism) and 12 (Bayesianism and evidence), motivate the following design commitments. These are EFFO's design decisions, not an attribution of one shared philosophical theory to the authors.

- Preserve reported content, source attribution, evidence, assumptions, and the represented phenomenon separately. Authentic provenance is not a guarantee of truth; missing provenance does not establish falsity.
- Distinguish conditional mathematical consequences, empirical findings, forecasts and actual events. An OWL entailment is a consequence of represented axioms and assertions, not an independent empirical verification.
- Allow competing claims, underdetermination, shared evidence, unknowns and revised assessments. Denial is not automatically logical negation; failure to find an assertion is not a negative fact.
- Do not impose market efficiency, rationality, complete markets, frictionless trading, a unique discount factor, a probability interpretation or a universal ranking of models. These are explicit, scoped commitments when relevant.
- EFFO supplies a vocabulary and formal semantics for knowledge graph construction and symbolic reasoning. Extraction, numerical pricing, mathematical proof and nonmonotonic evidence revision are distinct application responsibilities.

## Reuse inventory and remaining gaps

| Area | Existing EFFO vocabulary | AP decision |
|---|---|---|
| Subject and rights | `FinancialInstrument`, `FinancialPosition`, `DirectedClaim`, `EconomicResource`, `InstrumentTerms` | Reuse; do not identify instrument, legal claim, holder-relative position and value record. Do not require every pricing target to be a traded security. |
| Prices and valuation | `PriceRecord`, `QuotedPriceRecord`, `TransactionPriceRecord`, `ValuationRecord`, `ValueBasis`, `valueSubject`, `valueTime`, `monetaryValue`, `valuationMethod` | Reuse. AP2 should examine the missing explicit model/valuation and payoff/price links. A model-implied value belongs to a valuation record, not a quoted or executed price by default. |
| Cash flows | `ContractualCashFlow`, `ScheduledCashFlow`, `ContingentCashFlow`, `cashFlowCondition`, `PaymentActivity` | Reuse for contracts and execution. A hypothetical model payoff is not necessarily a contractual cash flow. In particular, `cashFlowAmount` has domain `ScheduledCashFlow`; do not use it to type all hypothetical contingent payoffs as scheduled. |
| Mathematics and probability | `MathematicalFunction`, `MathematicalSymbol`, `symbolScope`, `denotesMathObject`, `ProbabilitySpace`, `RandomVariable`, `MathematicalExpressionRecord` | Reuse. `specificationComponent` ranges over `InformationContent`; use scoped symbols/representations for mathematical objects, not an indiscriminate direct link. Finite probability profiles are optional. AP4/AP5 should examine whether a general pricing relation and conditioning representation are needed. |
| Returns and risk | `EconomicForecastRecord`, `RealisedOutcomeRecord`, `RateMeasurement`, `RatioMeasurement`, `UncertaintyDescription`, `FinancialExposureRecord` | Reuse where meanings fit. `FinancialRiskEstimate` is a probability estimate of an adverse outcome, not a generic risk measure. AP3 should examine general return conventions, risk measures, portfolio composition and feasible strategies without forcing normality, variance or positive prices. |
| Preferences and choice | `PreferenceRelationRecord`, `UtilityRepresentation`, `ObservedChoiceRecord`, `BehaviouralAssumptionRecord`; optional microeconomic uncertainty vocabulary | Reuse core; allow optional microeconomic extensions. A utility representation is not a revealed preference or actual portfolio choice. |
| Equilibrium and arbitrage | `Market`, `ModelEquilibriumSolution`, `marketNoArbitrageAssessment`, `marketEfficiencyAssessment`, `ScientificRoleAssignment`, `Proposition`; optional `PriceSystemSpecification` and general-equilibrium vocabulary | Reuse. Market assessments point to propositions, not a global assertion of efficiency or no-arbitrage. AP4 should examine model-local payoff feasibility and pricing relations. Do not require general-equilibrium or game-theory modules for pricing. |
| Dynamic information | `TemporalContext`, `ApplicabilityContext`, `ModelSpecification`, `EconomicExpectationRecord`, `BeliefRecord`; optional uncertainty/information modules | Reuse. AP5 should examine a reusable way to scope processes, information sets, numeraires and conditioning without assuming a particular stochastic process or time discretisation. |
| Empirical evaluation | `StatisticalEvaluation`, `StatisticalInference`, `StatisticalEstimate`, `ModelComparison`, `EvidenceAssessment`, `MethodReliabilityAssessment`, `EvidenceDependenceRecord`, `DefeaterAssessment` | Reuse through optional imports. AP6 should test joint hypotheses, competing models, conditional evidence and shared data before proposing new vocabulary. |

### Modularity and granularity

The planned asset-pricing branch should depend only on the foundation and necessary economic/financial core modules. Statistical, microeconomic, accounting, network and game-theoretic modules should be independently selectable and combined by applications where needed. Existing canonical IRIs and the registered namespace remain unchanged. No new profile or mandatory import is introduced in AP1.

A candidate term is justified only if an important competency cannot be expressed clearly with existing semantics, the concept is reusable across models, and its addition does not introduce unwarranted entailments. Prefer model-local specifications, qualified relations, and existing evidence and mathematical records over a class for each model, formula, security subtype or paper. Avoid mandatory completeness and fixed cardinalities merely to make a particular dataset easy to validate. The audit identifies candidate gaps, not approved new terms.

## AP1 competency evidence

`tests/test_asset_pricing_ap1_reuse.py` contains six explicit RDF/SPARQL cases and three live schema/import checks. The cases are synthetic, not factual claims or reproductions of published research:

1. A quote and two valuations of the same financial instrument, with distinct bases and monetary records.
2. The same pattern applied to a non-security economic resource, demonstrating reuse outside financial instruments.
3. A source-attributed quoted exchange claim is retrievable without materialising the quoted transaction predicate.
4. A forecast and realised return retain their separate sources, horizon and issue/observation times.
5. Model-local discount-factor symbols sharing a glyph retain distinct model and probability-space associations. An application-local model subclass is representable without changing EFFO.
6. Competing assessments preserve the shared evidence item, separate source attribution and stance; denial is not encoded as a negation expression.

The live checks verify that these terms are declared in the selected closures, core semantic distinctions remain in place, and the evaluation and epistemology modules can be used with the foundation without importing financial domains. These are source-level and explicit graph retrieval tests, not full OWL non-entailment, SHACL completeness, numerical pricing, or proof of generalisation to arbitrary unseen research. Later AP phases must add positive and negative formal reasoning controls for any new semantic commitments. Existing E7 formal reasoning remains unchanged.

## Remaining increments

| Phase | Focus | Boundary |
|---|---|---|
| AP2 | Value, prices, payoffs and contingent claims | Minimal model-local pricing semantics; no assumption of execution or unique valuation. |
| AP3 | Risk, returns and portfolio choice | Distinguish actual holdings, model portfolios, expected/realised returns and risk criteria; no prescribed utility or return distribution. |
| AP4 | Pricing mechanisms, arbitrage and equilibrium | Conditional pricing relations, feasibility and model assumptions; no universal pricing equation or no-arbitrage assertion. |
| AP5 | Dynamic pricing and intertemporal relationships | Time, information, conditioning and measure/numeraire scope; no forced process model. |
| AP6 | Empirical pricing and model limitations | Reuse statistical evaluation and epistemic assessment; joint hypotheses and evidence dependence. |
| AP7 | Generality, modularity and formal validation | Cross-domain and unseen-method scenarios; formal entailment/non-entailment and offline validation. |

Phases may be consolidated if reuse satisfies the competencies. Derivative-specific instrument taxonomy, fixed-income market conventions and other specialised coverage remain for their own domain roadmaps. AP1 is not a release or a claim that all asset-pricing concepts are already represented.
