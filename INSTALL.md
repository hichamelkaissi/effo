# EFFO Phase 3.2d — Domain folder migration

This archive is a *patch*, not a full repository. It was built against `effo-main (7).zip` **with Phase 3.2c installed**. To apply it locally, extract this ZIP into an empty folder, then from that folder run:

```bash
python apply_domain_layout.py /path/to/your/effo-repository
```

The script refuses to overwrite unexpected changes and verifies all historical moved TTL hashes before installing. It deletes the eleven obsolete flat files. Commit the additions and deletions together.

If using GitHub's website only: upload the files under their exact folder paths and **manually delete every path listed in `REMOVED_PATHS.json`**. Do not upload `apply_domain_layout.py` or the patch's `INSTALL.md` into the repository.

The root README is *not* replaced. Ontology IRIs, version IRIs, import graph statements and all moved TTL bytes remain unchanged. Historical lock `path` fields were updated to the new filesystem layout; their hash and semantic identity fields remain the same.

After applying, run:

```bash
python -m scripts.check_domain_layout
python scripts/check_integrated_epistemic_profile.py
python scripts/check_consumer_theory_profile.py
python -m pytest -q tests/test_domain_layout.py tests/test_domain_microeconomics.py tests/test_domain_microeconomics_theory.py tests/test_domain_microeconomics_consumer.py tests/test_epistemic_evaluation_extension.py tests/test_integrated_epistemic_profile.py
```

Then require all GitHub Actions jobs (Python/SHACL, OWL, unified evidence) to pass.
