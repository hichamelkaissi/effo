# EFFO alpha.2 — theory independence: ZIP installation

Baseline: `773ef4a9325331d08d472c32807ab15864ba05a4`
(Foundation validation #154: successful).

Extract the archive into the **repository root**, preserving relative paths.
Files listed as replacements must replace existing full files, not be appended.
No automatic GitHub writes were performed by the assistant.

## Purpose

The strategic theory now imports the common topology instead of the EN theory,
while retaining the protected separation of hypothetical decisions from real
payment occurrences. It is versioned alpha.2, with archived alpha.1 source and
manifest; no earlier Phase 2–4 ontology or SHACL bytes are changed.

## Validate

Use the existing GitHub Foundation validation workflow. All three jobs
(OWL/HermiT, Python/SHACL, unified evidence) must pass. In particular,
Python collection must include all historic tests; do not skip or xfail any.

Run focused tests locally only if complete dependencies are present:

```bash
python -m pytest -q tests/test_financial_network_theory_modularity_alpha2.py tests/test_domain_financial_network_strategic_phase5.py tests/test_specialised_reasoning_closure.py
```

The optional light structural profile is NOT a replacement for the existing
full computational SHACL. Choose explicitly depending on the competency task.

## New check

- The two financial theories are independent sibling imports of topology.
- Historical specialised 55-document closure and standalone accounting 23,
  financial-network consumer 13, topology 13 and EN 14 stay unchanged.
- Strategic import closure changes from 15 to 14 by deliberate review,
  not by weakening or skipping a root. There are now five independent heads.
- `owl:disjointWith` on PaymentActivity and FinancialLossEvent remains.
- A partial non-Lomax hypothetical case conforms only to lightweight
  structure and does not pass the complete theory SHACL.

Suggested commit message:

`refactor: decouple strategic repayment theory from mechanical clearing`

Do not proceed to Phase 6 until the full workflow succeeds.
