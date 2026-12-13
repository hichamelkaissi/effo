# EFFO independent evaluation — Gate 0 (read-only)

This overlay **does not change any ontology TBox**, existing test, import profile, mapping or constraint.

## Files

- `scripts/evaluation_baseline.py`: offline deterministic structural inventory (RDF parsing, local imports, OWL axiom forms, SHACL profiles, test inventories, duplicate declarations).
- `tests/test_evaluation_baseline.py`: independent script regression tests.
- `docs/specifications/evaluation/effo-independent-benchmark-contract.json`: proposed, not-yet-executed seven-family independent benchmark contract.
- `docs/specifications/evaluation/effo-evaluation-2026-12-13.md`: evidence, limitations and twelve-workstream evaluation programme.

## First run from repository root

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_evaluation_baseline.py
python -m scripts.evaluation_baseline --root . --output validation-results/effo-evaluation-baseline.json --strict
```

The output is a local artefact, **not a complete scientific or logical acceptance report**. `--strict` fails on unresolved local ontology imports, duplicate ontology IRIs and parse/identity errors. It does not infer that non-entailment is falsity, that SHACL conformity is knowledge, or that a test count is benchmark performance.

The sample local stage used by the author was partial; the complete repository run must establish a full baseline. The benchmark contract deliberately marks all new held-out evaluations `unassessed`.
