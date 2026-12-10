# EFFO Phase 6 - repository upload and validation

Base repository commit: `ac48eb81bfdb36fa9f71e7ea9a1a7512249b049c`. Confirm the baseline GitHub Actions run #155 is **green** before uploading. If it is not, diagnose it first.

## Package footprint

Add:
- `ontology/domains/financial-support/contingent-financial-support.ttl`
- `constraints/domains/financial-support/contingent-financial-support-structural.ttl`
- `tests/test_domain_contingent_financial_support_phase6.py`
- `docs/validation/financial-support-phase6-lock.json`
- `docs/specifications/domains/contingent-financial-support-phase6.md`
- `docs/validation/financial-support-phase6-upload.md`

Replace:
- `tests/test_specialised_reasoning_closure.py`
- `tests/test_financial_network_theory_modularity_alpha2.py`
- `tests/test_domain_financial_network_strategic_phase5.py`
- `tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java`

Add also the four immutable `.txt` snapshots in `docs/validation/archive/contingent-financial-support-phase6/phase5-alpha2/`, preserving their complete relative paths. Do not delete files. No historical OWL files, Phase 2-5 profile locks or old release fingerprints are changed.

## Upload

Extract the ZIP and place the files in the root of `hichamelkaissi/effo`, preserving the full paths. Verify that main has not changed since the base commit before replacing Java and Python test files. Commit with:

`feat: add theory-neutral contingent financial support ontology`

Review `.github/workflows/foundation-validation.yml` run after the commit. **All three jobs (OWL/HermiT, Python/SHACL, unified-evidence) must pass**, or treat Phase 6 as unaccepted. A source lock or local subset does not replace full CI.

## Local development checks

`python -m pytest -q tests/test_domain_contingent_financial_support_phase6.py`

This requires the full CI Python requirements (including `pyshacl`) to exercise the real SHACL cases. A local environment without pySHACL can run structural-only checks with `-k 'not pyshacl'`, but this is not sufficient for acceptance. The source is intentionally not a knowledge graph of real institutions.
