# EFFO Phase 4 — targeted pySHACL repair

**Base branch:** `main` at `bd614decbb2044f89acf7154497dcd347a053c7f`.
**Previous validation:** [GitHub Actions #151](https://github.com/hichamelkaissi/effo/actions/runs/48489719243): OWL PASS; Python/SHACL FAIL (1 of 2,378); unified evidence SKIPPED.

## Root cause

The 12th model-level SHACL-SPARQL SELECT used `VALUES ?required {...}`.
`pySHACL` rejects `VALUES` in SHACL SPARQL constraints before it tests records.
The failure was at the **positive fixture**, not a demonstrated economic or
model semantic inconsistency.

## Correction

Replace the unsupported VALUES/NOT EXISTS query with:

```sparql
SELECT $this WHERE {
  $this e:fnENModelAssumption ?a .
  ?a e:fnENAssumptionKind ?kind .
}
GROUP BY $this
HAVING (COUNT(DISTINCT ?kind) != 4)
```

The allowed enumeration on the linked assumption's NodeShape has exactly four
values, and the model already requires at least four assumption links. Thus the
replacement tests **all four DISTINCT required kinds**. A model with four
records but one duplicate kind still fails; this is explicitly tested.

The 12 SPARQL controls are retained. No ontology axioms, OWL imports, Java
validator, old source locks or payment semantics are changed. The Phase 4
manifest is deliberately advanced to a corrective validation revision, with
old and new SHACL SHA-256 values recorded. It does not rewrite the original
repository commit or pretend the old validation passed.

## Files

- Replace `constraints/domains/financial-networks/financial-network-clearing.ttl`
- Replace `docs/validation/financial-networks-clearing-phase4-lock.json`
- Add `tests/test_financial_network_phase4_assumptions_regression.py`
- Add `docs/validation/financial-networks-phase4-pyshacl-repair.md`

## Upload

Extract the ZIP, upload all four files to the repository root, preserving their
full relative paths. Do **not** upload cache files or old ZIPs. Commit message:

`fix: replace unsupported SHACL VALUES query in EN assumptions`

Run `python -m pytest -q tests/test_financial_network_phase4_assumptions_regression.py`
and the existing Phase 4 focused tests. Accept only when all GitHub Action jobs
(OWL, Python/SHACL, unified evidence) pass. Do not advance Phase 5 until then.
