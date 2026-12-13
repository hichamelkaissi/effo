# G3: Epistemic reasoning and evidence-accountability pilot

Baseline examined: G2 branch `main`, commit `01723b3080edbec32c2c3b2765ce9d69c2b1ebb4` (13 December 2026).

## Scope

G3 reuses EFFO's existing Epistemic Guardian and Epistemic Evaluation ontology. It adds **no new ontology classes, OWL axioms, property bridges, or global status inference**. Its independent, disposable synthetic RDF fixture is for validation only, not an EFFO instance graph for publication.

The read-only audit checks: attributed assertions and source versions; verification separated from truth; explicit, context-specific warrants; recorded challenges; evidence-dependence declaration; competing assessments; and non-destructive review revision. It reports contract violations and review warnings, *not* epistemic correctness or universal knowledge.

Philosophical basis: Jennifer Nagel, *Knowledge: A Very Short Introduction*, especially Gettier, internalism/externalism, and context; Peter Godfrey-Smith, *Theory and Reality*, especially evidence/induction, theories/frameworks, explanation/causes and scientific realism. Neither text authorises a universal OWL rule from testimony, evidence or verified provenance to truth.

## Execution

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_g3_epistemic_audit.py
python -m scripts.g3_epistemic_audit --input tests/fixtures/evaluation/g3_epistemic_cases.ttl --strict --output validation-results/g3-epistemic-audit.json
```

## Acceptance and limitations

* All authored positive and adversarial tests pass.
* Distinct scientific and epistemic assessments are preserved; a disputed claim is not globally true or false.
* A valid provenance record, a method and an authentication check never automatically activate G1 premises.
* G3 does not assume evidence independence, run external reasoners, appraise actual papers, compute probabilistic reliability or implement philosophical non-monotonic logic.
* Blind external epistemic adjudication, longitudinal real-document revision, and full ontology closure validation remain **unassessed**. This is a **G3 preliminary audit gate**, not a completed independent benchmark.

`audit_status: passed` means structural consistency with this declared audit contract only; it must never be presented as a scientific claim-validation result.
