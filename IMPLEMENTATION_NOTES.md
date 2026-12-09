# Current implementation — Phase 2 integrated core alpha

The current development baseline is the corrected Phase 2.10a implementation, CI verified on 9 December 2026. Foundation version: `0.1.0-alpha.11`; integrated core version: `0.1.0-alpha.1`. The integrated core imports eight domain-independent economic/financial modules and five foundation files. Its own file adds only ontology metadata and imports.

The [milestone evidence](docs/validation/core/phase-2-milestone.md) records 680 vocabulary resources, 14 ontology files, 867 successful Python/SHACL tests, 200 formal OWL controls, and bounded passing evidence for 40 core competency contracts and 20 core requirements. The JSON-only unified evidence layer is independent of RDFLib. `release_ready` remains false. No public release or maintainer acceptance is inferred. See the [integrated specification](docs/specifications/core/integrated-core.md) for the implementation design at the time it was introduced; its pre-CI wording is historical.

Next: Phase 3.1 specialised domain architecture and requirements, subject to scoped development and dependency review. The following earlier implementation notes are retained verbatim as historical records, not current version or test claims.

---

# Current implementation: Alpha 6 (0.1.0-alpha.6)

Earlier sections are retained as historical implementation notes. See the final Alpha 6 section for current scope and evidence.

# EFFO — Experimental foundational implementation

**Current version:** 0.1.0-alpha.5  
**Development stage:** Phase 1.1e — Scientific models and intellectual relationships  
**Status:** Experimental; not a validated public release  
**Baseline:** EFFO-ADR-001 v0.2.0-draft and revised ontological commitments and contextual representation specifications.

