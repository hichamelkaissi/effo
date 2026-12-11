# E7: statistical branch generality and modular acceptance

## Scope

E7 adds no ontology vocabulary or structural constraints. It reviews the five
statistical modules introduced in E2-E6 and adds synthetic, cross-module
competencies. EFFO remains a schema for reasoning and KG construction, not a
populated knowledge graph or statistical computation engine.

The statistical branch contains eleven named classes, 49 object properties and
one datatype property. The estimation module imports statistical data; the
other four modules import the foundation directly. No financial, economic or
optional epistemic-evaluation module is a mandatory statistical dependency.
The branch can be combined with any compatible application ontology through
explicit selection. Existing legacy import dependencies remain unchanged.

## Semantic review

- Population, sample, variable and datum are distinct representational roles;
  neither random sampling, independence nor representativeness is imposed.
- A model specification, estimand, estimator, application and estimate are
  separately referable. No universal parametric form, execution requirement or
  identification assumption is imposed. An optional mathematical-function
  representation of an estimator is not required for stochastic or novel methods.
- Inferential results and uncertainty descriptions are not truth scores.
  Confidence, credibility, prediction and empirical support remain distinct.
- Identification arguments can be incomplete, competing or non-graphical.
  A reported conclusion does not establish a causal relationship or intervention.
- Evaluation records reuse evidence assessments, provenance and contextual
  conditions. No universal metric, ranking or acceptance threshold is imposed.
- The five modules contain no required cardinalities, keys, property chains,
  equivalence axioms or closed lists of methods. Their structural SHACL profiles
  are optional, validate present links, and do not establish empirical validity.
- Domain/range axioms infer types; they do not validate the correctness of an
  extraction. An erroneous direct assertion can still yield erroneous entailments.
  Preserve quoted content and provenance; do not project it into the world graph
  without an explicit, separately justified application policy.
- The disjointness of certain specification/result/argument records with
  occurrences preserves the distinction between content and execution. It does
  not prohibit representing both the content and its associated activity.

No destructive consolidation is justified by this bounded review. Possible
future overlap between general scientific evaluation and statistical evaluation
should be reviewed if new evidence of duplication arises; do not merge terms
solely because their labels or domains are similar.

## Epistemological basis

Jennifer Nagel, *Knowledge: A Very Short Introduction*, chapters 4 (analysis of
knowledge) and 6 (testimony): justification and testimony cannot simply be
identified with knowledge. Peter Godfrey-Smith, *Theory and Reality*, second
edition, chapters 3 (evidence and induction), 4 (Popper), and 10.6
(underdetermination and progress): confirmation differs from deductive proof;
competing explanations can remain compatible with evidence. These motivate
EFFO's representational boundaries, not a universal philosophical theory.

OWL entailment is monotonic and conditional on asserted axioms. Empirical
judgement, evidence revision, statistical computation, causal identification
algorithms and extraction from arbitrary documents require separate application
logic. EFFO does not guarantee truth, solve arbitrary equations or automatically
reason over unparsed papers. Unknown claims are not false by default.

## Competency design

The three synthetic cases differ structurally, not merely in labels:

| Case | Selection and additional pattern |
| --- | --- |
| Financial exposure | All statistical modules + financial networks + epistemic evaluation; sample, model and explicit application; liability entry linked to the statistical unit |
| Equipment reliability | Statistical modules only; simulation, derived dataset, no compulsory sample or model; application-local subclass of an estimator |
| Labour policy | Statistical modules + epistemic evaluation; competing non-graphical identification arguments |

Each case includes two distinct source-attributed reports of a proposition,
shared evidence, an explicitly recorded zero, an unrecorded value, and a quoted
application claim. The two reports use affirmation and denial stances, not
opposing world-level OWL axioms. Source identity and difference remain open.
The same synthetic RDF fixtures support KG retrieval, structural validation
(explicitly typed view) and formal OWL checks. The fixtures are test data, not
ontology instances distributed as EFFO vocabulary.

Formal controls check positive typing, coherence, quoted-predicate
non-projection, missing-value non-entailment, identity boundaries, competing
arguments and consistency of separate positive and negative completions.
The modular workflow runs these after the existing competency suite, using
Maven offline mode with the already resolved plugin and dependencies and a
local-only OWL IRI mapper. Missing imports or cached dependencies fail closed.
This is a bounded offline Maven/local-import check, not an operating-system
network-isolation proof. Initial software dependency installation may need
network access. The existing Foundation evidence contract is unchanged.

## Acceptance limits

These are synthetic transfer and extension tests, not held-out empirical
validation against arbitrary research papers. Passing them supports the tested
semantic patterns, not unrestricted generalisation. E7 acceptance requires
both existing workflows to pass, including the new formal controls and the
combined opt-in SHACL checks. Release certification and permanent namespace
extension remain separate deferred workstreams.
