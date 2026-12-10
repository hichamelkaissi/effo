# EFFO Financial Networks Phase 4 — ZIP upload instructions

**Repository:** `hichamelkaissi/effo`, default branch `main`.

**Required baseline commit:** `45a78e9329d0025841d9a78b3f1f1e2fdb500b7c` (Phase 3B). The required OWL, Python/SHACL and unified-evidence checks all passed on GitHub [run #150](https://github.com/hichamelkaissi/effo/actions/runs/48488462716).

**This is a manual ZIP workflow.** ChatGPT has not modified your GitHub repository.

1. Download and extract the ZIP **outside the repository**.
2. Upload exactly the **ten** repo-relative paths listed below to the repository root; do not upload the ZIP itself or nest the files under an additional folder.
3. **Replace** the two listed existing files. **Add** the eight other files. No deletions; preserve all historical locked sources and manifests.
4. Commit with message:

   `feat: add model-scoped Eisenberg-Noe financial clearing ontology`

5. Wait until the next [Foundation validation](https://github.com/hichamelkaissi/effo/actions) run completes. All **OWL/HermiT**, **Python/SHACL** and **unified-evidence** jobs must pass. If any fail, inspect exact logs and produce a targeted repair before proceeding.

| Action | Repository-relative file |
|---|---|
| ADD | `ontology/domains/financial-networks/financial-network-clearing.ttl` |
| ADD | `constraints/domains/financial-networks/financial-network-clearing.ttl` |
| ADD | `tests/fixtures/financial-networks/financial_network_clearing_phase4.ttl` |
| ADD | `tests/test_domain_financial_network_clearing_phase4.py` |
| ADD | `scripts/check_financial_network_clearing_phase4.py` |
| ADD | `docs/specifications/domains/financial-network-clearing-phase4.md` |
| ADD | `docs/validation/financial-networks-phase4-upload-instructions.md` |
| ADD | `docs/validation/financial-networks-clearing-phase4-lock.json` |
| REPLACE | `tests/test_specialised_reasoning_closure.py` |
| REPLACE | `tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java` |

## Local focused checks (with repository dependencies installed)

```bash
python -m pytest -q tests/test_domain_financial_network_clearing_phase4.py
python -m pytest -q tests/test_domain_financial_network_foundations_phase2.py tests/test_domain_financial_network_topology_phase3.py tests/test_domain_financial_network_settlement_phase3.py
python -m scripts.check_financial_network_foundations_profile
```

The new phase's real pySHACL cases are **mandatory**. These tests are not replacements for full CI. The HermiT Java validator is modified **only** to recognise the new import head and enforce the new 14-document closure, OWL 2 DL and coherence/satisfiability. Historical closure counts, tests, hashes and all previously accepted modules remain protected.

The package contains an ontology with synthetic competency tests, **not a populated financial knowledge graph**. The sample reports and numeric clearing candidates must not be treated as observed bank liabilities, legal default, financial distress, or real cash settlement.
