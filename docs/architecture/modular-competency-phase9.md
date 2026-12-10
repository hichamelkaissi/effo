# EFFO Phase 9 - independent modular competency testing

**Baseline:** `ca8d7e20358ba69341b1d4b7251ac0cf574d8e32` (Phase 8, Foundation validation #158). Install only after its complete CI succeeds. No ontology, SHACL, historical lock, Maven POM, existing workflow or earlier test is replaced.

## Objective

EFFO remains an ontology, not a populated financial knowledge graph. Each selected domain is tested with its own declared import closure. Optional combinations are consumer-selected in memory, not new OWL modules or compulsory integration profiles. The two financial-network papers motivate the use of multiple domains in one problem; their equations and assumptions are not made universal. All example individuals are synthetic, temporary and absent from production ontology sources.

## Competency selections

| Selection | Example question |
|---|---|
| Microeconomics | Can a welfare evaluation describe an alternative without becoming an observed event? |
| Game theory | Can a model participant refer to an economic agent without the attribution becoming an observed act? |
| Macroeconomics | Can a macroeconomic model cite a source without becoming an occurrence? |
| Accounting | Can a taxonomy mapping have a source without becoming an actual economic event? |
| Financial networks | Can an attributed liability entry identify a debtor and source without becoming a payment? |
| Mechanical clearing | Can a candidate refer to its model without becoming a payment? |
| Strategic repayment | Can a candidate and a node decision be represented without importing mechanical clearing or becoming payments? |
| Contingent support | Can a support specification identify a beneficiary without implying payment? |
| Mechanical + strategic | Can both candidate types coexist without compulsory cross-theory identity or payment? |
| Strategic + support + game | Can separate decision, facility and game-participant records refer to the same economic agent? |
| Accounting + networks + support | Can distinct reports share a source, and separate financial records share an agent, without becoming payment occurrences? |
| Macro + accounting | Can distinct model and reporting descriptions share a source without becoming events? |

The last four are optional combinations. The older economics modules already have a declared prerequisite chain (for example, game theory imports welfare economics); this increment tests that chain as it exists, not a claim that all legacy domains have no dependencies. The exclusions in the case table are limited to reviewed unrelated entry points. They are not a universal rule forbidding future, justified dependencies.

## Validation layers

1. The Python planner reuses Phase 7 discovery and import planning, checks excluded entry points, and verifies that every selected relationship, named superclass and explicit disjointness is declared in the actual selected closure. These are static checks, not OWL reasoning.
2. The existing Foundation validation runs the 12 live contract tests and eight harness regression cases as part of its full strict suite. No previous tests are removed or skipped.
3. The separate **Modular competency validation** workflow runs the same selections with OWLAPI/HermiT. Each case gets a fresh ontology manager, local-only import mapping, exact comparison of the actual closure with the Python plan, OWL 2 DL profile validation, consistency and named-class satisfiability checks. Temporary property assertions then test inferred domain/range and superclass types, non-entailment of actual event/payment types, and explicit disjointness where already declared. Shared agents/sources in optional cases are the same temporary named individual. The original ontology files are never changed.

Non-entailment is not proof of a negative assertion; the explicit disjointness checks are separate. These cases do not prove every possible module combination, the truth of a source, a legal entitlement, empirical validity, or correctness of an economic model. They do not add new SHACL rules or relax existing ones.

## Upload and acceptance

Extract the ZIP into the repository root, preserving all five paths (including the hidden `.github` directory). Add all five files; no replacement or deletion. Suggested commit:

`test: add independent and optional modular ontology competencies`

Require both **Foundation validation** (OWL, Python/SHACL, unified evidence) and **Modular competency validation** (modular-owl) to succeed on the same commit. The latter uploads a separate `modular-competency-evidence` artifact. The existing unified evidence format is unchanged and does not include the new workflow; Phase 10 should consider how to consolidate evidence without invalidating historical locks.

Local commands with repository dependencies installed:

```bash
python -m pytest -q tests/test_modular_competencies_phase9.py
python -m scripts.plan_modular_competencies --output /tmp/effo-phase9-cases
mvn -B -ntp -C -s tools/owl-validation/settings.xml -f tools/owl-validation/pom.xml compile org.apache.maven.plugins:maven-dependency-plugin:3.8.1:build-classpath -Dmdep.outputFile=/tmp/effo-phase9-classpath.txt
java -cp "tools/owl-validation/target/classes:$(cat /tmp/effo-phase9-classpath.txt)" org.effo.validation.ModularCompetencyChecks "$PWD" /tmp/effo-phase9-cases
```

Use a fresh output directory each run. The new workflow uses the same existing OWLAPI/HermiT dependency and Java 17 as Foundation validation, with a pinned Maven dependency plugin to construct the runtime classpath. No production dependency is added.

## Development verification limits

The exact selected live module declarations were inspected via GitHub at the baseline commit. The full checkout was unavailable (GitHub DNS blocked in the local container), and Maven/HermiT dependencies are not installed locally. Eight synthetic harness tests passed locally; all 12 live contract tests and all 12 formal reasoning selections must still execute in GitHub CI. No stub-based reasoning or skipped tests are represented as successful formal validation.
