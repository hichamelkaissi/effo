# C1 Corporate Finance - upload and validation

## Package

This additive patch contains **six new files**: one architecture audit, one JSON competency manifest, one upload guide, two synthetic Turtle fixtures and one pytest module. No existing file should be overwritten or deleted. It has no new canonical OWL classes or properties, import closure changes, or workflow modifications.

## Commit

```text
test: audit corporate finance foundations and add cross-domain C1 competencies
```

## Upload

1. Extract the ZIP locally. The top-level directories inside correspond to repository-root paths (`docs/`, `tests/`).
2. On GitHub, upload the six files at their **exact relative paths**. Preserve nested folders. There are no changes to the existing README, pinned core files, validation manifests or tests.
3. Use the copyable commit message above.
4. Review `https://github.com/hichamelkaissi/effo/actions`: the **Foundation validation** and **Modular competency validation** workflows should both pass on this same commit.
5. Inspect individual jobs and any pytest collection or unified evidence report if a workflow fails. Do not interpret an upload alone as a validated milestone.

## Local focused test

```bash
python -m pytest -q tests/test_corporate_finance_c1.py
```

The live ontology vocabulary and RDFS subclass checks require a full repository checkout. Running only these six files without the repository intentionally skips those checks. A green focused pytest result does not replace GitHub Actions, HermiT, pySHACL or empirical testing with new papers.

## Scope and limitations

- This is **C1 reuse/competency groundwork**, not the entire corporate-finance ontology.
- Test fixtures use synthetic cases; they are not populated knowledge graphs of real companies or proof of financial validity.
- Direct triples and local RDFS subclass chaining are not equivalent to full OWL 2 DL entailment.
- No test declares an original source's proposition true merely because it appears in a source or is supported in another setting.
- Any further vocabulary change should be proposed in C2 only after a clear, general competency failure is demonstrated.
