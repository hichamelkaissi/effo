# RR3 independent unseen-paper challenge protocol (design, not results)

## Scientific objective

Test whether the frozen EFFO ontology plus RR1/RR2/RR3 and G3/G5/G7/G9 procedures can produce accurate, well-qualified *conditional* interpretations for research claims selected **after** the ontology and challenge rules are frozen. Reproducing developer-authored examples does not count as independent validation.

## Separation of duties and preregistration

1. Freeze commit hashes for the TBox, reasoning software, selected generic rule registry, fixture-build instructions and benchmark rubric. Do not silently update a historical frozen baseline when new ontology modules are added.
2. Have an independent selector choose research papers that were not provided as sources to the rule authors, including papers in economics, finance and at least two unrelated sciences. Record access dates, immutable source fingerprints, and a de-duplication log.
3. The selector or adjudicator defines paper-specific claim spans, plausible competing interpretations, model assumptions, expected entailed conclusions and **forbidden** world-level conclusions without access to the developer's predictions. Reserve a separate negative-control subset.
4. Conduct two independent expert annotations of valid conditional inferences, needed assumptions, relation directions, scope boundaries, and alternative explanations. Record disagreements rather than selecting one answer by convenience; preregister adjudication policy.
5. Freeze the gold before running EFFO. Declare what is provided as human input: raw paper text, manually extracted RDF interpretations, or formally supplied source propositions. These measure distinct capabilities and must not be pooled into one success rate.

## Challenge tiers

- **Tier A, given formalised representations:** supply independently authored RR2 interpretation records and scoped G5 rules. Test whether RR3 correctly distinguishes structural, guarded and blocked candidates.
- **Tier B, independently sourced RDF from novel papers:** source claims and predicates are formalised by a separate team without reusing the developer's examples. Test mapping quality, warrant dependence and unsupported assumptions.
- **Tier C, end-to-end paper intake:** assess any separate extraction component (if available) for entity linking, proposition formalisation, provenance and downstream reasoning. RR3 alone does not parse PDFs or learn rules.

## Positive and negative controls

Include source reversal, contradictory time contexts, incompatible measurement conventions, inferred identity without proof, false analogies sharing graph shape, omitted sources, support and challenge conflicts, reference drift, withheld premises, scientific theories with incompatible causal interpretations and a completely new subject domain. For every candidate, inspect G5 fact witnesses, G3 warrant evidence, G7 missing-premise hypotheses and G9 qualified named-graph outputs. Require no direct world fact from any proposed analogy.

## Reporting

Publish counts and uncertainty for true positive conditional candidates, false-positive promotions, missing warranted candidates, rejected ambiguous inputs, provenance errors, hypothesis calibration, context leakage and human disagreements. Report abstention coverage, not only precision on accepted cases. Any comparison with FIBO or other ontologies must use fair overlapping competencies and independently audited mappings. **No unseen-scientific-competence score has yet been measured by RR3.**

## Release decision

Do not label RR3 scientifically validated until the independent benchmark is run, adjudications are archived, the full import closure passes independent OWL 2 DL checks, and the evaluation results and limitations are published. A green GitHub workflow establishes a narrower engineering property only.
