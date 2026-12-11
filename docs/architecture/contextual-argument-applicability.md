# EFFO — Contextual applicability, bridge warrants and independent justification

**Status:** revised **opt-in** alpha competency package; proposed for validation before Corporate Finance. **Baseline:** GitHub `main` at `0855afa5df33bcffb7b8c0cdee6a69a1f1a2daaf` (11 December 2026). No canonical OWL ontology, imported module, historical lock, CI workflow or existing application code is replaced by this ZIP.

## Principle

> When applying a conclusion beyond the setting in which it was established, identify which conditions the inference depends on, what grounds there are for carrying those conditions into the target setting, and what remains justified if a condition changes or is unknown.

*ceteris paribus* is a special case, not a global requirement that all background variables match. The relevant question is which material conditions matter to the inferential mechanism. A changed condition might be irrelevant under a supported invariance argument; a required condition can fail; or available evidence can simply be insufficient. These have different epistemic implications.

We separate **source argument**, **cross-context transfer warrant**, and **target conclusion support**. An objection can defeat one inference without refuting a narrower original proposition or an independently supported target conclusion. Absence of evidence for the transfer is not evidence that the target proposition is false. A target conclusion may be supported **for reasons unrelated to the original attempted transfer**.

## Philosophy of science grounding

- **Jennifer Nagel, *Knowledge: A Very Short Introduction* (2014), Chapters 4–7:** The Gettier problem shows why correct belief and apparently adequate justification are not interchangeable with knowledge; internalism/externalism and testimony distinguish an attributed source from knowledge; epistemic contextualism concerns conditions for knowledge attribution, which is not the same as a theory of economic contextual truth.
- **Peter Godfrey-Smith, *Theory and Reality: An Introduction to the Philosophy of Science* (2021), Chapters 3, 10–13:** Inductive support is not proof; evidence can underdetermine a theory; causal explanation and idealisation influence applicability; models can be useful without literally reproducing reality. In particular, §13.4 discusses the relation between a model and hypotheses about how it relates to its target.

This review design is a project engineering choice inspired by these discussions. Neither author is claimed to prescribe this particular SHACL or OWL implementation.

## Existing EFFO vocabulary reused

The formal EFFO vocabulary is **unchanged**. It already provides `Proposition`, `ApplicabilityContext`, `EpistemicEvaluationContext`, `EvidenceItem`, `SourceVersion`, `GuardianInferenceWarrant`, `GuardianInferenceChallenge` and associated warrant premise/conclusion/context/evidence predicates. The current implementation `scripts/empirical_transfer.py` checks correspondence among a target proposition, inquiry, declared premises, evidence and a supporting warrant. It does **not** determine whether the target has grounds for carrying a relevant premise across an applicability change.

The optional SHACL profile uses only local `urn:effo:contextual-applicability-review:` predicates, which exist **in the review data and constraints**, not as new EFFO OWL properties. Its relevant slots are:

| Slot | Meaning |
|---|---|
| `p:originalWarrant` | Original inference, with its original claim and inquiry. |
| `p:transferWarrant` | Specific proposed inference to the target, separate from the original. |
| `p:bridgeProposition` + `p:bridgeWarrant` | Material target-scope premise about the applicability of the source mechanism or conditions, with its own cited grounds. |
| `p:targetWarrant` | Independent justification of the target conclusion, which need not vindicate the attempted transfer. |
| `p:transferDisposition` | Attributed assessment of the transfer: `supported`, `challenged`, `unresolved`. |
| `p:independentDisposition` | Attributed assessment of **independent target grounds**, not overall truth: `supported`, `challenged`, `unresolved`. |
| `p:openDefeater` | Objected-to warrant is identified **through existing** `guardianChallengeWarrant`; no automatic global invalidation. |
| `p:reviewOutcome` | Opt-in workflow state `hold` or `ready-for-human-review`, **not** epistemic truth, entailment or scientific correctness. |

There is **no obligation** to classify every domain or every possible background condition, no mandated numeric convincingness score, no closed enumeration of model families, no mandatory absolute equivalence of applicability contexts, and no guarantee that sourced evidence is actually good evidence. An incomplete review may be retained under `hold` without falsely describing its conclusion as refuted.

## Why bridge warrants matter

A **textual note** that contexts differ is not sufficient to justify transfer. The new positive-transfer route additionally requires a specifically identified `Proposition` representing the claimed bridge, a supported `GuardianInferenceWarrant` in the *target epistemic inquiry* with sourced evidence for that bridge proposition, and a distinct supported target `transferWarrant` using that bridge as a declared premise. The original source warrant must remain supported for the *transfer route* to qualify.

