# EFFO Financial Networks — Phase 5 upload instructions

## Prerequisite: Phase 4 must be green

GitHub Actions [run #151](https://github.com/hichamelkaissi/effo/actions/runs/48489719243) failed **one** Python/SHACL test because pySHACL rejects a SHACL-SPARQL `VALUES` clause. OWL/HermiT passed. Install the **separate four-file repair ZIP** `effo_financial_networks_phase4_pyshacl_targeted_fix.zip` first, then require success of OWL, Python/SHACL and unified-evidence jobs. Do not upload Phase 5 before that confirmation.

Phase 5 is based on commit `bd614decbb2044f89acf7154497dcd347a053c7f` **plus the exact Phase 4 corrective SHACL and manifest bytes**. `docs/validation/financial-networks-strategic-phase5-lock.json` checks those bytes. A different baseline must be inspected before installation.

## Contents of the Phase 5 ZIP

- 8 new files: a versioned OWL ontology, opt-in SHACL profile, wholly synthetic fixture, exact arithmetic audit, Python test suite, theoretical specification, upload instructions and Phase 5 governance manifest.
- 3 complete replacements: `tests/test_specialised_reasoning_closure.py`, `tests/test_domain_financial_network_clearing_phase4.py` and `tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java`.
- 3 immutable archived Phase 4 snapshots of those three replacement files under `docs/validation/archive/financial-networks-phase4/`. These are **not executable** tests or Java build sources; they preserve the original reviewed Phase 4 byte record and remain outside both `tests/` and the Maven source directory.

**No historical ontology module, accounting ontology, financial-network foundations file, Phase 3 ontology, Phase 4 ontology, old source governance lock, CI workflow, or dependency list is replaced by Phase 5.**

## Upload

1. Ensure the Phase 4 pySHACL fix has been uploaded and all GitHub Actions jobs are green.
2. Extract the Phase 5 ZIP locally.
3. Upload all 14 repository-relative paths to the **root** of `hichamelkaissi/effo`, maintaining each folder, and replace exactly the three listed existing validation files. Do not upload the parent extraction directory.
4. Commit: `feat: add model-scoped strategic repayment and latent fragility ontology`.
5. Check `https://github.com/hichamelkaissi/effo/actions`: mandatory acceptance requires success of **owl**, **python-shacl** and **unified-evidence**.
6. If a job fails, do not advance. Report the job log; produce a minimal corrective ZIP against the actual new commit.

## Focused validation

```bash
python -m pytest -q tests/test_domain_financial_network_strategic_phase5.py
python -m pytest -q tests/test_domain_financial_network_clearing_phase4.py
python -m pytest -q tests/test_specialised_reasoning_closure.py
python -m scripts.check_financial_network_strategic_phase5
```

The pySHACL import is mandatory; tests may fail locally if it is not installed. Full Maven/HermiT validation and complete historical regression evidence are assessed by GitHub Actions.

## Meaning

Phase 5 extends the EFFO **ontology**, not an empirical bank network graph. Passing OWL, SHACL and Decimal tests does not prove a reported debt is real, an equilibrium is empirically observed, financial institutions are trustworthy or an actual payment has occurred.
