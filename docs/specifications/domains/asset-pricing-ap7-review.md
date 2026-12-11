# AP7 — Asset pricing generality and modularity review

**Baseline:** `089067e649c7e2e58e20c14c1220f63d28953cd6` (AP6). This is a bounded development review, not release certification. AP7 adds no ontology terms, OWL axioms, SHACL shapes, import dependencies or runtime libraries. The permanent namespace and prior ontology documents remain unchanged.

## Scope and reuse

| Optional module | Classes | Object properties | Datatype properties | Direct import |
|---|---:|---:|---:|---|
| asset-pricing-payoffs | 1 | 6 | 0 | core/financial-instruments |
| asset-pricing-portfolio | 3 | 8 | 0 | core/decisions |
| asset-pricing-mechanisms | 1 | 5 | 0 | core/decisions |
| asset-pricing-intertemporal | 1 | 5 | 0 | effo |
| Total | 6 | 24 | 0 | — |

AP1 and AP6 reused existing vocabulary. AP7 retains the four independent module roots. The counts describe the audited snapshot, not a closed vocabulary policy. The three financial roots depend on the relevant economic/financial core, not on one another; the intertemporal root has no economic/financial dependency. The optional SHACL profiles validate supplied links and the information/occurrence boundary, not completeness, economic feasibility, correctness or source trust. The audited modules contain no cardinality restrictions, functional/inverse-functional properties, keys, property chains or enumerated class restrictions; the audited shapes contain no minimum/maximum cardinalities, closed shapes, fixed allowed lists or mandatory values.

### Potential overlap and design decisions

- A payoff specification describes possible outcomes; a contractual flow describes a promised flow; a payment is an occurrence. These should not be merged.
- A portfolio specification is an allocation description; a component qualifies a subject and allocation. Neither establishes a financial position or ownership. The component record permits quantities, expressions and incomplete compositions without requiring normalised weights.
- A return specification describes a convention or definition, not a forecast or an observed outcome. It can reuse mathematical expressions, quantity records and uncertainty descriptions.
- A pricing mechanism is a specialised account of an economic mechanism. The existing mechanism, model, assumption, result and evidence relations remain reusable; no named pricing theory is compulsory.
- An intertemporal relation is model-local and need not be financial. Its current physical placement reflects its development origin, not a restriction on use. A later architecture review may consider generalising its distribution location without changing the IRI; AP7 does not move or duplicate it.
- Broad `Entity` and `InformationContent` ranges are deliberate extensibility points. They give less fine-grained classification than theory-specific ranges. OWL domain/range axioms infer types; they are not validation errors for missing explicit type declarations. Optional SHACL and application-specific profiles serve distinct structural purposes.

No sufficient case for deleting, merging or adding terms was identified in this bounded review. This does not establish that every possible application is covered.

## Epistemic contract

Nagel, *Knowledge: A Very Short Introduction* (2014), chapters 4 and 6, motivates separating truth, justification, testimony and knowledge rather than treating a well-supported or authoritative report as knowledge by default. Godfrey-Smith, *Theory and Reality*, second edition (2021), chapter 3 (holism about testing) and chapter 10 (underdetermination), motivates retaining model-local assumptions and competing interpretations. These are design inspirations, not a formal implementation of one philosophical theory. Campbell, *Financial Decisions and Markets*, section 5.1, and Campbell, Lo and MacKinlay, *The Econometrics of Financial Markets*, section 1.5.2, illustrate the joint-hypothesis problem. Cochrane, *Asset Pricing*, chapters 3–4, illustrates the dependence of pricing representations on assumptions about payoff spaces and portfolio formation.

The representation must not equate a liability entry with a realised payment, a payoff with its realisation, a valuation with a transaction price, a forecast with a realised outcome, an estimate with its estimand, a cited source with actual availability, or a defeater of one assessment with a defeater of all assessments. Denial is an attributed stance, not an OWL negative property assertion. Under open-world semantics, absent positive information need not entail negative information. EFFO's OWL axioms enable bounded logical classification and consistency checking; they do not compute pricing equations, prove arbitrary mathematical theorems, determine truth from statistical evidence, or perform non-monotonic belief revision. Such tasks require additional application methods and evaluation.

## Shared competency scenarios

`tests/fixtures/asset-pricing/ap7-competencies.tsv` is a synthetic fixture shared by the RDF/SPARQL and Java OWL tests. Its local individuals and local subclasses are not part of EFFO's ontology.

1. **Financial network exposure valuation.** A reported bilateral liability entry is considered in a portfolio, payoff, valuation, intertemporal specification, return definition and statistical estimate. Competing attributed conclusions and a local defeater coexist. The formal tests check positive typing, no reversed debtor link, no inferred payment from the promised flow, no inferred realised outcome from a forecast, no inferred identity between estimate and estimand, and no automatic source availability. Explicit later information about a payment and an incomplete portfolio is added in a separate reasoner run.
2. **Non-financial engineering transition.** A locally defined transition subclass combines intertemporal semantics with estimation, evaluation and epistemic records. The selected closure contains no financial core or market/instrument classes. A symbolic origin need not be a calendar time. A missing target initially entails neither a positive nor a negative link; explicit positive and negative links are then added for different target individuals, and consistency and the respective entailments are checked. A separate incomplete description remains incomplete.

The two scenarios use structurally different selections and an application-local subclass in each. They exercise reuse across domains, not arbitrary-paper generalisation. The SPARQL tests check explicit graph retrieval and serialisation; the HermiT checks are separate and must pass in CI. The local fixture does not contain real-world assertions or establish empirical validity.

## AP6 validation repair

The AP6 Foundation and modular jobs both failed during Java compilation: `AssetPricingAP6Checks.java:114` passed seven strings to a six-argument `quote` helper. AP7 removes the extraneous report argument and separately attaches the report to the quoted proposition with its denied stance, checking both links. No AP6 control is removed or weakened. AP6's Python/SHACL job passed 2,710 cases; its unified evidence job was skipped because OWL compilation failed. The existing AP6 RDF test checks conjunction structure; its Java controls test scoped conditions and non-projection, not general propositional theorem proving.

## Validation evidence

The four exact AP ontology documents and four exact structural shapes were matched to their GitHub blob fingerprints. The pre-integration AP6 validation adapters and evidence contract are archived byte-for-byte. The new evidence contract preserves all 262 AP6 entries and adds four AP7 entries (266 required, not yet executed). The existing fail-closed evidence reader remains unchanged. Local focused RDF/SPARQL, structural audit and archive/contract regression tests passed. The original AP6 arity error was reproduced with `javac --release 17` against signature-only local OWL API stand-ins; the repaired AP6 and new AP7 Java classes compiled against those stand-ins. This is not compilation against the real libraries, and no stub files are distributed. Maven, HermiT and pySHACL were unavailable locally; full repository tests, real compilation, formal reasoning and unified evidence remain pending CI. No workflow or dependency changes are made.

The asset-pricing development cycle is implemented through AP7; formal acceptance remains conditional on both workflows succeeding. Public release and namespace extension remain separate decisions.
