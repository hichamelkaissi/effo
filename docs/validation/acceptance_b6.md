# B6 — Modularity, standards and release documentation

Status: partial acceptance; release blocked. Baseline: B5 working copy reconstructed from the uploaded E4e repository plus increments B1–B5. Production ontology bytes and original scope unchanged. The B6 group comprises MOD-01, MOD-02, MOD-04, MOD-06, QA-05, QA-06 and QA-07.

## Findings and corrections

1. `ontology_inventory()` previously ignored `owl:imports` and `owl:versionIRI` triples whose subject was not the file's ontology identifier. The inventory now rejects misplaced metadata in this bounded one-ontology-per-file profile. Two negative tests exercise the actual parser.
2. `resolve()` now supports an explicitly selected synthetic extension root. The default root and existing byte-pinned lock remain unchanged. Two synthetic domain modules and one bridge share the canonical Entity IRI, use independent local classifications and import the unchanged production root. All eight modules are reachable, versions and hashes are recorded, and an undeclared dependency is rejected. The fixture checks explicit RDF/import semantics, not external financial domain entailments. Existing CQ-62/CQ-81 Java baseline-signature checks are reused; they test a bounded synthetic signature, not all possible future extensions.
3. Annotation audit: all 235 registered class/property records match their owning module and label/definition annotations. In addition, 73 explicitly declared NamedIndividuals and 26 individuals declared via EFFO classes were found: 99 distinct controlled individuals. All 99 lack `rdfs:comment`; 49 lack `rdfs:label`. `registry/controlled-individuals-draft.json` contains proposed labels and definitions for all 99, plus existing annotations, declared types and ownership. They are review drafts, not published definitions. Promotion requires review and a new ontology version, preserving Alpha 10 bytes. No gap is waived.
4. Added proposed release policy, changelog, contributing guide and draft distribution manifest with five locked local modules, exact direct tool pins, hashes and original MIT licence distinction. No external ontology import is approved. Language use is not equivalent to importing an external ontology. No third-party licence clearance or full dependency hash lock is claimed.

## Requirement-level disposition

| Requirement | Evidence and remaining obligation |
| --- | --- |
| MOD-01 | Synthetic banking/accounting extension uses one foundation IRI; independent classification assertions preserved. Actual domain terms remain later-stage. No OWL identity/equivalence inference asserted by this fixture. |
| MOD-02 | Eight-module synthetic closure with exact versions/hashes; existing production five-module lock unchanged; undeclared import and misplaced metadata rejected. Actual domain bridge semantics require later review. |
| MOD-04 | Synthetic additive extension leaves production entries byte-identical. Reuse existing formal CQ-62 and CQ-81 bounded signature controls; fresh CI needed. Full compatibility is not inferred from byte identity. |
| MOD-06 | Existing standards desk assessment retained; no external ontology import selected before artefact-specific review; SKOS interchange fixture from E4d retained. Comparative external semantic compatibility remains outstanding. |
| QA-05 | Verified exact class/property ownership and annotations. Identified 99 controlled-individual annotation gaps and prepared reviewable definitions. Public resolution and approval remain blocked. |
| QA-06 | Changelog, proposed version/migration policy, existing version-byte checks; immutable public release and migration approval outstanding. |
| QA-07 | Draft distribution manifest fingerprints local ontology artefacts, direct dependencies, licence and registry. Complete transitive tool dependency tree, hashes/licences, actual isolated offline execution and external artefact review remain outstanding. |

## Execution evidence

`python -m pytest -q --disable-warnings -p scripts.validation_collection --effo-collection-report=/tmp/b6-collection.json --junitxml=/tmp/b6-results.xml`: 514 passed, 45 skipped, 647 warnings in 6.81s. Exact collection identity comparison succeeds for 559 cases. The requirement audit executes and keeps release_ready=false. All seven added B6 tests passed. Maven/PySHACL not executed locally. Fresh CI expected 559 Python cases and 78 formal PASS entries, not yet established. The existing Java sources and reasoning contract are unchanged.

## Namespace and limitations

Attempted to inspect the prior w3id PR and public root ontology URL, but both were inaccessible through the available web tool. This does not establish that the namespace is unregistered or broken. Actual PR status and public resolution remain unverified. No external repository write or tag performed. The existing scope and ADRs remain drafts. The proposed individual definitions require substantive review, not merely passing a completeness check. Full release remains blocked; the next increment must address these concrete outstanding items alongside B7 acceptance, not silently approve them.
