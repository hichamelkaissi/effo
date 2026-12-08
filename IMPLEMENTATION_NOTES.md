# EFFO — Experimental foundational implementation

**Current version:** 0.1.0-alpha.3  
**Development stage:** Phase 1.1c — Temporal ontology and comparison algorithms  
**Status:** Experimental; not a validated public release  
**Baseline:** EFFO-ADR-001 v0.2.0-draft and revised ontological commitments and contextual representation specifications.

Alpha 3 supersedes Alpha 2. Maintainer acceptance of the ADR is not assumed. The proposed namespace `https://w3id.org/effo/` is provisional: W3ID pull request [#7454](https://github.com/perma-id/w3id.org/pull/7454) was submitted, but registration and live redirects have not been verified for this snapshot. Module version IRIs identify alpha.3; live version-specific redirects remain unresolved. No external ontology imports are used.

## 1. Current implementation

The implementation comprises four foundational modules (entity, relation, epistemology and context), a root import entry point, a term inventory, minimal SHACL constraints, synthetic fixtures, a predicate registry prototype and executable Python validation and tests. Existing term IRIs and import topology are retained from Alpha 1. Only `PersistentEntity` versus `Occurrence` is broadly disjoint. The canonical proposition vocabulary and non-projection policy follow ADR-02/06.

Alpha 2 adds `signatureKind`, `signatureTargetIRI` and `registryIdentifier`. The synthetic predicate registry is separate from instance data and pinned by a SHA-256 sidecar. This checks fixture integrity; it is not a trust signature, a production registry or an enforcement mechanism for immutability across registry releases.

The procedural validator checks registry declarations and ground Boolean abstract syntax trees (ASTs), including ordered RDF list integrity, arity, cycles, shared list tails, resource/literal distinctions, reverse object signatures, explicit class evidence, exact datatype constraints and legacy `contentKind` consistency. It does not evaluate truth or project quoted atoms as asserted facts. Missing explicit type evidence is a validation failure, not logical negation. RDFLib lexical checks cover supported datatypes only; unknown datatype lexical validation is rejected. The loading helper disables RDFLib literal normalisation and is intended for single-threaded use.

### Alpha 3 temporal profile

The existing context module is extended rather than introducing a new import IRI. `TemporalContext` specifies qualification state, comparison domain, extent kind and named `TemporalEndpoint` resources. `CivilDate` uses timezone-free Gregorian dates (years 0001–9999); `OffsetInstant` uses explicitly offset-aware xsd:dateTime or xsd:dateTimeStamp lexical forms. The procedure compares exact rational seconds after UTC offset adjustment, not Python microsecond-rounded timestamps. Use the existing lexical-preserving `parse()` helper from `validate_expressions.py` for RDF input. Date-only points are not mapped to midnight. Unsupported calendars, leap seconds, 24:00, out-of-range UTC values and malformed lexical forms are rejected. Extremely large fractional fields are subject to Python resource/length limits.

Exact intervals use [start,end); imprecise endpoint values use closed possibility ranges, and the admissible endpoint pairs satisfy start < end. Unknown endpoints are bounded only by the supported domain; unbounded means the appropriate infinity. Ongoing status is a separate `ongoingAsOf` observation and does not change an endpoint into infinity. `validate_temporal_graph` checks explicit temporal contexts and objects of supported temporal links. Graph validation is a separate operation from comparing one extent. Date-only, timestamp and imprecise values can be compared only within their declared domain; cross-domain conversion is not yet implemented. Membership and availability return the ADR-04 outcome categories; no probability, truth or causality is inferred.

Validity (`hasValidity`), observation (`observationTime`), reference period (`referencePeriod`), publication (`publicationTime`), audience availability (`hasAvailability` / `availabilityTime`), local recording (`recordingTime`) and correction effectiveness (`revisionEffectiveTime`) are distinct links. The legacy `recordedAt` vocabulary remains but the new comparator requires the qualified `recordingTime` representation; no automatic legacy conversion is performed. `availability` uses explicitly linked availability evidence identifiers for the exact requested audience; publication alone is not evidence. Its output is relative to the supplied records; an evidence identifier is not evidence authentication. Missing evidence gives an indeterminate result. No audience hierarchy is inferred.

`local_snapshot` takes an explicit correction family, recording/availability cutoff and effective cutoff. An optional audience selects the evidence-availability rather than local-recording view. Corrections are selected only when their cutoff conditions and lineage are definite; uncertainty is reported separately and competing eligible correction heads remain contested. The `selected` set is the definite-evidence frontier, not a guarantee that no unknown correction exists; consumers must inspect `uncertain` and `contested`. The procedure never deletes or mutates source records. This is a bounded correction-family algorithm, not a complete historical KG retrieval engine. It does not prove provenance authenticity, resolve source disagreement, or define when evidence itself has been revised.

## 2. Repository layout

| Path | Purpose |
| --- | --- |
| `ontology/effo.ttl` | Root ontology and import entry point |
| `ontology/foundations/` | Entity, relation, epistemology and context modules |
| `constraints/context.ttl` | Minimal contextual SHACL shapes |
| `constraints/temporal.ttl` | Structural temporal SHACL slice |
| `registry/terms.json` | Vocabulary inventory |
| `scripts/validate_expressions.py` | Procedural predicate and expression validation |
| `scripts/validate_temporal.py` | Exact and imprecise temporal comparisons, availability, correction-family retrieval |
| `tests/fixtures/context_positive.ttl` | Synthetic candidate-only assertion fixture |
| `tests/fixtures/predicate_registry.ttl` | Synthetic predicate registry |
| `tests/fixtures/predicate_registry.sha256` | Registry fixture checksum |
| `tests/test_foundation.py` | Foundation smoke and conformance tests |
| `tests/test_expressions.py` | Predicate and expression regression tests |
| `tests/fixtures/temporal_positive.ttl` | Synthetic temporal slice (not a complete assertion/provenance fixture) |
| `tests/test_temporal.py` | Temporal and historical retrieval regression tests |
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

On 8 December 2026, the complete Alpha 3 Python suite was executed against the implementation derived from the uploaded `effo-main (1).zip` snapshot (commit a7618147fe205e2b9dce99852ed474055ecfe223):

```text
52 passed, 4 skipped, 579 warnings
```

Environment: RDFLib 7.5.0, pytest 9.0.2 (the direct development pin is 8.3.5), pySHACL unavailable. The four skipped tests are the positive and negative contextual and temporal SHACL cases; no SHACL conformance result is claimed. The warnings are parser warnings. The ontology union contains 418 RDF triples, 36 classes, 42 object properties and 10 datatype properties. The registry inventory covers these 88 declared classes and properties, not all individuals. All previous Alpha 2 tests were retained. New tests include 1,125 finite civil-date range cases checked against direct endpoint enumeration, exact fractional seconds and offset equivalence, date-only/instant incomparability, invalid input, uncertain/unbounded endpoints, boundary membership, audience availability (CQ-75), independent temporal axes (CQ-76), local and audience correction snapshots (CQ-77), contested branches and malformed records. These are targeted evidence for ADR-04 and TMP-01–05, not closure of those requirements or complete executable competency contracts. No formal OWL profile checker or reasoner was executed. Absence of directly stored quoted triples is not proof of logical non-entailment.

Historical evidence: Alpha 1 reported 5 passed and 2 skipped; Alpha 2 reported 28 passed, 2 skipped and 579 warnings. Neither is current Alpha 3 evidence. All 11 architectural specification files from the source snapshot remain byte-for-byte unchanged.

## 5. Remaining limitations

- Temporal profile is experimental. Complete OWL-Time mapping, named cross-domain conversion, general-purpose temporal retrieval, source/evidence verification, observation modelling, legacy migration, all linked-record constraints and full competency test contracts remain outstanding. `ongoingAsOf` is a bounded consistency check, not a complete theory of ongoing events.
- Complete provenance, evidence assessment, scientific models and mathematical and quantitative modules remain pending.
- The fixture registry is not a production financial predicate vocabulary. Full IRI grammar, version lifecycle enforcement, full datatype lexical coverage, controlled vocabulary declarations and general-purpose graph import remain incomplete.
- Structural identity canonicalisation and complete record validation remain outstanding. Recursive expression traversal may require an iterative implementation for extremely deep inputs.
- Full SHACL execution, OWL 2 DL profile checks, consistency and satisfiability reasoning, formal non-entailment, interoperability and executable competency tests are outstanding.
- The 47 proposed foundational requirements must not be represented as satisfied by this experimental slice.

## 6. Next increment

Phase 1.1d: provenance and epistemic assessments. Continue incrementally with scientific models and mathematical foundations, then execute the applicable release gates before claiming a validated release.
