# EFFO architecture reconciliation — Phase 3: focused Epistemic Guardian distribution

**Status:** Reproducible derived candidate; not a canonical ontology replacement, formal release, epistemic endorsement or empirical validation.  
**Purpose:** Provide an opt-in, smaller, locally generated Guardian vocabulary for applications that do not need the complete specialist research model chain.  
**Historical source:** `ontology/extensions/epistemology/epistemic-guardian.ttl`  
**Frozen source contract:** `docs/validation/epistemic-guardian-profile-lock.json`

## 1. Architectural problem and non-destructive decision

The historical `epistemic-guardian.ttl` imports `effo-full-specialised-reasoning`, which in turn imports specialist economics and game-theory modules. Its historical closure contains 34 ontology documents. This was a legitimate integrated-validation arrangement but imposes considerable import breadth on users seeking only source authentication, inference warrants, defeaters, recorded reliance or belief revision.

The original Guardian ontology is byte-locked. Directly replacing its `owl:imports` statement would invalidate existing historical source hashes, downstream versioned import profiles and acceptance evidence. This phase therefore **does not edit it** and does not rewrite the specialist reasoning chain, term ownership or the fixed historical lock.

Instead, `scripts/build_guardian_focused_distribution.py` produces an **on-demand, derived OWL Turtle artefact** with a distinct distribution ontology IRI. The source Guardian's own vocabulary triples are copied unchanged; only the source module's ontology-level metadata is replaced. The derived ontology directly imports the two narrower prerequisites needed to declare the vocabulary's references:

- `https://w3id.org/effo/ontology/core/agents`
- `https://w3id.org/effo/ontology/epistemic-evaluation`

Their reviewed local imports supply the foundational vocabulary. The resulting focused import closure consists of **eight OWL documents in total**, including the generated distribution document itself. No source ontology, historical import, SHACL graph, registry or prior-run test report is modified.

## 2. Reproducible local generation

Run from the repository root with the locked development dependencies installed:

```bash
python -m scripts.build_guardian_focused_distribution
```

The default output is `validation-results/guardian-focused-distribution/` and contains:

- `epistemic-guardian-focused.ttl`: the derived, opt-in Owl Turtle distribution;
- `epistemic-guardian-focused-manifest.json`: exact source and prerequisite checksums, version/import metadata and non-certification flags.

For a custom output folder:

```bash
python -m scripts.build_guardian_focused_distribution --output /tmp/effo-guardian-focused
python -m scripts.build_guardian_focused_distribution --verify --output /tmp/effo-guardian-focused
```

Generation requires no network lookups. It verifies source and dependency SHA-256 fingerprints, ontology IRIs, ontology version IRIs, direct imports and the expected seven prerequisites against the unchanged historical lock. It fails rather than silently expanding the closure or adapting to a modified source. It checks that every EFFO class/property referenced as an OWL superclass, domain or range is declared in the focused closure. It checks RDF graph isomorphism of all Guardian vocabulary triples before and after materialisation.

The output is deliberately generated under `validation-results/` (or a separately specified path), **not** installed as a new file within `ontology/`. This avoids a second canonical term owner and avoids changing the full specialisation chain's unique import head. The output's distinct IRI identifies its **derived distribution role**, not a new implementation of the original Guardian or a public version-IRI resolution promise.

## 3. Semantics and epistemic safeguards

The derived file retains the source Guardian classes, properties, `rdfs:subClassOf`, `rdfs:domain`, `rdfs:range`, annotations and their identity exactly. It does not introduce `owl:sameAs`, `owl:equivalentClass`, `owl:equivalentProperty`, projection rules, assertions about actual financial positions, or test-result caches.

An authentic source, asserted rating, official institutional rule, reconciled accounting measure or supported inferential warrant **does not automatically establish economic truth**. Authentication, credibility, context, explicit premises, defeaters, reliance and independently verifiable economic outcomes remain separate. A source-supported claim can be important to study precisely because it was economically unreliable or misleading.

**The smaller distribution is not claimed to be logically equivalent to the historical 34-document reasoning closure.** It preserves the Guardian's *own asserted vocabulary triples*, but excluding unrelated specialist axioms can change any entailment that depends on those omitted axioms. Applications requiring the historical integrated specialist semantics must continue to import the canonical Guardian and its full closure. The source SHACL shapes remain separately usable and are not embedded into OWL. Passing these structural controls does not establish the truth of any source's claims or constitute general OWL 2 DL release certification.

## 4. Validation and compatibility

`tests/test_guardian_focused_distribution.py` includes positive and adversarial tests for the following contracts:

1. Exact Guardian and prerequisite fingerprints and the eight-document boundary.
2. Independent ontology identity and reviewed direct imports only.
3. Guardian vocabulary-axiom preservation, checked by graph isomorphism.
4. Deterministic output bytes and deterministic manifest.
5. Rejection of changed historical source and changed dependency bytes.
6. Rejection of undeclared added imports and of missing referenced classes, including if a test deliberately alters its synthetic lock.
7. Rejection of altered generated artefacts.
8. Rejection of writes into the canonical `ontology/` directory.

The tests run in the ordinary strict Python/SHACL suite. No test is skipped or excluded. The pre-existing OWL/HermiT, historic Guardian checks and unified-evidence contracts remain unchanged; they continue to validate the canonical complete ontology.

**Promotion boundary:** A future canonical Guardian migration would require a separately versioned source ontology, reviewed term ownership/IRI strategy, updated import and release locks, comparative entailment and non-entailment tests over synthetic bank-rating and institutional-authority examples, formal OWL 2 DL consistency/satisfiability evidence, and a deliberate release decision. This phase makes none of those approvals.
