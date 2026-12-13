# G8 — Independently assessed unseen-research competency protocol

## Scope and epistemic boundary

G8 tests the *existing* G5 structural rule matcher and G7 grounded missing-premise diagnostics against externally formalised, preregistered problems. It adds **no** EFFO classes, axioms or unconditional real-world facts. G8 is deliberately not an LLM paper parser, a causal theorem prover, a source-authenticity verifier, or automatic scientific truth adjudication.

A paper's assertions, mathematical model, empirical observations, premises actually adopted by the researcher, and scope of validity are distinct. This follows the methodological cautions of Jennifer Nagel (*Knowledge: A Very Short Introduction*) and Peter Godfrey-Smith (*Theory and Reality*): formal entailment is not knowledge, model applicability is not empirical truth, and lack of entailment is not falsehood.

## Workflow

1. An **external curator** selects an unfamiliar set of papers after freezing the EFFO implementation. Record publication links, source versions, inclusion/exclusion rules and selection timestamps. Keep any development/pilot papers separate from held-out sources; label repeated or previously encountered papers as contaminated.
2. Independent subject annotators formalise claims, assumptions, contexts, support/refutation and alternative interpretations as **application RDF**. They may mark passages unrepresentable or ambiguous. Human reviewers assess semantic fidelity to the original source, and sign off before the prediction stage. They must not introduce new production TBox terms to force a result.
3. Write `manifest.json` specifying a unique case ID, human source identifier/URL, label(s), formalisation role, review status, RDF file path and SHA-256 for every case, plus SHA-256 of the pre-frozen G5/G7 Python engines. Freeze and publish the manifest hash before running predictions. Keep actual gold responses separately inaccessible to the prediction runner.
4. Execute G8 `predict`. This runs the existing G5/G7 tools **without reading gold**. Outputs preserve application scopes and distinguish candidate conclusions, warranted conditional results, proposed missing premises, rejected applications and abstention.
5. Independently adjudicate a `gold.json` with the exact same case identities and input hashes. Include expected and forbidden **scoped** conclusions, appropriate proposed assumptions and failure/unknown cases; the gold header must declare reviewer ID and annotation protocol. Run G8 `score` only after predictions have been frozen.
6. Report precision/recall separately for candidate consequences, warranted conditional consequences and abduction; count forbidden conclusions and abstentions. Track representation fidelity, papers needing schema additions, source leakage, expert disagreement, missing citation evidence, runtime and domain coverage **outside** this scorer. Avoid presenting a metric from authored fixtures as generalisation to arbitrary new papers.

## Commands

```
python -m scripts.g8_independent_research predict --root . --manifest research-holdout/manifest.json --output validation-results/g8-prediction.json
python -m scripts.g8_independent_research score --root . --manifest research-holdout/manifest.json --prediction validation-results/g8-prediction.json --gold research-holdout/independent-gold.json --output validation-results/g8-score.json
python -m pytest -q tests/test_g8_independent_research.py
```

Inputs, source PDFs, individual records, gold annotations and KG instances belong in a **separate independently curated evaluation dataset**, not the authoritative TBox. A manifest's declared reviewer independence is metadata, not independently verified authorship. Human semantic fidelity assessment is required before making scientific claims.

## Release gate

G8 engineering acceptance: all G1–G8 targeted regressions and CI checks pass; no input mutations or ontology vocabulary edits; exact version bindings; negative controls retained. **Scientific generalisation remains unassessed until independent, held-out, paper-level source selection, annotations and scoring are completed.** An unrepresentable problem must be recorded as unsupported, not silently discarded.
