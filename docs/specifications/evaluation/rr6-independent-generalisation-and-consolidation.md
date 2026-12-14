# RR6 — Final independent generalisation and architectural consolidation

**Stage:** RR6 final research-evaluation readiness, `rr6-alpha.1`.  **Production TBox changes:** none. **Application KG created:** none. **Independent paper gold or scientific results shipped:** none. **Scientific release:** pending external evidence and human audit.

## Scope: the ontology, its reasoning software, and what is actually being evaluated

EFFO is an ontology with reusable semantics for entities, activities, relations, descriptions, models, propositions, evidence, and contexts. The example RDF datasets supplied by G and RR tests are *application ABoxes*, not ontology population. RR6 does not introduce new economic classes or a new truth predicate. It evaluates whether existing semantics and explicit application-scoped rule mechanisms can represent and reason about independently selected, previously unfamiliar problems. A successful evaluation requires both **meaning preservation** and **correctly qualified formal conclusions**; a mere isomorphic network path is insufficient.

The RR1–RR5 interfaces remain optional. The RR6 software does not edit their ontology axioms, overwrite a README, build a populated scientific KG, parse paper PDFs, identify causal mechanisms from text, or modify external source graphs. RR6 uses an existing **G8/G10 track** for independently supplied G5/G7 formalised RDF and a separate **RR2–RR5 cross-stack track** for scoped referent interpretation, guarded composition and epistemic partitioning. Each has its own error analysis. Do not call a G8-only result a successful RR1–RR5 evaluation.

In keeping with Nagel, *Knowledge: A Very Short Introduction*, having a formal proof or an authentic source does not by itself suffice to establish knowledge. Following Godfrey-Smith, *Theory and Reality*, a model-relative conclusion and a successful structural analogy are not automatically empirically adequate or causal. Evidence, alternative explanations, scope and potential defeaters stay inspectable.

## Stage 0 — Upload prerequisites

Commit **RR5 first** if the live repository does not yet contain `ontology/profiles/effo-ontology-kg-readiness.ttl` and `scripts/rr5_kg_readiness.py`. Then add the RR6 overlay. `scripts/g8_independent_research.py`, `scripts/g10_final_acceptance.py` and `tools/owl-validation` must also be present in the complete checkout. Do not freeze the partially reconstructed local workspace or an uncommitted overlay as an independent research baseline.

## Stage 1 — Engineering acceptance, not external science

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_ief*.py tests/test_rr*.py \
  tests/test_g3_epistemic_audit.py tests/test_g4_contextual_transfer.py \
  tests/test_g5_structural_generalisation.py tests/test_g6_unseen_evaluation.py \
  tests/test_g7_assumption_discovery.py tests/test_g8_independent_research.py \
  tests/test_g9_integrated_reasoning.py tests/test_g10_final_acceptance.py
python -m scripts.rr6_final_acceptance engineering --root . --strict \
  --output validation-results/rr6-engineering.json
```

`engineering_passed_full_inventory` only indicates that a complete checkout passed this tool's static ontology-profile/import checks, inherited RR5 partition contract and regression acceptance separately executed in CI. It is **not** a full OWL 2 DL reasoner run or a research-paper generalisation result. The existing G10 workflow includes a selected modular HermiT check; independent RR5-profile and complete import-closure OWL 2 DL coherence should also be recorded before a scientific release.

For reproducibility-only engineering baselines, CI executes:

```bash
python -m scripts.rr6_final_acceptance freeze --root . \
  --output validation-results/rr6-engineering-freeze.json
python -m scripts.rr6_final_acceptance verify --root . \
  --freeze validation-results/rr6-engineering-freeze.json