Alpha 5 supersedes Alpha 4. Source baseline: the distributed Alpha 4 implementation archive (not a fresh GitHub snapshot). Maintainer acceptance of the ADR is not assumed. The proposed namespace `https://w3id.org/effo/` is provisional: W3ID pull request [#7454](https://github.com/perma-id/w3id.org/pull/7454) was submitted, but registration and live redirects have not been verified for this snapshot. Module version IRIs identify alpha.5; live version-specific redirects remain unresolved. No external ontology imports are used.

## 1. Current implementation

The implementation comprises four foundational modules (entity, relation, epistemology and context), a root import entry point, a term inventory, minimal SHACL constraints, synthetic fixtures, a predicate registry prototype and executable Python validation and tests. Existing term IRIs and import topology are retained from Alpha 1. Only `PersistentEntity` versus `Occurrence` is broadly disjoint. The canonical proposition vocabulary and non-projection policy follow ADR-02/06.

Alpha 2 adds `signatureKind`, `signatureTargetIRI` and `registryIdentifier`. The synthetic predicate registry is separate from instance data and pinned by a SHA-256 sidecar. This checks fixture integrity; it is not a trust signature, a production registry or an enforcement mechanism for immutability across registry releases.

The procedural validator checks registry declarations and ground Boolean abstract syntax trees (ASTs), including ordered RDF list integrity, arity, cycles, shared list tails, resource/literal distinctions, reverse object signatures, explicit class evidence, exact datatype constraints and legacy `contentKind` consistency. It does not evaluate truth or project quoted atoms as asserted facts. Missing explicit type evidence is a validation failure, not logical negation. RDFLib lexical checks cover supported datatypes only; unknown datatype lexical validation is rejected. The loading helper disables RDFLib literal normalisation and is intended for single-threaded use.

### Alpha 3 temporal profile

The existing context module is extended rather than introducing a new import IRI. `TemporalContext` specifies qualification state, comparison domain, extent kind and named `TemporalEndpoint` resources. `CivilDate` uses timezone-free Gregorian dates (years 0001–9999); `OffsetInstant` uses explicitly offset-aware xsd:dateTime or xsd:dateTimeStamp lexical forms. The procedure compares exact rational seconds after UTC offset adjustment, not Python microsecond-rounded timestamps. Use the existing lexical-preserving `parse()` helper from `validate_expressions.py` for RDF input. Date-only points are not mapped to midnight. Unsupported calendars, leap seconds, 24:00, out-of-range UTC values and malformed lexical forms are rejected. Extremely large fractional fields are subject to Python resource/length limits.

Exact intervals use [start,end); imprecise endpoint values use closed possibility ranges, and the admissible endpoint pairs satisfy start < end. Unknown endpoints are bounded only by the supported domain; unbounded means the appropriate infinity. Ongoing status is a separate `ongoingAsOf` observation and does not change an endpoint into infinity. `validate_temporal_graph` checks explicit temporal contexts and objects of supported temporal links. Graph validation is a separate operation from comparing one extent. Date-only, timestamp and imprecise values can be compared only within their declared domain; cross-domain conversion is not yet implemented. Membership and availability return the ADR-04 outcome categories; no probability, truth or causality is inferred.

Validity (`hasValidity`), observation (`observationTime`), reference period (`referencePeriod`), publication (`publicationTime`), audience availability (`hasAvailability` / `availabilityTime`), local recording (`recordingTime`) and correction effectiveness (`revisionEffectiveTime`) are distinct links. The legacy `recordedAt` vocabulary remains but the new comparator requires the qualified `recordingTime` representation; no automatic legacy conversion is performed. `availability` uses explicitly linked availability evidence identifiers for the exact requested audience; publication alone is not evidence. Its output is relative to the supplied records; an evidence identifier is not evidence authentication. Missing evidence gives an indeterminate result. No audience hierarchy is inferred.

`local_snapshot` takes an explicit correction family, recording/availability cutoff and effective cutoff. An optional audience selects the evidence-availability rather than local-recording view. Corrections are selected only when their cutoff conditions and lineage are definite; uncertainty is reported separately and competing eligible correction heads remain contested. The `selected` set is the definite-evidence frontier, not a guarantee that no unknown correction exists; consumers must inspect `uncertain` and `contested`. The procedure never deletes or mutates source records. This is a bounded correction-family algorithm, not a complete historical KG retrieval engine. It does not prove provenance authenticity, resolve source disagreement, or define when evidence itself has been revised.

### Alpha 4 provenance and evidence profile

The context module extends the existing import closure without a new module IRI. SourceWork and SourceVersion are separate; contributor assignments identify an agent and role without inferring invention. AssertionAct, ExtractionActivity, DerivationActivity, AssertionRecord and ProvenanceRecord have distinct record identities. The original asserting agent is independent of the extractor or assessor. Approved records require an explicit source profile (CorpusDerived, Derived or Direct), a proposition, stance, explicit applicability and validity contexts, exact qualified recording time and provenance. Corpus-derived approval requires a named, explicitly typed source version and a nonblank locator in each provenance record; derived approval requires inputs and a versioned method; direct approval requires an original act and asserting agent. Candidates may lack anchors. This is structural eligibility for review, not authentication, proof of locator precision, or evidence that an approval is justified. The validator detects cyclic supplied derivation lineage. Legacy temporal-only candidate fixtures remain partial records, not complete approval fixtures.

EvidenceAssessment records are independent of both sources and assertions. Each requires a kind, target, assessor, versioned method, qualitative conclusion and at least one typed evidence item linked to a source version. A numerical value requires an identified decimal scale with explicit inclusive bounds and unit designation. Extraction confidence targets an extraction activity; source reliability targets a source version; statistical and model uncertainty currently target propositions in this bounded profile; epistemic evaluations target propositions or assertion records. The latter kinds will need refined domain-specific targets and methods in later modules. Supports/Challenges/Inconclusive are a minimal qualitative vocabulary; they are not universal categories for all future assessment methods. No universal confidence score or aggregation is implemented. Identical assessments remain independently identifiable. Scientific role assignments are checked separately from assertion stance. All checks use explicit RDF data, not a reasoner or graph mutation. Provenance and temporal/expression validators are complementary; the new validator does not itself run complete expression or temporal-graph validation. Unknown mandatory anchors cannot be satisfied by missing RDF values; free-text locator authenticity and sentinel recognition are not verified. No automatic fact projection, source trust evaluation or proof verification is performed. PROV-O mapping and complete record-closure recovery remain outstanding.

### Alpha 5 scientific record profile

The existing context module adds nine classes and fifteen object properties. Model identity, family membership, model specification and actual application are separate; a specification references one explicitly typed model, an application references one specification, and results reference both a proposition and a specification. Model and specification are declared disjoint. A single proposition can serve as an assumption in one specification and a hypothesis in a separate investigation. The new named role vocabulary is validated for explicit scientific contexts; legacy role records remain subject to the previous validator. Necessary and sufficient condition roles target results, but this does not prove either relation. Specification components can reference named content; mathematical typing and variable binding are deferred.

Comparison records distinguish extension, generalisation, specialisation, relaxation, conditional equivalence and alternative formulation. They link two distinct named specifications and an assertion record; conditional equivalence requires explicit proposition conditions. This scaffold neither verifies the comparison assertion expresses the claimed relationship nor requires its full provenance, and cannot establish a mathematical equivalence, parameter mapping or actual relaxation. Contributions link a named agent, model, source version and contribution kind; attribution is not verified and authorship alone does not generate a contribution. ScientificTheory is a vocabulary scaffold. Intended uses, application evidence, proof links, empirical results and full mathematical components remain deferred in accordance with the proposed later profiles SCI-03–08 and MAT-01–07. No automatic truth projection, identity merging or universal equivalence inference is added. The synthetic scientific fixture is intentionally partial and is not a complete assertion or provenance fixture. Scientific checks do not invoke the other validators. These tests provide partial evidence for SCI-01/02 and CQ-05/29/71; CQ-78 and the mixed/later profiles are not certified. No new module IRI is required.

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
| `constraints/provenance.ttl` | Structural approval and assessment SHACL slice |
| `scripts/validate_provenance.py` | Explicit provenance and assessment validation |
| `tests/fixtures/provenance_positive.ttl` | Synthetic source, attribution, derivation and assessment records |
| `tests/test_provenance.py` | Positive and negative provenance tests |
| `constraints/science.ttl` | Structural scientific SHACL slice |
| `scripts/validate_science.py` | Explicit scientific record validation |
| `tests/fixtures/science_positive.ttl` | Synthetic partial scientific record fixture |
| `tests/test_science.py` | Scientific record regression tests |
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

### Current Alpha 5 evidence

Executed `python -m pytest -q --disable-warnings` from the extracted Alpha 4 baseline extended to Alpha 5: **85 passed, 8 skipped, 579 warnings**. The eight skipped cases require pySHACL, unavailable in this runtime. An initial bare `pytest` invocation failed during collection due to the module search path; the documented `python -m pytest` invocation succeeded. Ontology union: 745 triples, 52 classes, 77 object properties and 15 datatype properties. All previous tests retained. No OWL reasoner/profile checker was executed. The tests validate structural records, not scientific truth or complete competency coverage. No live W3ID verification or GitHub writes were performed.

Historical Alpha 4 evidence below is not current evidence.

Current Alpha 4 suite executed against the implementation derived from uploaded `effo-main (2).zip` (commit 1f9229b96a5226ffbf442f2b4e669e6b4a8f0b9a):

```
71 passed, 6 skipped, 579 warnings
```

RDFLib 7.5.0; pySHACL unavailable. Six skipped tests are positive/negative contextual, temporal and provenance SHACL cases. The ontology union has 605 triples, 43 classes, 62 object properties and 15 datatype properties (120 inventory terms). All previous tests retained. New tests cover approval prerequisites, competing attributed claims, original attribution and separate extractions, derivation cycle rejection, assessment identity, target kinds, scale bounds and missing evidence. These support PRV-01–05 and EPI-01–03 and selected aspects of CQ-19, CQ-45, CQ-46, CQ-71, CQ-79 and CQ-80. They do not establish full competency coverage, formal non-entailment, OWL profile compliance or SHACL conformance. The source snapshot specifications are unchanged. No live W3ID checks or external imports performed.

### Historical Alpha 3 verification (not current evidence)


On 8 December 2026, the complete Alpha 3 Python suite was executed against the implementation derived from the uploaded `effo-main (1).zip` snapshot (commit a7618147fe205e2b9dce99852ed474055ecfe223):

```text
52 passed, 4 skipped, 579 warnings
```

Environment: RDFLib 7.5.0, pytest 9.0.2 (the direct development pin is 8.3.5), pySHACL unavailable. The four skipped tests are the positive and negative contextual and temporal SHACL cases; no SHACL conformance result is claimed. The warnings are parser warnings. The ontology union contains 418 RDF triples, 36 classes, 42 object properties and 10 datatype properties. The registry inventory covers these 88 declared classes and properties, not all individuals. All previous Alpha 2 tests were retained. New tests include 1,125 finite civil-date range cases checked against direct endpoint enumeration, exact fractional seconds and offset equivalence, date-only/instant incomparability, invalid input, uncertain/unbounded endpoints, boundary membership, audience availability (CQ-75), independent temporal axes (CQ-76), local and audience correction snapshots (CQ-77), contested branches and malformed records. These are targeted evidence for ADR-04 and TMP-01–05, not closure of those requirements or complete executable competency contracts. No formal OWL profile checker or reasoner was executed. Absence of directly stored quoted triples is not proof of logical non-entailment.

Historical evidence: Alpha 1 reported 5 passed and 2 skipped; Alpha 2 reported 28 passed, 2 skipped and 579 warnings. Neither is current Alpha 3 evidence. All 11 architectural specification files from the source snapshot remain byte-for-byte unchanged.

## 5. Remaining limitations

- Temporal profile is experimental. Complete OWL-Time mapping, named cross-domain conversion, general-purpose temporal retrieval, source/evidence verification, observation modelling, legacy migration, all linked-record constraints and full competency test contracts remain outstanding. `ongoingAsOf` is a bounded consistency check, not a complete theory of ongoing events.
- Provenance and assessments are partial experimental profiles. Source authentication, full recovery, PROV-O alignment and complete constraint coverage remain pending, as do complete scientific model profiles and mathematical and quantitative modules.
- The fixture registry is not a production financial predicate vocabulary. Full IRI grammar, version lifecycle enforcement, full datatype lexical coverage, controlled vocabulary declarations and general-purpose graph import remain incomplete.
- Structural identity canonicalisation and complete record validation remain outstanding. Recursive expression traversal may require an iterative implementation for extremely deep inputs.
- Full SHACL execution, OWL 2 DL profile checks, consistency and satisfiability reasoning, formal non-entailment, interoperability and executable competency tests are outstanding.
- The 47 proposed foundational requirements must not be represented as satisfied by this experimental slice.

## 6. Next increment

Phase 1.1f: mathematical and quantitative foundations. Then uncertainty and causality, followed by the applicable release gates.

## Alpha 6 — Phase 1.1f.1: formal mathematical foundations

Current version: `0.1.0-alpha.6`. Baseline: uploaded `effo-main (3).zip` (Alpha 5). Previous notes below/above are historical, not current version declarations. The existing context module was extended to avoid a new W3ID import route. Existing specifications remain unchanged.

### Supported experimental profile

Mathematical objects (sets, scalars, vectors, matrices, functions) are distinguished from expression syntax, symbol declarations and recorded notation. The executable subset is real/Boolean syntax, not a solver. Decimal literals represent exact finite decimals; no general real-number encoding is claimed. Operators are fixed in `scripts/validate_mathematics.py`: binary real addition, subtraction, multiplication, division; real equality and less-than; binary Boolean conjunction and unary negation. Division is syntactically typed but definedness (including division by zero) is not checked. Single-variable universal and existential real quantifiers require Boolean bodies. Operator identifiers are declared in RDF; signatures are currently Python constants, not a separately versioned external registry.

Each record has a named interpretation context, a root and an explicit set of free symbol declarations. Each bound declaration is owned by its binder; reuse outside its lexical scope is rejected. Ordered RDF operand lists preserve argument order. All expression nodes reachable from a record are checked for constructor fields, arity, types and cycles. Unreferenced expression nodes are not covered. Explicit RDF typing is required; no inferred class membership is used by this validator. A structural key replaces bound symbols with lexical binder distances while preserving free symbol IRIs. This is a comparison tool only, not a globally unique proposition identifier, semantic equivalence test or substitution algorithm. Roles are declared and checked for Boolean sort where applicable; truth, theorem status, and whether a statement really is an identity or definition are not verified. Source notation is stored independently; its correspondence to the structured syntax is not parsed or certified.

Function records require explicit domain and codomain set records, but the mapping itself is not validated. Vector and matrix classes are scaffolding only. No unit conversions, optimisation, stochastic expressions, symbolic calculus, proof checking, numerical evaluation, general alpha-conversion/substitution, or OpenMath/MathML round-trip is implemented. MAT-01/02/04/06 are partially addressed; no requirement is certified complete. MAT-03/05/07 and full mathematical validation remain outstanding. Mathematical requirements were allocated to later profiles in the proposed baseline; this experimental increment does not silently change that release contract.

### Test evidence

`python -m pytest -q --disable-warnings` in the extracted repository: 101 passed, 10 skipped, 579 warnings. Baseline: 85 passed, 8 skipped. SHACL tests skipped because pySHACL is unavailable. No OWL reasoner or profile checker executed. The mathematical fixture is synthetic and not a complete scientific assertion record. W3ID activation was not checked.

See `docs/references/mathematical_foundations.md` for the reference register. No books are distributed with this package.

## Alpha 7 — Phase 1.1f.2: bounded quantity semantics

Current version: `0.1.0-alpha.7`. Baseline: distributed Alpha 6 archive. Earlier version notes are historical. MAT-03 and MAT-05 are partially addressed, not certified complete. The existing context module is extended; no new ontology import IRI is required.

Quantity values separate the exact finite decimal magnitude, semantic kind and unit. A bounded Python profile recognises monetary amounts in GBP and USD, probabilities in ratios and percentages, rate differences in ratios, percentages and basis points, and elapsed durations in seconds and minutes. Conversions use exact rational arithmetic. Cross-currency conversion is rejected, not inferred from dimensional equality. Ordinary addition of probabilities is rejected pending explicit event semantics; distinct kinds cannot be added even if dimensionally alike. Monetary addition checks currency but not economic comparability (valuation date, accounting basis, consolidation or stock/flow status); callers must establish those separately. No interest-rate annualisation, FX observations, general dimensional algebra, unit registry versioning, measurement uncertainty or QUDT mapping is implemented. The unit profile is hard-coded and does not interpret arbitrary external RDF unit declarations. The SHACL shape is structural; Python enforces the additional bounded semantics. No textbooks are redistributed.

Validation: `python -m pytest -q --disable-warnings`: 117 passed, 12 skipped, 579 warnings. SHACL tests skipped because pySHACL is unavailable. No OWL profile or reasoner check was executed. W3ID registration status not checked. Next: optimisation, probability and statistical foundations.

## Alpha 8 — Phase 1.1f.3: optimisation, probability and statistical foundations

Current version: `0.1.0-alpha.8`. Baseline: distributed Alpha 7 archive (117 passed, 12 skipped). The existing context module is extended without a new import IRI. All existing term identifiers are retained.

The optimisation profile validates a real objective, explicit minimisation/maximisation direction, at least one real decision symbol in the common interpretation context, and Boolean constraints in that context. Other free symbols can represent fixed inputs. Unconstrained problems are permitted. It does not solve problems or establish feasibility, boundedness, convexity, differentiability or optimality.

The finite probability profile assumes the full power set of an explicitly enumerated nonempty sample space. Each named outcome must have exactly one nonnegative decimal mass, with total exactly one; zero mass is permitted. Real-valued finite random variables require exactly one finite decimal value per outcome. Event probability, expectation and variance use exact rational arithmetic. General sigma algebras, continuous distributions, conditional probability, independence, stochastic processes and distribution families are not implemented. The random-variable profile uses its own explicit outcome mapping, not a general mathematical-function validator.

Statistical inference records distinguish procedure, dataset, target symbol and a coarse method category. Point estimates link to a quantity record. Interval estimation and hypothesis testing are vocabulary categories only; no interval or test-result computation, estimator evaluation, data validation, sampling assumptions or inference correctness is claimed. Synthetic fixtures are partial records, not complete contextual assertions. The existing Python validators require explicit types; SHACL shapes cover only a subset of the new structure. Unlinked nodes and arbitrary subclass instances are not exhaustively validated.

Validation: `python -m pytest -q --disable-warnings`: 135 passed, 14 skipped, 579 warnings. All skipped tests require unavailable pySHACL. No OWL profile or reasoner check, live W3ID verification or full competency-question certification was executed. Next: uncertainty and causality. No new textbook is required for this increment.

## Alpha 9 - Phase 1.1g: uncertainty and causality

Current version: `0.1.0-alpha.9`. Baseline: distributed Alpha 8 archive (135 passed, 14 skipped). Existing context module extended; no new ontology import IRI. Experimental scope, not certification of EPI-04 or an expansion of the approved release scope.

Causal edges are model-local records, not asserted world-level causal relations. Graph profiles distinguish acyclic and feedback structures. Both validate named variables, edge membership and uniqueness; the acyclic profile additionally rejects cycles. Self-loops are outside both profiles. Graph surgery removes incoming edges to fixed intervention targets in a DAG without mutating the source graph. It does not identify effects or supply structural equations, probabilities, or causal discovery. Feedback graphs are representable but have no solution semantics here. Query records distinguish observation-only, intervention-only and counterfactual queries containing factual observations and hypothetical assignments. This is a restricted syntax, not a complete counterfactual estimand or evaluator; no conditional interventional query, general SCM, latent confounding, causal evidence integration, or do-calculus implementation. Assignments use real-valued symbols and finite decimals; semantic domain membership is not verified. No automatic causal inference from graph paths or associations. The no-world-triples test checks explicit triples only, not OWL non-entailment.

Uncertainty descriptions distinguish aleatory, parameter, structural and ambiguity categories, with explicit named targets and versioned methods. Categories need not be mutually exclusive; this is not a complete uncertainty taxonomy or propagation calculus. Existing evidence assessments remain separate; no aggregation or truth inference. Partial synthetic fixtures do not claim full contextual assertion conformance. SHACL is structural and covers only part of the profile; Python checks explicit types and graph-level invariants. The Pearl reference register records the selected source sections and boundaries; no book content redistributed.

Validation: `python -m pytest -q --disable-warnings`: 148 passed, 16 skipped, 579 warnings. pySHACL unavailable; no OWL profile or reasoner check, live W3ID verification or complete competency-question certification. Next: comprehensive formal validation and remediation before release.
