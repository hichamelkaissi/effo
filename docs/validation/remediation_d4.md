# Phase 1.2d.4 — Interoperability and dependency integrity

Baseline: uploaded repository snapshot with competency batches V–VI and remediation D1–D3 applied. Ontology stays at 0.1.0-alpha.10. No production axioms changed.

## Local dependency lock

`dependency-lock-alpha10.json` binds each of the five local ontology identifiers to its exact version IRI, path and SHA-256, and records each import's resolved target version and digest. `scripts/dependency_lock.py` recomputes the closure from disk; tests reject changed bytes, duplicate version identifiers, cycles, unreachable modules and unreviewed external imports. This is a local resolution lock, not a change to `owl:imports` or a public persistent version resolver. CI's Python job checks the lock through pytest; Java still uses its existing local IRI mapper. Neither an edited lock nor a digest proves independent review. Release approval must bind the lock to an immutable commit.

## Bounded RDF interchange

`strict_rdf.ingest_ntriples` accepts UTF-8 bytes in the N-Triples profile, not arbitrary Turtle or datasets. It uses the pinned RDFLib 7.5.0 parser with explicit `normalize=False` for literal construction and checks escape syntax before decoding. The lossless exporter now verifies its N-Triples-subset output through this path without toggling the process-global literal-normalisation setting. Parallel ingestion/export and adversarial lexical cases are covered. The implementation is not a complete RDF conformance suite; it rejects unsupported input, does not validate all datatype lexical spaces, and cannot recover lexical information lost before ingestion. The older general Turtle parser still uses a global setting and must not be called concurrently with unrelated RDFLib consumers. Dataset/named graph preservation and arbitrary Turtle ingestion remain open. Original byte spellings, whitespace and ordering are not graph semantics.

## External standards

The original standards reuse assessment S01–S23 remains authoritative as a provisional desk assessment, not a licence clearance. No external ontology artefact or logical mapping is imported or approved here. Any future candidate must record exact release, source, digest, licence/notice, transitive closure, mapping rationale, reviewer and positive/negative test evidence before changing the fail-closed local import policy. The project MIT licence does not grant rights over third-party artefacts. Actual external mapping tests and version-specific public IRI resolution remain pending.

## Evidence

Local full suite: 268 passed, 28 skipped, 625 warnings (Python 3.13, RDFLib 7.5.0). Baseline: 246 passed, 28 skipped. Added 22 tests. SHACL and HermiT execution pending in CI. CQ-51, CQ-60, CQ-63 and CQ-69 remain partial; no release gate is certified by this increment.
