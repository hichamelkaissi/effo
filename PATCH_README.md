# EFFO integrated epistemic CI repair

This patch makes **epistemic evaluation a first-class, versioned EFFO profile** and restores the historical Alpha 11 five-module foundation invariants. It does not overwrite the root README.

## Apply

1. Extract this patch into a **separate folder**.
2. From the root of your existing EFFO checkout run:

   ```bash
   python /path/to/extracted-patch/apply_patch.py
   python scripts/check_integrated_epistemic_profile.py
   python -m pytest -q
   ```

3. Commit all additions, changes **and deletions**. GitHub Actions will then rerun.

The migration removes two obsolete files after copying the canonical versions:

- `ontology/foundations/epistemic-evaluation.ttl`
- `constraints/foundations/epistemic-evaluation.ttl`

Do not merely extract new files on top of the old repository: the obsolete foundation copy **must be deleted** to prevent the original 126 failing tests. Do not use this patch if the repository already has unreviewed changes to any replaced files without merging them first.

## Validation scope

Verified locally: 86 selected tests passed, 6 skipped (pySHACL unavailable), all 18 integrated modules passed the byte-pinned closure check. Earlier OWL evidence passed, but the new profile has not had a full HermiT reasoning pass and the full Python test suite did not complete here. **A new GitHub Actions run is required to certify the combined changes.**

## Git commit message

`fix: integrate epistemic evaluation as a versioned EFFO profile`
