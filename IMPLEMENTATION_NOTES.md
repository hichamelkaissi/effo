# EFFO — Experimental foundational implementation

**Current version:** 0.1.0-alpha.2  
**Development stage:** Phase 1.1b — Predicate registry and formal expression validation  
**Status:** Experimental; not a validated public release  
**Baseline:** EFFO-ADR-001 v0.2.0-draft and revised ontological commitments and contextual representation specifications.

Alpha 2 supersedes Alpha 1. Maintainer acceptance of the ADR is not assumed. The proposed namespace `https://w3id.org/effo/` is provisional: W3ID pull request [#7454](https://github.com/perma-id/w3id.org/pull/7454) was submitted, but registration and live redirects have not been verified for this snapshot. Module version IRIs identify alpha.2; live version-specific redirects remain unresolved. No external ontology imports are used.

## 1. Current implementation

The implementation comprises four foundational modules (entity, relation, epistemology and context), a root import entry point, a term inventory, minimal SHACL constraints, synthetic fixtures, a predicate registry prototype and executable Python validation and tests. Existing term IRIs and import topology are retained from Alpha 1. Only `PersistentEntity` versus `Occurrence` is broadly disjoint. The canonical proposition vocabulary and non-projection policy follow ADR-02/06.

Alpha 2 adds `signatureKind`, `signatureTargetIRI` and `registryIdentifier`. The synthetic predicate registry is separate from instance data and pinned by a SHA-256 sidecar. This checks fixture integrity; it is not a trust signature, a production registry or an enforcement mechanism for immutability across registry releases.

The procedural validator checks registry declarations and ground Boolean abstract syntax trees (ASTs), including ordered RDF list integrity, arity, cycles, shared list tails, resource/literal distinctions, reverse object signatures, explicit class evidence, exact datatype constraints and legacy `contentKind` consistency. It does not evaluate truth or project quoted atoms as asserted facts. Missing explicit type evidence is a validation failure, not logical negation. RDFLib lexical checks cover supported datatypes only; unknown datatype lexical validation is rejected. The loading helper disables RDFLib literal normalisation and is intended for single-threaded use.

## 2. Repository layout

| Path | Purpose |
| --- | --- |
| `ontology/effo.ttl` | Root ontology and import entry point |
| `ontology/foundations/` | Entity, relation, epistemology and context modules |
| `constraints/context.ttl` | Minimal SHACL shapes |
| `registry/terms.json` | Vocabulary inventory |
| `scripts/validate_expressions.py` | Procedural predicate and expression validation |
| `tests/fixtures/context_positive.ttl` | Synthetic candidate-only assertion fixture |
| `tests/fixtures/predicate_registry.ttl` | Synthetic predicate registry |
| `tests/fixtures/predicate_registry.sha256` | Registry fixture checksum |
| `tests/test_foundation.py` | Foundation smoke and conformance tests |
| `tests/test_expressions.py` | Predicate and expression regression tests |
| `requirements-dev.txt` | Direct development dependency pins |
| `docs/specifications/` | Architectural specifications, audit and proposed decisions |

## 3. Run the tests

From the repository root, preferably in a virtual environment (Python 3.11+ recommended):

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The test loader merges local Turtle files explicitly and checks import closure offline. A general OWL tool requires a local import resolver or catalogue while live W3ID redirects are unavailable. Dependencies are direct pins, not a fully resolved lockfile.

The positive fixture tests shared proposition retrieval with opposite stances. The negative SHACL fixture is generated in memory by adding a second object kind. The SPARQL test uses set comparison over the asserted fixture graph, without entailment. SHACL tests skip when pySHACL is unavailable; a skip is not a pass. Procedural validation supplements SHACL and does not replace release-level conformance.

## 4. Verification evidence

On 8 December 2026, the complete Python suite was re-executed from the uploaded `effo-main.zip` repository snapshot:

```text
28 passed, 2 skipped, 579 warnings
```

Two SHACL tests were skipped. This reproduces the Alpha 2 pass/skip counts; parser deprecation warnings were observed. RDF parsing and graph round-trips, local import closure, term registry agreement, SPARQL retrieval and the predicate/expression regression suite were exercised. No OWL profile checker or reasoner was executed. Absence of directly asserted quoted base triples is a graph inspection, not proof of logical non-entailment. No formal audit closure, full competency-question satisfaction or maintainer approval is claimed.

Historical Alpha 1 evidence: five tests passed and two SHACL tests were skipped. This is retained for traceability, not as current Alpha 2 evidence.

## 5. Remaining limitations

- Temporal contexts currently record qualification state only; temporal arithmetic, precision, source availability and revision comparison remain pending.
- Complete provenance, evidence assessment, scientific models and mathematical and quantitative modules remain pending.
- The fixture registry is not a production financial predicate vocabulary. Full IRI grammar, version lifecycle enforcement, full datatype lexical coverage, controlled vocabulary declarations and general-purpose graph import remain incomplete.
- Structural identity canonicalisation and complete record validation remain outstanding. Recursive expression traversal may require an iterative implementation for extremely deep inputs.
- Full SHACL execution, OWL 2 DL profile checks, consistency and satisfiability reasoning, formal non-entailment, interoperability and executable competency tests are outstanding.
- The 47 proposed foundational requirements must not be represented as satisfied by this experimental slice.

## 6. Next increment

Phase 1.1c: temporal ontology and comparison algorithms, including validity, precision and availability profiles. Continue incrementally with provenance, scientific models and mathematical foundations, then execute the applicable release gates before claiming a validated release.
