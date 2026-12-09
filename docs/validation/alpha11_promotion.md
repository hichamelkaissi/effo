# Alpha 11 development-candidate integration

Status: locally tested, proposed for maintainer review and CI. Not a stable release, publication, formal semantic approval or scope approval. No external repository changes were made. The baseline is the reconstructed B7 repository, not a fresh download of main.

## Changes

The five active modules are byte-identical to the B7 staged candidate. 109 definition annotations, 59 label annotations and ten OWL NamedIndividual declarations were added, with five version IRI replacements. The staged candidate graph-delta tests preserve all prior logical axioms, canonical identifiers and module dependencies. The existing candidate registry and approval draft remain unchanged; their fingerprints are verified. The new current Alpha 11 dependency lock, ontology inventory and distribution inventory replace Alpha 10 as the active validation targets. Historical Alpha 10 manifests and the historical draft distribution policy remain retained; the old policy's version-specific statements describe Alpha 10, not the candidate. Exact Alpha 10 staging inputs are preserved in a test fixture archive. The audit now fingerprints the new active lock, inventory and candidate manifest.

## Verification

`python -m pytest -q -p scripts.validation_collection --effo-collection-report=docs/validation/collection-alpha11-local.json --junitxml=docs/validation/pytest-alpha11-local.xml --disable-warnings`: 541 passed, 45 skipped, zero failures, 647 warnings, 10.48 seconds. All 586 collection identities match the JUnit report. The three added tests verify exact regeneration and bytes, complete controlled individual annotations and module ownership, and unchanged pending approval fingerprints. The requirement audit completed (69 requirements, 26 child contracts, 122 fingerprinted inputs, release_ready false). Historical regression test targets were updated only as necessary to distinguish the active candidate from the original Alpha 10 staging input. No old tests were deleted.

`python scripts/run_strict_validation.py`: refused environment as intended: pytest 9.0.2 differs from required 8.3.5; pyshacl 0.30.1 not installed. Maven is unavailable. No fresh OWL profile, consistency, satisfiability, SHACL or formal entailment result is claimed. Expected strict CI: 586 passing Python/SHACL cases and the unchanged 78 OWL PASS controls, subject to actual execution.

## Maintainer decision and remaining blockers

Upload only if the maintainer wishes to place the proposed Alpha 11 development candidate on main for validation. Upload is not an approval of the fingerprinted scope, controlled vocabulary definitions, ADRs, child acceptance conditions or stable release. No Git tag or release is authorised. The existing approval draft remains pending/blocked; semantic review of definitions and acceptance criteria is not a substitute for local structural checks. The public W3ID redirect and registration PR were inaccessible during this review, so public namespace and immutable version resolution remain unverified. Complete transitive dependency/licence evidence, strict CI and requirement-level acceptance remain outstanding. The archived Alpha 10 files are local fixtures, not published immutable version URLs. Do not overwrite historical Alpha 10 release artefacts.
