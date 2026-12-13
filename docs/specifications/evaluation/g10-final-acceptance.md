# G10 — Final acceptance of EFFO's general reasoning programme

**Release classification:** G10 is a read-only evaluation and evidence gate. It is **not** a new ontology domain or production TBox. The programme is **engineering-testable** but **scientific acceptance remains open** until independent, preregistered held-out research has actually been evaluated and externally audited.

## Philosophy and engineering commitments

- **Knowledge is not an asserted datum or a valid proof alone.** Jennifer Nagel, *Knowledge: A Very Short Introduction*, particularly the treatment of Gettier problems (chapter 4), testimony (chapter 6), and contextual standards (chapter 7), motivates distinguishing attribution, justified conditional inference, human assessment, and claims to knowledge. G10 does **not** choose a single philosophical definition of knowledge as an OWL axiom.
- **Scientific transfer is fallible and model-dependent.** Peter Godfrey-Smith, *Theory and Reality*, second edition, chapters on evidence and induction, scientific frameworks, models, and explanation/causation, motivates separating formal consequence from explanation, causal identification, observation and scientific truth.
- **Generalisation does not mean a new domain class for every paper.** EFFO should recognise reusable *patterns* in unfamiliar problems; it should also identify which assumptions, source versions, model contexts and warrants are required before making conditional inferences.
- **Ontology ≠ knowledge graph.** EFFO defines reusable semantics. Extracted facts, asserted claims, review records, counterfactuals, and qualified KG exports are application data. G10 makes **zero** production ontology changes and does not accept a graph query as proof of a novel entailment.
- **No false closure.** An unproved, underdetermined or unrepresentable scientific problem should be reported as unknown, unsupported or a failure—not patched with ad hoc universally asserted axioms.

## G10 two-part acceptance decision

**Part A — Engineering gate:** automated. The new `scripts/g10_final_acceptance.py engineering` runs the actual G3, G4, G5, G6, G7 and G9 mechanisms on existing evaluation fixtures, checks scoped inference sensitivity to premise withdrawal, verifies noninterference of unadopted information, checks qualification in all five named graphs and lossless TriG export/import, rejects promotion of reified conclusions to unqualified fact triples, and runs the prior G6 authored adversarial suite. The GitHub CI additionally requires G0–G10 Python regressions without skipped/failed/xfail cases, the full static baseline inventory and G2 independent modular HermiT selection. **CI evidence must be examined; this document does not assert that CI has run.**

A local *partial* stage is explicitly labelled `engineering_subset_passed`. Passing on the complete checkout is `engineering_passed_full_inventory_present`, **but not proof that all OWL unions are coherent, nor proof of scientific generalisation**. The companion CI checks additional integrity obligations.

**Part B — Scientific gate:** separately conducted on genuinely independent research problems. External annotators first choose unfamiliar papers, identify source version and locator, articulate competency questions and formalise arguments without access to intended EFFO answers. An independent adjudicator records the meaning-preservation judgement and gold positive/forbidden conclusions. The G8 manifest, code hashes, RDF inputs and G10 score thresholds are frozen **before** blind prediction. The prediction tool runs **without gold**. Subsequently G8 scores the submitted predictions, and G10 `external` independently replays the frozen prediction, verifies all evidence hashes, source/domain diversity, semantic-review declarations, contradictory gold, unexpected forbidden conclusions, precision/recall, abstentions and preregistered thresholds.

**No automatic scientific certification:** G10 can output only `documentary_thresholds_met_manual_audit_required` or `scientific_evidence_not_accepted`. A separate human or institutional auditor must verify authorship, selection independence, preregistration chronology, correct formalisation, fidelity to source texts, gold annotations and any significance/uncertainty of measured results. Merely supplying metadata claiming independence never establishes it. Scientific truth, causal identification and general transfer competence are **not** established by passing authored tests.

## Seven benchmark families carried forward from the evaluation programme

| Family | What independent reviewers must record |
|---|---|
| Unseen paper | Representability without TBox changes, semantic fidelity, and failures/unsupported items |
| New derivation | Newly inferred conclusion, explicit premises, proof witness, negative/forbidden outcomes |
| Disagreement | Distinct source claims and evidence; no silent forced consensus |
| Interdisciplinary | Contextual transfer across several independent source/domain combinations and unfamiliar worlds |
| Revision | Premise and evidence withdrawal, alternative proof support, change of context or source edition |
| Interoperability | Identifiable mapping losses and provenance-preserving KG output; compare against FIBO/XBRL *only on matched tasks* |
| LLM-to-KG | Extraction precision/recall on independently annotated texts; quarantine candidate statements and source locators |

G10's current software mainly tests conditional graph and reasoning outputs of G1–G9. It **does not** directly score independent FIBO/XBRL round-trips, automatic PDF-to-ontology paper interpretation, numeric and causal solver correctness or the LLM-to-KG track. Such gaps must remain explicit in a scientific release report; do not silently claim that all seven families were independently exercised.

