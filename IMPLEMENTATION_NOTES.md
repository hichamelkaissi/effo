# EFFO Phase 1.1a — experimental foundational slice

Version: 0.1.0-alpha.1 (local prototype, not a public release). Based on EFFO-ADR-001 v0.2.0-draft, OC and CKR revised specifications. Maintainer acceptance of the ADR is not assumed. The proposed namespace https://w3id.org/effo/ is provisional until registration is accepted; availability and live redirects are not confirmed. Do not publish it as a registered canonical namespace yet. No external imports are used. Extract the archive into the repository root; all files are new unless an existing path conflicts. Preserve the existing documentation and licence.

## Scope

Entity, relation, epistemology and context modules, a root import entry point, term inventory, minimal SHACL shapes, synthetic fixture and pytest smoke tests. The canonical proposition vocabulary and non-projection policy follow ADR-02/06. Only PersistentEntity versus Occurrence is broadly disjoint. The registry includes declarations, not a complete executable predicate-signature registry. Controlled values in the fixture are illustrative. Temporal contexts currently record qualification state only; exact and imprecise temporal arithmetic, source availability, complete provenance, evidence assessment, scientific modules, AST arity/cycle checks, full registry verification, literal lexical preservation, identity normalisation and all formal release gates remain pending. The fixture is deliberately candidate-only, not an approved assertion fixture. No claim of full competency-question satisfaction is made.

## Run

From the repository root, using a virtual environment (Python 3.11+ recommended):

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_foundation.py
```

The test loader merges local Turtle files explicitly and checks the import closure offline; a general OWL tool will need a local import resolver or catalog, not remote W3ID downloads. Dependencies are proposed direct pins, not a fully resolved lockfile. The SHACL tests skip if pySHACL is missing; a skip is not a pass. The positive fixture tests shared proposition retrieval with opposite stances. The negative SHACL fixture is generated in memory by adding a second object kind. The SPARQL test uses set comparison, asserted fixture graph, no entailment. Absence of the base triple is a graph inspection, not an OWL non-entailment proof.

## Evidence from this run

Five pytest cases passed; two SHACL cases skipped because pySHACL was unavailable. RDF and shape parsing and graph round-trips, local import closure, term registry agreement, SPARQL retrieval and absence of a directly asserted quoted base triple were checked. RDFLib 7.5.0; parser deprecation warnings were observed. No OWL profile checker or reasoner was executed. No GitHub changes were made.

Next: complete the predicate registry, AST and record validation in a bounded increment, then implement temporal and scientific modules. Do not represent the 47 foundational requirements as satisfied by this slice.

Namespace migration: all ontology IRIs, imports, fixtures, SHACL and registry references were migrated together. The local import-closure test does not require live W3ID redirects.

## Alpha 2 increment — Phase 1.1b (2026-12-08)

Version 0.1.0-alpha.2 supersedes the experimental Alpha 1 package; the W3ID request #7454 is pending in the supplied conversation. Existing term IRIs and import topology are retained. The new relation vocabulary adds signatureKind, signatureTargetIRI and registryIdentifier. The separate synthetic predicate registry fixture is pinned by its SHA-256 sidecar; this is a fixture integrity check, not a trust signature or production registry. No external ontology imports are introduced. All module version IRIs advance to alpha.2; live version IRI redirects remain unresolved.

The procedural validator checks registry declarations and ground Boolean ASTs, including ordered list integrity, arity, cycles, shared list tails, resource/literal distinction, reverse object signatures, explicit class evidence, exact datatype constraints and legacy contentKind consistency. It does not evaluate truth or project quoted atoms. It uses explicit type membership only; missing evidence is a validation failure, not negation. RDFLib lexical checks cover supported datatypes only; unknown datatype lexical validation is rejected. Registry data and instance data are separate. The parser disables RDFLib literal normalisation during loading; this helper is intended for single-threaded use. Full RDF IRI grammar, version lifecycle/immutability enforcement across registry releases, full datatype lexical coverage, controlled vocabulary declarations, expression identity canonicalisation and general-purpose graph import remain incomplete. The AST validator uses recursive traversal; extremely deep inputs may require a future iterative implementation. The fixture registry is not a production financial predicate vocabulary.

Run `python -m pytest -q` from the repository root. This increment was tested locally: 28 passed, 2 skipped (pySHACL unavailable). The prior Alpha 1 evidence above is historical. No OWL reasoner/profile check was executed; absence of directly asserted base triples is not proof of non-entailment. SHACL constraints are unchanged; procedural validation supplements them and is not a replacement for release-level conformance. No formal audit closure or maintainer approval is claimed. Next: Phase 1.1c, temporal comparison and validity/availability profiles.
