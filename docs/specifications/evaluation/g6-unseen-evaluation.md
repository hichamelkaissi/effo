# G6: structural transfer stress testing and independent unseen-paper protocol

**Scope:** Evaluation tooling only. This overlay deliberately introduces **zero** production OWL/TBox classes or properties and requires no edits to G1–G5 code. The `urn:effo:g5:` fixture vocabulary is an experimental application convention, not a universally asserted ontology axiom.

## Scientific claim boundary

G1 provides model-scoped finite propositional deduction; G2 uses paper-attributed but **evaluator-authored** finite Horn abstractions; G3 audits epistemic records; G4 introduces reviewed conditional cross-model transfer; G5 supports application-scoped conjunctive structural matching. G6 tests G5's behaviour on generated graph structures and provides a separately scored external-paper challenge interface. **It does not show automatic understanding of unseen paper prose, ontology-free induction of formal scientific theories, scientifically justified causal transfer, or an independent expert benchmark result.**

The guiding methodological principles are: distinguish knowledge from justified/defeated belief (Nagel, *Knowledge: A Very Short Introduction*); distinguish scientific models, observations, hypotheses, assumptions and evidence (Godfrey-Smith, *Theory and Reality*); retain revisable contexts; never treat a model consequence as established world truth. A repeated structural shape is a hypothesis of applicability, not confirmation.

## Authored synthetic track

From the repository root:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_g6_unseen_evaluation.py -o xfail_strict=true
python -m scripts.g6_unseen_evaluation --seed 20261213 --strict --output validation-results/g6-structural-stress.json
```

The seeded fixture generator synthesises *new* IRI names in eight domain labels without adding domain classes. It uses one generic two-premise Horn pattern, with negatives for reversed direction, removed information, misplaced application, renamed-but-unmapped property, context mismatch and challenged or incomplete warrants. An independent enumerated directed-path oracle scores exact subject/object pairs. Report precision and recall **only on this authored finite test**, including all negative cases. The name `unknown_domain` demonstrates name-insensitive matching, **not** comprehension of an unknown research domain.

The experiment intentionally exercises *fixed* generic rules; it does not induce valid rules from papers. Missing information means unknown/not derived, never false. Evidence and review are external to structural shape and must be considered by the Guardian. No inputs or authoritative ontology files are mutated.

## Separate independent-paper challenge (not automatically completed)

1. Freeze the ontology version, G1–G5 evaluator version, G6 code and the evaluation protocol. Record commit SHA, Python and dependency lock, benchmark pre-registration hash and source identifiers. Select **previously excluded, independently authored** papers in economics, financial science and unfamiliar non-financial disciplines; do not tune the ontology against evaluation papers after selecting them.
2. Have experts independently annotate paper-level claims, model assumptions, scopes, observational status, source versions, provenance, possible defeats and target competency questions. Treat a published paper's conclusion as *attributed*, not true by default. Distinguish claims actually found in the article from test-engineer-added hypothetical bridges.
3. Produce application RDF in an **independently reviewed** encoding procedure, using EFFO's existing semantics and relevant opt-in extension vocabulary. Record how much manual RDF authoring, predicate mapping and rule authoring was necessary. The presence of an authored structural rule is **not** autonomous rule discovery.
4. Freeze the challenge Turtle file and original source reference. Run predictions **before opening independent gold annotations**:

```bash
python -m scripts.g6_blind_challenge predict \
  --input independent-paper-case.ttl \
  --output validation-results/g6-paper-prediction.json \
  --source-id paper-doi-or-stable-reference \
  --preregistration-sha256 <64-character-hex-digest>
```

5. An external reviewer/adjudicator creates a separate gold JSON (template below), with the exact input hash from prediction and preregistration hash. Record reviewer ID, annotation method, source-text locators, positive, negative, forbidden and explicitly unknown expectations. Independent adjudication is **not cryptographically established** by the metadata and must be audited separately.
6. After unsealing the gold file, run:

```bash
python -m scripts.g6_blind_challenge score \
  --prediction validation-results/g6-paper-prediction.json \
  --gold independent-gold.json \
  --input-sha256 <frozen-input-sha256> \
  --preregistration-sha256 <frozen-protocol-sha256> \
  --output validation-results/g6-paper-score.json
```

The scored output checks exact scoped IRIs and separates *candidate* from *warranted conditional* results. Literal-valued conclusions, semantic-equivalence scoring and human semantic-fidelity adjudication are deliberately outside this minimal machine-scored protocol; do not silently count them as failures or successes. Gold annotation only reports the reviewer-declared independence, not proof of independence.

### Gold annotation schema (illustration only; not an independent gold dataset)

```json
{
  "schema_version": 1,
  "mode": "independent_gold",
  "source_id": "paper-doi-or-stable-reference",
  "reviewer_id": "independent-reviewer-identifier",
  "annotation_protocol": "versioned annotation instructions and source locators",
  "adjudication_status": "independently_adjudicated",
  "input_sha256": "same 64-character digest as prediction",
  "preregistration_sha256": "same 64-character digest as prediction",
  "human_semantic_fidelity": "not_assessed",
  "candidate_conclusions": [
    {"application": "urn:app", "predicate": "urn:relation", "subject": "urn:a", "object": "urn:b"}
  ],
  "conditional_results": [],
  "forbidden_conclusions": []
}
```

### Required reporting for the independent phase

Report sampling rationale, blinded evaluation procedure, independence audits, number of papers, novel-domain representation rate, expert semantic-fidelity distribution, unsupported cases, rates of manually authored bridges and rules, newly required terms, exact inferential true/false positives, missing assumptions, forbidden real-world promotions, attribution/source-version errors, uncertainty, time and memory. Compare with at least one baseline (e.g. representation-only queries with no structural deduction) on the **same cases**. Declare that this stage is `unassessed` until these data actually exist.

## Installation/compatibility

Add the ZIP contents to the repository root preserving paths. This overlay expects `scripts/g5_structural_generalisation.py` already present and `rdflib`, `pytest` installed by `requirements-dev.txt`. Tests call the actual G5 script (no mock). The CI workflow invokes both G5 and G6 tests to reveal incompatibilities. It does not commit to GitHub or rewrite the README.

## Scope safeguards and limitations

- Open-world reasoning: not derived does not imply false.
- Explicit structure alone does not justify a causal, legal, economic or physical transfer.
- Warrant challenges prevent automatic promotion; a source assertion is not automatically a premise.
- Model, application and contextual alignment are essential; never globalise a source-specific predicate match.
- The synthetic scoring oracle checks the pattern semantics, not empirical correctness of the pattern.
- G6 produces research-assessment artefacts and application KG candidate information; EFFO remains an ontology, not an application-specific populated KG.