```

An engineering freeze has `purpose: preselection_semantic_freeze` and no preregistered research policy. **It cannot be submitted as scientific acceptance.** All files under ontology/, constraints/, scripts/, tests/, docs/specifications/, selected OWL tooling, workflows and pinned dependencies are hashed. Source addition, deletion or revision invalidates the fingerprint. A separate external challenge directory is excluded so paper selection can occur later without rewriting the ontology.

## Stage 2 — Pre-register before choosing the held-out works

**Do not use the authored fixtures as research gold.** An external study first defines its intended question, selection strategy, minimum success criteria, ambiguity and abstention policy, adjudicators, baseline and ablation plan. A blank policy template is supplied in `docs/specifications/evaluation/rr6-preregistration-template.json`; **replace its placeholder time and study ID before using it**. Keep the completed policy in `independent_challenges/` outside the TBox, before independent paper selection:

```bash
python -m scripts.rr6_final_acceptance freeze --root . \
  --preregistration independent_challenges/rr6-preregistration.json \
  --output independent_challenges/rr6-scientific-freeze.json
```

The research freeze binds **both** the semantic execution surface and the preregistered study-wide scoring thresholds. A case-specific G10 protocol may later bind the selected G8 manifest but **must retain those thresholds**. The freeze must come from a clean committed checkout. Metadata timestamps and SHA-256 hashes protect internal consistency; they cannot establish that a human truly registered the policy on that date. Keep an externally verifiable custody record.

## Stage 3 — Independent selection and research source custody

An **external selector** chooses at least six distinct papers, with two from each broad group: economics, finance and nonfinancial research, including genuine cross-domain combinations where available. These numbers are pragmatic *benchmark inclusion criteria*, not axioms about science or the world. Include at least one new theoretical mechanism, contrary evidence, unresolved question and misleading analogy. A paper previously used in EFFO vocabulary engineering, example fixtures, tuning or prompt development is not eligible as a blind holdout. Archive de-duplication and contamination checks.

Source documents go under `independent_challenges/papers/` and are bound by byte-level SHA-256, source identifier, URL, version, passage locator and primary domain group. RR6 rejects duplicate source bytes, invalid hashes, missing or escaping files, absent negative controls and unqualified claims of independence. It records separate selector, formaliser and adjudicator identities. These declarations are not cryptographic proof of independence; a human auditor still must check access logs and conflicts of interest.

Select **after** the RR6 scientific freeze. Then formalise each case in independently authored RDF without exposing gold outcomes to the engine. Freeze G8 inputs and RR6 cross-stack inputs. Distinguish three evaluation tiers:

- **Tier A: independently supplied formal RDF** — tests ontology/rule inference, not PDF extraction.
- **Tier B: external team formalises unfamiliar papers into RDF** — separately measures semantic fidelity and ontology mapping cost.
- **Tier C: paper-to-RDF end-to-end** — requires an actual, separately evaluated extraction system; *not implemented by RR6*.

The intended high-level questions span relative comparisons, scopes and time, institutional relations, processes, mechanisms, rival explanations, and referent identification. Do not hard-code special-paper subclasses or global causation rules to improve a benchmark score.

## Stage 4 — Blind predictions, then unseal the gold

For **G5/G7** use the existing G8 runner, which deliberately takes no gold argument at prediction time:

```bash
python -m scripts.g8_independent_research predict --root . \
  --manifest independent_challenges/g8-manifest.json \
  --output independent_challenges/g8-blind-prediction.json
```

For **RR2–RR5**, prepare an independently authored RR6 cross-stack manifest; each case provides a scoped interpretation TriG, review TTL, composition TTL, RR5 partitioned TriG and RR5 role-contract JSON, with optional independently authored G5 rule TTL. All inputs are under `independent_challenges/cases/`. The manifest lists SHA-256 fingerprints for each input. Predict without loading gold:

```bash
python -m scripts.rr6_blind_stack predict --root . \
  --freeze independent_challenges/rr6-scientific-freeze.json \
  --manifest independent_challenges/rr6-stack-manifest.json \
  --output independent_challenges/rr6-stack-blind.json
