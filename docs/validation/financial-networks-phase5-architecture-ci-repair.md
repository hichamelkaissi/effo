# EFFO Financial Networks — Phase 5 CI repair and architecture audit

Base commit inspected: `94ec129cd0bb637173441155a0a0ffa50cca7d29` (Phase 5).

## What this package does

- Corrects the **logical OWL import-head cardinality** after strategic repayment imports mechanical clearing. The four current heads are historical specialised, accounting consumer, financial-network consumer and strategic repayment.
- Preserves the original Phase 4 archival `.py` source bytes but prevents pytest collecting those archived duplicates. Only the two explicitly named archived source snapshots are ignored; no live tests are excluded.
- Corrects Phase 5's locked expected head count and the corresponding architecture documentation; recomputes only the updated *Phase 5* source hashes.
- Adds an evidence-based architectural review and machine-readable summary metrics. **Does not change OWL class/property axioms or SHACL constraints.**

## Upload (ZIP workflow, no GitHub writes by assistant)

1. Extract into a new folder. Each path in the ZIP is repository-relative.
2. Upload the 9 files to the root of `hichamelkaissi/effo` in GitHub, preserving directory hierarchy. Replace the existing 5 files and add 4 new files. Do not delete or rename any existing file; no ontology bytes are changed.
3. Commit with: `fix: restore Phase 5 ontology root inventory and archive test isolation`.
4. Check `.github/workflows/foundation-validation.yml` on GitHub Actions. Success requires `owl`, `python-shacl` and `unified-evidence` all passing. Do not continue to Phase 6 until green.

## Focused checks

```bash
python -m pytest --collect-only -q
python -m pytest -q tests/test_specialised_reasoning_closure.py tests/test_domain_financial_network_strategic_phase5.py
```

The first command must collect live tests without `import file mismatch`. The second requires the full repository and pySHACL. The local standalone fixture showed that adding only the archive `conftest.py` eliminates both previously reproduced collection errors; the complete GitHub suite and Java HermiT reasoner were not run locally.

The historical, Phase 2/3, Phase 4 locked source SHA values remain untouched. This repair updates the Phase 5 governance lock only for the two amended tests, Java validator, Phase 5 specification and the newly excluded archive collection file.

## Review sequencing

After achieving CI green, review `docs/architecture/financial-networks-boundary-audit.md` for a **separately versioned semantic refactor**, especially the independence of strategic repayment from classical Eisenberg–Noe clearing. Do not refactor by weakening logical checks or deleting the source archives.
