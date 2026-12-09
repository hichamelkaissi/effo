# Phase 3.2d — Domain and cross-cutting module layout

Specialised microeconomics modules are grouped under `ontology/domains/microeconomics/`, with validation shapes under `constraints/domains/microeconomics/`. The epistemic evaluation extension is cross-cutting and lives under `ontology/extensions/epistemology/`; the versioned integrated profile lives under `ontology/profiles/`. Corresponding registries follow the same separation.

This migration changes **physical file paths only**. OWL ontology identifiers, `owl:imports` statements, `owl:versionIRI` values, RDF statements and the byte contents of all moved `.ttl` files remain unchanged. Release locks store new local file locations while retaining original content hashes.

Only implemented specialised domains have active ontology files. The other 11 proposed domains remain specifications in `docs/specifications/domains/domain-manifest.json`; we do not create empty asserted OWL modules.

Tests and their fixtures remain in central `tests/` locations for unchanged pytest discovery and evidence reporting. Other foundation and core directories are unchanged.

The historical `apply_patch.py` supplied by an earlier one-time repair is **not** a domain migration tool; do not rerun it against a modern repository. For this migration use the self-contained `apply_domain_layout.py` script from the migration package.

## Acceptance

- New and old profile closure hashes verify; both locks retain the same ontology IRIs and immutable module bytes.
- SHACL and ontology files parse as RDF/Turtle.
- No obsolete flat specialised ontology files remain.
- Existing model-dependent epistemic and consumer-theory tests pass.
- The GitHub Actions Python/SHACL, OWL and unified-evidence jobs must pass before a release.
