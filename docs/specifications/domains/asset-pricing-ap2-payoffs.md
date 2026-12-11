# AP2 — Payoff and valuation semantics

## Scope

The optional `asset-pricing-payoffs` ontology adds one class and six object properties to the existing financial-instruments closure. It is a semantic extension, not a numerical pricer, catalogue of securities or knowledge graph. Existing ontology documents, canonical IRIs and historical import closures are unchanged. The module is independently selectable and does not require statistics, accounting, financial networks, microeconomics, game theory or the optional epistemic extension.

## Reference rationale

Cochrane, *Asset Pricing* (revised ed., 2005), §§1.3, 3.1–3.5 and 4.1–4.2, distinguishes price and payoff representations and develops pricing under explicitly specified payoff-space assumptions. Back, *Asset Pricing and Portfolio Choice Theory* (2nd ed., 2017), §§3.1–3.4 and 8.1–8.4, distinguishes portfolio outcomes, state-contingent valuation and dynamic pricing assumptions. Campbell, *Financial Decisions and Markets* (2018), §§4.1–4.5, treats complete and incomplete markets and limits of arbitrage. Duffie's supplied *Dynamic Asset Pricing Theory* provisional manuscript (5 October 1999), §§1A–1B and 2A–2C, provides a state- and time-dependent representation. Campbell, Lo and MacKinlay, *The Econometrics of Financial Markets* (1997), §§1.4–1.5, distinguishes return conventions and model-dependent empirical evaluation. These sources motivate representational needs; no pricing theorem is encoded as a universal OWL axiom.

Following EFFO's permanent epistemological commitments inspired by Nagel, *Knowledge: A Very Short Introduction*, and Godfrey-Smith, *Theory and Reality*, model content, testimony, evidence, truth and actual occurrences remain distinct. A valuation may be disputed, erroneous, incomplete or revised. A contractual promise need not be performed. A model's mathematical consequences do not independently establish its empirical applicability. No source or method is automatically endorsed or rejected.

## Semantic commitments

| Term | Meaning |
|---|---|
| `PayoffSpecification` | Information content representing possible outcomes or a payoff mapping; disjoint from actual occurrences. Not automatically a contract, claim, price or payment. |
| `payoffSubject` | The entity under consideration; not restricted to traded securities. |
| `payoffRepresentation` | A scoped mathematical symbol, expression, scenario description, quantity or other information content. Mathematical objects can be denoted through existing symbol semantics. |
| `payoffCondition` | A relevant proposition, not an assertion that the condition holds; multiple links do not impose conjunction or exhaustiveness. |
| `payoffContractualFlow` | Optional reference to an existing contractual cash-flow description; not identity, legal enforceability or execution. |
| `valuationSpecification` | Model specification used for a valuation record. |
| `valuationPayoff` | Payoff specification considered by a valuation. |

Reuse `specificationComponent` to associate a model with its payoff descriptions, `referencePeriod` for payoff horizon, `valueSubject`, `valueTime`, `valueBasis`, `monetaryValue` and `valuationMethod` for valuations, and `symbolScope`, `denotesMathObject`, `RandomVariable` and `ProbabilitySpace` for mathematical representations. Use `AssertionRecord` and its provenance for attributed claims; `EvidenceAssessment` and optional epistemic/statistical modules for evaluating them. Do not use `cashFlowAmount` for a hypothetical payoff: its domain is `ScheduledCashFlow`. Do not use `hasProvenance` directly on a valuation merely to attach a source: its domain is `AssertionRecord`. Represent a claim about the valuation through the existing proposition/assertion pattern.

A model payoff may reference a contractual flow, but no equivalence or disjointness between payoff descriptions and contractual descriptions is imposed: the same information content may be used in different modelling roles. Only the distinction between the description and an actual occurrence is asserted here. Quoted prices, transaction prices and valuation records retain their existing core distinctions. No mandatory cardinalities, positive price assumptions, complete state enumeration, probability model, prescribed payoff function, frictionless market or automatic equality of model results is imposed. A payoff can be non-monetary or not yet quantified. Numerical pricing, theorem verification, extraction and revision of beliefs are external application responsibilities.

## Bounded competencies and evidence

The synthetic tests cover two competing valuations of a financial instrument, an application-local payoff subclass for a non-traded resource, explicit source-attributed opposing stances, optional contractual references, a non-monetary engineering outcome and incomplete descriptions. The optional structural SHACL profile checks types of supplied links only; it is not a completeness requirement or a truth test. The formal Foundation adapter checks the independent twelve-document import closure, OWL 2 DL profile, consistency and named-class satisfiability. In an isolated synthetic ABox it tests domain/range entailments, non-entailment of payment, contract, instrument, valuation identity and cross-model payoff links, and consistency after adding information. These are bounded competencies, not proof of generalisation to arbitrary unseen papers. The 227 previous evidence controls remain required; seven new AP2 controls extend the strict contract to 234. The existing 25 modular selections and E7 offline reasoning scenarios remain unchanged. Previous validation adapters are preserved byte-for-byte in the AP2 pre-integration archive.

AP3 will address risk, returns and portfolio choice; AP4 will examine general pricing relations and conditional arbitrage/equilibrium semantics. AP5–AP7 retain their AP1 scope. Specialised derivative and fixed-income taxonomy remains outside AP2.
