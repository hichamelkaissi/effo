# G5 — structural generalisation to unfamiliar application graphs (pilot)

## Contract and status

**Objective:** reusable symbolic recognition of relational mechanisms in previously unfamiliar application graphs, preserving the separation of structural resemblance, licensed conditional deduction, evidence-backed assessment and real-world truth.

**Status:** authored, synthetic pilot; **NOT** an independently selected unseen-paper evaluation. This stage must not be reported as demonstrated scientific generalisation. No production OWL/TBox additions, ontology imports, or broad `owl:equivalentProperty`/`owl:sameAs` mappings.

G5 builds on the goals of G1–G4 without replacing their mechanisms: G1 finite conditional reasoning, G2 external research examples, G3 Guardian epistemic assessment and G4 explicitly reviewed contextual transfer. G5 tests a *new* bounded variable-binding capability that G1's propositional rules do not possess. It does not automatically adopt a G4 bridge or instantiate a new universal theory.

## Inputs

An opt-in application dataset uses EFFO `ModelApplication`, `usesSpecification`, `applicationContext`, Guardian `GuardianInferenceWarrant` etc. with temporary `urn:effo:g5:` evaluation-specific vocabulary:

- `StructuralRule` with one or more `premisePattern` descriptions and a `conclusionPattern`, each using `subject`, `predicate`, `object`. Variables are explicitly `rdf:type g5:Variable`.
- `ApplicationFact` records attributed to exactly one `factApplication`; these are *explicitly supplied* hypothetical/model premises, not scraped claims or automatically accepted evidence.
- `StructuralApplication` names a rule, one target model application and matching target context; `status` is `proposed` or `adopted`.
- An adopted application must reference an explicitly supported, unchallenged Guardian warrant with evidence, a review context, and specific `reviewedRule`, `reviewedApplication` and `reviewedTargetContext`. These approval fields do not prove empirical truth.
- Cross-domain predicate translation is permitted only through an explicit, adopted, supported `PredicateAlignment` linking exact `sourcePredicate` and `targetPredicate` and matching `reviewedSourcePredicate`/`reviewedTargetPredicate` on its Guardian warrant. Alignments must also name the exact target application and context, and the warrant must review both. These are local match licences, not global property equivalences.

## Semantics and safeguards

1. Match finite conjunctions of directed triples with proper repeated-variable unification, without matching based on domain names or surface similarity.
2. A **proposed** pattern application yields an inspectable candidate triple only; it does **not** assert the triple or issue a ScientificResult.
3. An **adopted** rule application with a valid Guardian warrant yields a **reified, model-application-scoped conditional conclusion** in the output report. It is not inserted into the original graph, and it is never treated as an observed world fact.
4. Within a single model application, explicitly approved derived conclusions may support further approved finite rules through a bounded fixed point. No automatic cross-application transport.
5. Missing premises produce no conclusion, not a negation; ambiguous model/context or unbound conclusion variables are rejected. Challenges block approval; revisions require a fresh snapshot run.
6. No `owl:sameAs`, inferred regulation validity, automatic evidence independence, truth, causality or legal applicability is claimed.

## Acceptance conditions

- Positive: relational mechanism found when entities are renamed with otherwise conserved edge structure, including non-financial vocabulary.
- Negative: inverted edges, missing edges, cross-application facts, unreviewed alignments, unsupported warrants, challenged warrants, unbound variables and mismatched contexts do not create approved conclusions.
- Trace: reports include exact source facts, pattern application, proposition triple, explicit scoped application and rejected cases.
- Robustness: deterministic finite output, hard resource bounds, read-only input, no vocabulary/TBox additions.
- CI should execute real repository dependencies rather than a stub.

## Honest interpretation of the philosophical references

Nagel's *Knowledge: A Very Short Introduction* (especially discussions of Gettier problems, testimony and context) motivates keeping the evidence and justification of a proposition separate from its apparent validity in a derivation. Godfrey-Smith's *Theory and Reality* (especially evidence and induction, theory change and scientific realism) motivates conditional, revisable, context-qualified scientific-model inferences and explicit limits of analogy. Neither author establishes a general OWL theorem that all analogies preserve truth.

## Deferred independent benchmark

Pre-register novel papers **after** freezing the algorithm; choose them via an external researcher and blind annotation. Measure: (a) structural representability without new vocabulary, (b) exact candidate precision/recall, (c) expert assessment of inferential adequacy, (d) justified and unjustified transfer rates, (e) missing required assumptions, (f) cross-disciplinary and non-financial success and failure. Include multi-hop retractions, counterfactual/causal limitations, distinct source versions and deliberately misleading analogies. Publish failures as well as successes. Current synthetic test performance must not be substituted for this benchmark.

## Run

```bash
python -m pytest -q tests/test_g5_structural_generalisation.py
python -m scripts.g5_structural_generalisation --input tests/fixtures/evaluation/g5_unseen_supply_chain.ttl --output validation-results/g5-structural-proposals.json
```