```

The cross-stack output reports `guarded_composition_candidate`, `structural_composition_candidate` or `review_required` for each explicitly identified composition, plus RR5 partition warnings. These are **review dispositions**, never truth values about world events. No raw world triples are generated or adopted. Independent annotators seal exact acceptable outcomes, negative controls, source locators, competing interpretations and semantic-fidelity judgements before prediction is unblinded. Do not derive the gold from the engine output (the unit tests use such a circular fixture *only to test the scoring adapter*).

After the blind prediction and an external record of its sealed hash, score separately:

```bash
python -m scripts.g8_independent_research score --root . \
  --manifest independent_challenges/g8-manifest.json \
  --prediction independent_challenges/g8-blind-prediction.json \
  --gold independent_challenges/g8-independent-gold.json \
  --output independent_challenges/g8-score.json

python -m scripts.rr6_blind_stack score --root . \
  --freeze independent_challenges/rr6-scientific-freeze.json \
  --manifest independent_challenges/rr6-stack-manifest.json \
  --prediction independent_challenges/rr6-stack-blind.json \
  --gold independent_challenges/rr6-stack-independent-gold.json \
  --output independent_challenges/rr6-stack-score.json
```

RR6's `external` gate additionally calls the existing **G10** external evaluator, replays G8 and RR6 cross-stack predictions from frozen inputs, checks the six-source / three-group selection attestation, verifies preregistered thresholds and computes group-level exact metrics with Wilson intervals. Supply a completed G10 case-specific preregistration and external-review file tied to the selected manifest. See `python -m scripts.rr6_final_acceptance external --help`.

**Partial reporting rule:** G8/G10 without the RR2–RR5 cross-stack track is labelled `partial_documentary_evidence_g5_g7_only`. Even if the combined documentary checks pass, the strongest possible automatic status is `documentary_thresholds_met_manual_audit_required`. **It is never a machine-issued scientific certificate.** The external evaluator never resolves source semantics, independent reviewer identity, empirical causality or theoretical applicability by itself.

## Stage 5 — Independent adjudication, ablations and release

Record separately (a) referent/entity/proposition mapping quality, (b) rule extraction/induction versus supplied rules, (c) valid conditional inference, (d) unsupported world-claim rate, (e) G3 warrant and defeater fidelity, (f) context and source-version mismatch, (g) ambiguity/abstention, (h) RR5 KG-readiness with no world-fact promotion, and (i) failure to represent a novel mechanism **without changing the TBox**. Publish domain-by-domain counts, errors and confidence intervals, including missing/unknown cases, not just pooled accuracy.

The preregistered baseline and ablation plan must be executed separately: compare to RDF/RDFS-only reasoning on exactly the same inputs, then remove context matching, witness selection, warrant review, RR4 dependency checks and RR5 partitions in turn. Report whether reductions in false positives genuinely come from a mechanism rather than hand-written fixtures. The current RR6 Python gate records these plans, but does **not** run an independent baseline or ablation study itself. Full scientific release remains pending those studies and external audit.

At the end, an independent reviewer inspects evidence custody, source authenticity, pre-registration chronology, case representability, expert disagreements, provenance and reasoning correctness, independent HermiT/OWL DL coherence, and any benchmark tuning history. If the ontology is changed *after* observing an external failure, that yields a new version of the model and requires a **new separately held-out test**. Do not quietly re-score the old benchmark as though the updated ontology were frozen in advance.

## Implemented engineering evidence and explicit limits

- `scripts/rr6_final_acceptance.py`: semantic freeze, reproducibility verification, RR5 profile/import check, independent-selection documentary contract, G8/G10 integration and per-group scores.
- `scripts/rr6_blind_stack.py`: independent-input RR2–RR5 blind run and separate post-unsealing symbolic scoring; no TBox writes.
- `tests/test_rr6_final_acceptance.py`, `tests/test_rr6_blind_stack.py`: **author-created** protocol, tampering and interoperability tests, not real independent papers.
- `.github/workflows/rr6-final-independent-readiness.yml`: no-skip regression and complete-checkout engineering freeze. **No external gold or real research findings included.**

No RR6 scoring assertion is evidence that the scientific content of a paper is *true*. The ontology must remain general even if independent evaluation shows it cannot yet handle some new mechanism. That failure is informative and should be recorded.
