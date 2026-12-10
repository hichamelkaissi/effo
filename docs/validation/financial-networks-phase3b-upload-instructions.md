# EFFO Financial Networks Phase 3B - manual ZIP integration

**Target baseline:** GitHub `hichamelkaissi/effo` at commit
`c50993bf1788fd2de42714d94d31c7c094d569bc`.

**Purpose:** Complete the ontology-based settlement semantics of Phase 3. This is
an OWL vocabulary increment plus opt-in SHACL constraints and synthetic tests;
not a populated financial knowledge graph, and not a real financial disclosure.

## Direct GitHub web upload workflow

1. **Check the baseline first.** The latest repair run at
   `https://github.com/hichamelkaissi/effo/actions/runs/48487355291`
   should pass OWL/HermiT, Python/SHACL and unified evidence before this
   package is submitted. If it fails, repair that baseline first.
2. Download the ZIP and extract it into a temporary directory, not into the
   versioned project as a new nested folder.
3. Upload all **seven** repository files from the extracted directory to the
   **root of the EFFO repository**, preserving paths. Exactly one existing file
   is replaced; six new files are added. Do not delete any file. Do not upload
   the ZIP itself or any parent directory as a new top-level folder.
4. Commit with the exact suggested message:

   `feat: complete phase 3 financial-network settlement ontology semantics`

5. Check `https://github.com/hichamelkaissi/effo/actions` and require **all three**
   jobs (OWL, Python/SHACL, unified evidence) to pass before Phase 4.

## Files

| Action | Repository-relative path |
|---|---|
| REPLACE | `ontology/domains/financial-networks/financial-network-topology.ttl` |
| ADD | `constraints/domains/financial-networks/financial-network-settlement-phase3.ttl` |
| ADD | `tests/fixtures/financial-networks/financial_network_settlement_phase3.ttl` |
| ADD | `tests/test_domain_financial_network_settlement_phase3.py` |
| ADD | `docs/specifications/domains/financial-network-settlement-phase3b.md` |
| ADD | `docs/validation/financial-networks-phase3b-upload-instructions.md` |
| ADD | `docs/validation/financial-networks-settlement-phase3-lock.json` |

The Phase 3 ontology is versioned from `alpha.1` to `alpha.2` **without
changing its ontology IRI or import chain**. The historical 55-document and
standalone 23- and 13-document import closures remain intact. The release
manifest, Phase 2 ontology and all historical protected source bytes are unchanged.

## Local validation (if cloned)

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_domain_financial_network_settlement_phase3.py
python -m pytest -q tests/test_domain_financial_network_topology_phase3.py tests/test_domain_financial_network_foundations_phase2.py
python -m scripts.check_financial_network_foundations_profile
```

These are focused checks, not a substitute for the full Foundation validation
workflow. Python/SHACL uses real pySHACL; test failures or missing dependencies
must not be skipped. No action is taken by ChatGPT on GitHub.
