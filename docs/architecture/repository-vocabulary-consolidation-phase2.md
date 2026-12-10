# EFFO repository-wide vocabulary consolidation: Phase 2

Status: **optional semantic alignment and audited migration candidates**. This is
an additive interoperability layer, not a replacement for the published OWL
modules or a catalogue of economic models.

## Baseline and audit scope

This phase begins with the Phase 1 repository, based on the successful CI
commit `d9cff1694972201d9b625f7399aeec64a6c98744`, and its subsequent
benchmark-completeness separation. The Phase 2 inventory parses every Turtle
ontology document under `ontology/`, including core, foundations, extensions,
macro-, micro- and game-theoretic modules. At creation, there are **38 ontology
files**, with **535 class**, **1,082 object-property** and **137 datatype-property**
declarations. These figures describe what is present, **not** a target for more
terms, and the audit script recomputes them from the actual repository.

The directly inspected overlaps are recorded in
`registry/governance/model-vocabulary-alignment.json`. The registry is an
explicitly reviewed *subset* of potential duplicates, not a claim that every
pair of similar names has the same economic meaning.

Run the repeatable, read-only audit with:

```bash
python -m scripts.audit_model_vocabulary --check --json
python -m scripts.audit_model_vocabulary --check --inventory-out vocabulary-inventory.json
```

The audit verifies that each reviewed mapping refers to declared OWL terms of
the correct kinds, that subproperty domains/ranges are compatible, that
forbidden mappings remain absent, and that historical category distinctions
have not silently disappeared. The second command writes a complete,
deterministic inventory of each declared OWL class and property, including its
source module, parent classes, domain and range; it is an audit output, not
an additional ontological knowledge graph. It does **not** run a theorem prover, decide
mathematical equivalence or establish empirical truth.

## Reuse that is safe now

`mappings/optional-model-vocabulary-alignment.ttl` contains exactly five
conservative RDFS relationships. **It is deliberately not part of the default
import closure.** Applications can load it explicitly if they need the generic
view; historical consumers continue to see the existing published vocabulary.

| Existing concept | General reuse | Semantics |
|---|---|---|
| `MacroeconomicModelFamily` | subclass of `ModelFamily` | Family categories, not model specifications or the models they describe |
| `RamseySolowComparison` | subclass of `ModelComparison` | An attributable comparison, without implying mathematical equivalence |
| `MicroeconomicResult` | subclass of `ScientificResult` | A theoretical result, without claiming its empirical validation |
| `resultModel` | subproperty of `resultSpecification` | The same model specification |
| `resultClaim` | subproperty of `resultContent` | The same proposition |

Other foundational reuses **already exist** and do not need duplicate axioms:
`MicroeconomicModelSpecification` and `MacroeconomicModelCase` are both
subclasses of `ModelSpecification`; `MacroTheoreticalClaim` and
`MacroEmpiricalHypothesis` are already subclasses of `Proposition`.

A result claim remains a claim. A warrant is not a claim's truth. A candidate
equilibrium is not an established solution. The new bridge introduces no
`owl:equivalentClass`, `owl:equivalentProperty`, `owl:sameAs` or proof-status
inferences.

## Unsafe consolidation that must NOT be attempted

The foundation distinguishes a `ScientificModel` (a model independent of an
individual formulation) from a `ModelSpecification` (a particular formulation).
They are explicitly disjoint. `memberOfFamily` has domain `ScientificModel`,
whereas macroeconomic `mmFamily` is attached to `MacroeconomicModelCase`, a
subclass of `ModelSpecification`.

Thus **do not** declare `mmFamily rdfs:subPropertyOf memberOfFamily`.
Under RDFS/OWL domain reasoning, that would classify one object as both
disjoint types and could make the ontology inconsistent. A safe bridge between
family schemes would require a carefully designed, identified `ScientificModel`
individual and an explicit `specifiesModel` relation, not this shortcut.

Likewise, `ramseyComparisonRamsey` is not necessarily `comparisonBaseline`, and
`ramseyComparisonSolow` is not necessarily `comparisonTarget`: their names do
not identify the analytical direction. `GameEquilibriumCandidate` cannot
become `ModelEquilibriumSolution` merely because both discuss equilibria.
`GuardianInferenceWarrant` must remain separate from an authenticated
`AssertionRecord` and from the proposition it is offered to justify.

## Source-specific parameters and entirely novel theories

The ontology already has `specificationComponent` with domain
`ModelSpecification` and range `InformationContent`. A paper can identify a
new parameter or mathematical component as a record attached to its own
model specification. It need not add a new named `SolowParameter` subclass or
place that model in any existing economics family.

The more specific published `SolowGrowthParameter`, `RamseyParameter` and
`ConsumerParameterSpecification` remain available for old data; they are not
being equated or automatically deprecated. Their numerical, dimensional and
mathematical meanings still require their own stated context.

The existing `EconomicModelRevision` machinery can represent a modified
assumption or equation *across domains* even though its historical module is
stored under the macroeconomics directory. Moving those declarations to a
new foundation module would be a versioned ontology release, not a transparent
file rename. That migration is intentionally deferred until the historical
38-module import closure and downstream consumers can be handled together.

## Term-admission rule for future releases

Before introducing another ontology class or property, document:

1. The distinct competency question it enables and whether the existing
   `ModelSpecification`, `Proposition`, `ScientificResult`, `ModelComparison`,
   `specificationComponent`, scientific roles, epistemic warrants, or
   model-revision records can express it already.
2. Why a source-specific equation, parameter, assumption or named theory is
   not better represented as an external model record or opt-in benchmark.
3. Its exact domains, ranges and ontological commitments, including any
   inference of identity, truth, scientific model status or consistency.
4. Its compatibility with existing IRIs, SHACL profiles, historical profile
   hashes and independent, unfamiliar future models.
5. A positive and a falsifying competency or inference test, where possible.

The registry uses three different governance outcomes: **safe reuse with an
opt-in bridge**, **retain a genuinely distinct concept**, or **candidate for
future versioned migration**. Listing a review candidate is not a formal
`owl:deprecated` assertion. There are **no deletions** in this phase.

## Acceptance evidence and limitations

The tests check (i) the historical 38-module hash lock, (ii) soundness of the
reviewed bridge, (iii) rejection of unsafe family and equilibrium mappings,
(iv) parameter novelty without new named classes, and (v) real pySHACL
RDFS materialisation of the generic microeconomic result interface when the
runner has pySHACL installed. The new bridge is not imported automatically;
therefore it does not change default OWL entailments or benchmark SHACL
acceptance. Users of the optional profile must opt into those additional
subsumption entailments and their generic validation consequences.

This phase does **not** claim all 1,754 term declarations are redundant or
already reviewed. Further consolidation requires a curated semantic audit of
individual domain-specific definitions and a versioned release plan; blind
term-count reduction is not a goal.
