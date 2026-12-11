# AP4 — Pricing mechanisms, arbitrage and equilibrium

Status: alpha development, bounded acceptance pending same-commit CI. Baseline: `ea6768b08219870e19fed406ffd658c8259b6807` (AP3). No public release or namespace deployment is certified.

## Scope and reuse

The optional ontology `https://w3id.org/effo/ontology/domains/asset-pricing-mechanisms` imports only `ontology/core/decisions`, whose existing transitive closure supplies the foundation, economic activity, value, instruments, measurement and decisions. AP2 and AP3 remain independently selectable; neither is a prerequisite. Statistics, epistemic evaluation and other specialist domains can be selected independently. The historical 55-document closure is unchanged.

AP4 adds one class and five object properties, no individuals or numerical datatypes. `PricingMechanismRecord` specialises `EconomicMechanismRecord`, retaining the inherited links to specification, claim, context, assumptions, evidence, attribution and competing mechanisms. It is disjoint with `Occurrence`, not with other kinds of model account. The class describes a mechanism, not an executed transaction or a certificate of truth. A mathematical pricing rule, a market institution, an administered price, an algorithm, or an unfamiliar behavioural account can use the same vocabulary.

| Property | Range | Purpose |
|---|---|---|
| `pricingRepresentation` | `InformationContent` | Symbol, expression, procedure or other representation |
| `pricingMarket` | `Market` | Optional identified market considered |
| `pricingResult` | `ScientificResult` | Model-local result, not a proof |
| `pricingAssessment` | `EvidenceAssessment` | Relevant evaluation, including conflicting assessments |
| `pricingEquilibriumCandidate` | `ModelEquilibriumSolution` | Candidate, not a verified or actual equilibrium |

All five links are optional and repeatable. OWL domain and range axioms classify supplied links; they are not input validation rules. The separate structural SHACL profile checks explicitly supplied links and excludes an occurrence from being treated as a pricing account. It does not check theorem premises, require a complete model, impose a market structure or decide whether a price is correct.

## Conditional results and epistemic discipline

Reuse `mechanismAssumption` with `ScientificRoleAssignment`, `roleContent`, `scientificRole` and `roleContext` to retain a proposition's use in a particular model. Reuse `resultSpecification` and `resultContent` for a result in that model. If a conclusion has a structured conditional proposition, retain its logical structure; multiple assumption links alone do not establish conjunction, sufficiency or necessity. Use `AssertionRecord`, `assertsContent`, `stance`, `hasProvenance` and `sourceVersion` to preserve the origin of reported conclusions. Use `assessmentTarget`, `hasEvidence`, `assessmentConclusion` and the optional epistemic extension for evaluations, dependence and defeaters. An assertion of a theorem, an assessment of its applicability and a proof are different things.

For example, a finite-state frictionless pricing model can describe a payoff space, a scoped discount-factor symbol and a proposition relating prices and payoffs. A result about existence or positivity of a discount factor must retain the applicable assumptions, including the admissible trading set and pricing functional. A uniqueness claim requires its own conditions. The ontology does not assert linearity, positivity, complete markets, unrestricted portfolio formation, equilibrium existence, no-arbitrage or market efficiency. The same vocabulary accommodates nonlinear or constrained pricing, multiple pricing rules, heterogeneous beliefs and missing information. A shadow-price model for computing capacity need not refer to an actual market or an actual payment.

A market considered in a pricing account is not thereby associated with a no-arbitrage, clearing or efficiency assessment. Even an explicit `marketNoArbitrageAssessment` link in the existing core refers to a proposition, not a proof of that proposition. A model result does not become a real-world event. Conflicting source-attributed stances do not themselves produce contradictory OWL world assertions. A missing statement is not its logical negation. Domain-specific numerical calculation, proof checking, extraction and evidence revision remain application responsibilities.

## Reference basis

- John H. Cochrane, *Asset Pricing*, revised edition, chapters 3–4 (contingent claims, law of one price, payoff spaces and discount-factor existence/positivity). The pricing results are conditional on the represented environment.
- Darrell Duffie, *Dynamic Asset Pricing Theory*, supplied provisional manuscript dated 5 October 1999, sections 1A–1D and 6A–6C (state prices, optimality, numeraire and admissible trading strategies). The supplied draft is not represented as the definitive published edition.
- Kerry E. Back, *Asset Pricing and Portfolio Choice Theory*, second edition, chapters 3–4 (discount factors, arbitrage and equilibrium).
- John Y. Campbell, *Financial Decisions and Markets: A Course in Asset Pricing*, chapters 3–4 (equilibrium models, complete and incomplete markets, discount factors and trading frictions).
- Jennifer Nagel, *Knowledge: A Very Short Introduction*, chapter 4 (Gettier and the limits of justification); Peter Godfrey-Smith, *Theory and Reality*, second edition, chapter 10, section 10.6 (underdetermination). These motivate the separation of support, truth, applicability and knowledge, not a compulsory philosophical theory.

## Bounded competencies and evidence

Synthetic examples: (1) competing pricing accounts in an identified market, with a no-arbitrage assumption, candidate equilibrium, two attributed stances and shared evidence; (2) a hypothetical resource-allocation pricing mechanism outside a financial market, including an application-local subclass and incomplete information. The Python tests exercise explicit graph retrieval, schema openness, structural shapes and exact import planning. The HermiT adapter checks independent closure, OWL 2 DL, consistency, satisfiability, positive classification, explicit disjointness, non-entailment of market assessments (including negative no-arbitrage assessment), absence of assumption transfer, extension consistency and the optional union with AP2/AP3. These are bounded tests, not proof of arbitrary unseen-paper generalisation or mathematical theorem validity.

The inventory grows from 69 to 70 documents; AP4 has a 14-document closure. The strict evidence contract retains the preceding 242 controls and adds eight AP4 controls. The existing modular competency selections and offline checks are unchanged. Archived pre-integration adapters preserve exact AP3 bytes. No existing ontology or SHACL document is modified. Local preflight does not substitute for actual full-repository HermiT and pySHACL execution.