This is a **record-level integrity requirement**, not verification that a bridge premise is empirically true or that the inference is deductively valid. Its substantive evaluation belongs to a reasoning engine or investigator. Not all useful transfer arguments reduce to precisely one assumption: additional premises and alternative explanations can be added without ontology changes. If this simple review schema proves insufficient for real papers, extend the opt-in policy based on competency failures instead of hard-coding model families.

## A defeater must identify its target

An objection directed at the source-to-target transfer should not defeat the source result or an independently supported target conclusion. The existing `guardianChallengeWarrant` relation names the *particular* inference under challenge. The optional profile regards an explicitly open objection as a barrier only when it is aimed at the selected inference used to claim readiness, rather than as a global ban on all further reasoning.

If a bridge fails or is unassessed, the attempted transfer is left `challenged` or `unresolved` as appropriate. No assertion of `¬P` follows from this. If new independent target evidence later supports `P`, the target can receive independent support while the original transfer remains challenged. This is a stricter epistemic check than whether the final answer is right.

## Competency matrix — four decisive cases

| Case | Expected distinction | Synthetic fixture / test |
|---|---|---|
| A feature differs but the material mechanism is robust | Supported **transfer path** can be ready for human review even though applicability contexts differ; source/bridge/target warrants must be sourced. | `contextual-applicability-robust.ttl` and tests for missing/defeated bridge. |
| Necessary condition unexamined | Retain original inference; target transfer and independent support remain `unresolved`, review on hold. | `contextual-applicability-unseen.ttl`. |
| Required bridge explicitly challenged | Transfer path loses review readiness, but no conclusion is inferred false and source inference is preserved. | Adversarial modifications to bridge/source/target warrants, including targeted defeaters. |
| Independent evidence later supports the same target proposition | Original transfer remains `challenged` and explicitly objected to, yet a **different sourced target warrant** supports the conclusion; reviewed independently. | Synthetic novel-engineering follow-up test `test_independent_target_evidence_supports_same_conclusion_with_challenged_transfer`. |

A fifth synthetic finance test keeps separate target-case assessment from original valuation and includes missing-source, wrong-inquiry, contradictory-status and counterargument cases. The tests include a hierarchy extension that a new paper can introduce without editing EFFO's TBox.

## Limits and design decisions

- The profile creates **no new global OWL class, property, property chain, import or equivalentClass axiom**. It is scoped to explicitly typed local review records. It is not a new populated economic knowledge graph.
- SHACL checks *record-level documentation*: matching propositions and inquiry contexts, identifiable premises and source versions, and located objections. It cannot establish causal transportability, source independence, the truth of propositions, or theorem soundness.
- The bridge is intentionally a *proposition with an attributed warrant*, not a rule automatically inferring scientific truth. A future paper might use other proof systems, qualitative inferences or sensitivity analyses; additional methods may coexist.
- `ready-for-human-review` does not mean the original or target inference has been scientifically certified; it means the selected justification pathway is documented sufficiently for a reviewer to evaluate it. A reviewer may still reject it.
- Both the ontology and the review profile operate under different semantics. Missing RDF facts cannot be interpreted as false under OWL's open-world reasoning. SHACL can require declared records *only when the user opts into this specific workflow*.
- No full test on held-out, real new papers or LLM baseline has been conducted. Evaluate those separately with non-entailment controls, domain-shift examples and blinded expert review.

## Acceptance procedure

1. In a repository checkout run `python -m pytest -q tests/test_contextual_applicability_review.py` with `requirements-dev.txt` installed. The test compares local SPARQL/property checks with real pySHACL where installed.
2. Confirm both GitHub workflows after uploading, including unified evidence. The full repository reasoning and tests are a separate acceptance step.
3. Preserve old versioned ontology files and previous acceptance locks. Do **not** add this profile to default imports or validation scans merely because it exists.
4. If a real unseen paper exposes a missing *general* relation, propose a small ontology increment with a supporting competency question before editing EFFO's TBox.

### References

1. Jennifer Nagel (2014), *Knowledge: A Very Short Introduction*, Oxford University Press, Chapters 4–7.
2. Peter Godfrey-Smith (2021), *Theory and Reality: An Introduction to the Philosophy of Science*, second edition, University of Chicago Press, Chapters 3, 10–13, particularly §13.4.
