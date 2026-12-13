# G7 — Open-world abductive diagnostics for structural generality

**Status:** experimental; synthetic authored evaluations only.

## Scope and motivation

G1–G6 provide scoped deduction, reviewed transfer, conjunctive structural matching and a benchmark infrastructure. G7 asks a different question: **if a reusable pattern almost matches an unfamiliar application, which explicit grounded premises would have to be established before a proposed conclusion could be licensed?** This is assumption discovery from a *supplied* library of abstract symbolic rule patterns. It is not autonomous learning of scientific laws or conversion of published assertions into facts.

## Contract

1. Each candidate is tied to one named model, application, context and structural rule.
2. Candidate missing premises are grounded from existing matched variables; speculative new entities are prohibited.
3. At least one observed scoped premise is required. Missing evidence is neither falsity nor refutation.
4. No candidate premise or consequent is asserted into the original RDF graph.
5. No claimed general entailment, causal truth or new OWL class/property follows from a near match.
6. Explicit G5 predicate alignments can be reused **only** when their guarded, application-specific review is satisfied.
7. G7 does not interpret paper text, infer whether an argument is valid, or decide if an abductive explanation is scientifically warranted.
8. Repeated structures across domains are evidence of possible **formal reuse**, not evidence that the same real-world mechanism holds.

## Usage

```bash
python -m pytest -q tests/test_g7_assumption_discovery.py
python -m scripts.g7_assumption_discovery --input tests/fixtures/evaluation/g5_unseen_supply_chain.ttl --output validation-results/g7-gap-review.json
```

The CLI reads Turtle test/application graph(s), emits read-only JSON candidate questions, and leaves asserted data unchanged. For future independent evaluation, have external annotators pre-register source interpretation, expected missing assumptions, valid and invalid transfers, then compare G7 outputs blindly. Publish precision, recall, abstentions, semantic fidelity, and disagreements with expert labels, separately from internal fixture results.

## Philosophical alignment

From Nagel's *Knowledge*, preserve the distinction between explanatory coherence, justification and knowledge. From Godfrey-Smith's *Theory and Reality*, distinguish formal model consequences from evidence, observations, and the changing interpretation of theories. No universal philosophical epistemology is imposed as an OWL axiom.

## Next genuine generalisation gate

Evaluate on independently selected, previously unseen research papers and unfamiliar domains with pre-registered semantic annotation. A passing authored regression suite must never be presented as proof of scientific transfer or paper-understanding competence.

## Target question grounding (G7 extension namespace)

G7 does not create anonymous hypothetical entities to fill missing edges. When a desired conclusion contains variables not bound by observed premises, declare a question in the disposable application graph:

```turtle
@prefix g7: <urn:effo:g7:> .
@prefix g5: <urn:effo:g5:> .
@prefix : <urn:my-evaluation:> .

:question a g7:TargetQuestion ;
  g7:forRuleApplication :rule_use ;
  g7:variableBinding :bind_x, :bind_z .
:bind_x g7:variable :variable_x ; g7:value :already_identified_entity_A .
:bind_z g7:variable :variable_z ; g7:value :already_identified_entity_C .
```

The variables must be variables of the selected G5 structural rule, and values must denote identified RDF terms. Questions are bound to the selected rule application. An invalid explicitly declared question is rejected rather than silently broadened. The example fixture `tests/fixtures/evaluation/g7_target_question.ttl` is executable; its generated URIs and facts are hypothetical, not empirical records.

An answer says: *this already-specified premise would be required to complete a proposed inference under this rule*, not *this premise holds*, *the consequent is true*, or *the rule is a justified model of the domain*.