## Files delivered

- `scripts/g10_final_acceptance.py` — read-only `engineering` and `external` CLI; no network or ontology writes.
- `tests/test_g10_final_acceptance.py` — authored positive and adversarial engineering/protocol tests. Tests using fictional documents and mock reviewer identities are **not** independent gold.
- `.github/workflows/g10-final-acceptance.yml` — repository-wide Python, static-inventory and HermiT acceptance with uploaded evidence.
- This specification. Existing README, ontology, shapes, registry, models, mappings and results are not changed by this overlay.

## Apply and run from the repository root

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_g10_final_acceptance.py
python -m scripts.g10_final_acceptance engineering \
  --root . --strict-repository \
  --output validation-results/g10-engineering.json
```

The `--strict-repository` command **must not** be run in a staged subset. For local analysis in a partial directory, omit `--strict-repository` and read the `scope` field rather than interpreting its success as full-repository validation.

Full GitHub CI also runs G0–G10 tests, source inventory and HermiT; the G10 CLI alone does **not** execute every test or OWL profile.

### Independent holdout procedure

1. Select genuinely new research problems by **external** reviewers. Record source edition, URL, page/section locator and whether the work is an article, working paper or report. Do not use authored G1–G10 fixtures as blind gold. Formalisation errors must be separately annotated.
2. Create G8 `manifest.json` containing frozen engine hashes, per-case input paths and hashes, an independence declaration and `frozen_at_utc`. Review each paper's formalisation and set its G8 metadata accordingly.
3. Register a **separate** `g10-protocol.json` whose `protocol_id` and `manifest_sha256` agree with G8 and whose `registered_at_utc` precedes the G8 freeze. Define `thresholds` for **all three** G8 output families (`candidate_conclusions`, `conditional_results`, `assumption_hypotheses`) and `maximum_abstention_fraction`. Threshold values 0–1 or `null` (if not applicable); both thresholds cannot be null for any one family. Forbidden entailment limit is **zero**. The chosen thresholds are part of the research protocol, not new OWL axioms.
4. Generate G8 `prediction.json` using the isolated prediction step, with gold inaccessible. Have human adjudicators separately create a G8 `independent_gold` JSON containing `forbidden_conclusions` and proof of independent annotations. In the review metadata, provide distinct formaliser and reviewer identities, semantic assessments for **every** case, precise source locators, conflict-of-interest declaration, and a pointer to the independently inspectable review trail.
5. Save `g10-review.json` with `schema_version: 1`, `gate: "G10"`, `manifest_sha256`, `prediction_sha256`, `gold_sha256`, `protocol_sha256`, `external_formaliser_id`, `external_reviewer_id`, `semantic_fidelity_review: "completed"`, `reviewer_conflict_of_interest: "none_declared"` or `"disclosed"`, `independence_evidence_location`, and a `case_reviews` array with `id`, `meaning_preserved` (Boolean), `source_locator`, and `review_notes`.
6. Execute:

```bash
python -m scripts.g10_final_acceptance external \
  --root . \
  --manifest holdout/manifest.json \
  --prediction holdout/prediction.json \
  --gold holdout/gold.json \
  --protocol holdout/g10-protocol.json \
  --review holdout/g10-review.json \
  --output validation-results/g10-external-evidence.json
```

G10 recalculates G8 prediction using the hash-locked G5/G7 code and inputs; forged prediction rows are rejected. It separately checks scoring against gold and rejects contradictions and post-freeze score policies. It also **rejects synthetic research cases** as scientific acceptance evidence. At least two independently sourced works and two domain labels are required at the software evidence gate; paper selection and the degree of interdisciplinarity still require substantive human assessment.

## Release criteria and what a pass means

- **Engineering acceptance**: all declared full-checkout regressions pass, no skips or known failing tests, static inventory has no blocking errors, selected HermiT competency checks pass, qualified KG exports preserve context/provenance and do not assert hypothesis or model consequence as world truth.
- **Candidate scientific evidence**: reproducible holdout scoring meets frozen precision, recall and abstention thresholds, zero forbidden positive consequences, zero semantic-fidelity failures and source/version/identity checks; clearly account for all unsupported cases, negative controls, and false positives.
- **Independent external scientific audit**: someone other than the development evaluators verifies that selection, formalisation, gold annotation, chronology, reviewer independence, external validity and statistical uncertainty meet the preregistered scientific standards. A separate sign-off is needed; software does not make this decision.

**Current decision:** EFFO is still alpha, and the independent scientific validation programme is **pending**. Completing the G10 implementation ends the *planned development stages*, not the need for independent validation or an unrestricted claim to reason correctly about any possible unseen scientific question.
