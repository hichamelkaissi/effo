# G9 — Qualified reasoning, epistemic revision and downstream KG interoperability

**Release status:** experimental acceptance overlay (not an EFFO production TBox change).

**Scope:** integrates the *existing* G1, G3, G4, G5 and G7 mechanisms; runs in conjunction with, but does not substitute for, G8's independently adjudicated unseen-research benchmark. No ontology-module imports or domain-specific classes are added. This document specifies testable contracts, not claims of independent scientific competence.

## Design principle

The same formal dependency structure can occur in monetary economics, financial networks, energy systems, healthcare, biological systems and unfamiliar domains, but a structural match does not certify its physical, causal, legal, mathematical or empirical interpretation. EFFO is an ontology that supports downstream knowledge-graph construction, **not** a populated knowledge graph. Derivability is conditional on nominated model premises, an attribution is not endorsement, and an assessment is not knowledge or truth.

This follows the methodological cautions in J. Nagel, *Knowledge: A Very Short Introduction* (notably chapters on the analysis of knowledge, testimony and contextual standards), and P. Godfrey-Smith, *Theory and Reality*, 2nd ed. (notably evidence and induction, scientific models and theory change). Neither book supplies a universal OWL axiom of scientific truth.

## Contract

`scripts/g9_integrated_reasoning.py` operates on a disposable RDF application graph and produces a JSON evaluation report and a TriG dataset with **five named graphs** (those without records may be absent as named graph blocks after serialisation; the manifest lists all five):

| Graph | Included records | Explicit exclusion |
|---|---|---|
| `manifest` | Snapshot fingerprint and names of evidence graphs | Truth certification |
| `attributions` | EFFO `AssertionRecord`, `ProvenanceRecord` and source-version links; source attribution | World-level assertion of source claim |
| `review` | Individual Guardian dispositions, challenges, evidence dependence, authentication and revision records | Forced agreement or automatic epistemic verdict |
| `conditional` | G1 reified `ScientificResult` proofs; G4 reviewed bridge activations; G5 warranted *reified* conditional statements | Raw assertions of derived external-world facts |
| `candidates` | G5 proposed structural matches, G7 proposed missing premises and hypothetical conclusions | Automatic premise adoption, missing-as-false, ontological axioms |

The `urn:effo:g9:` namespace is **application-level output metadata**, not a new EFFO OWL TBox vocabulary. RDF `rdf:Statement` reification does not assert the reified subject–predicate–object triple. Graph identity and hashes are reproducibility tokens and not authentication, confidence, paper-understanding or provenance certification.

### Epistemic boundaries

- G1/G4 derivations are valid *within* their adopted model, premise set and application context. G4 transfers require adopted bridges and supported, unchallenged Guardian warrants.
- G5 rule-level review tokens are not the same as full G3 claim-level `GuardianInferenceWarrant` records. G9 **explicitly reports** when G5-only warrants are reviewed by G5 but are outside G3's full warrant contract. Any actual claim-level Guardian record and its associated status remain subject to G3 audit.
- Recorded `GuardianEpistemicDisposition` nodes remain separate, including contradictory, concurrent, historically superseded or context-dependent assessments. A linkage from a G1 result to an epistemic assessment occurs **only** via an explicit application-level `g9:EvaluationBinding` with `g9:status "adopted"` and an exact proposition and evaluation-context match. No OWL equivalence is asserted between scientific and model contexts.
- G7 assumptions are **proposed questions** and are never injected into G1, G4, G5 or the exported object graph.
- A source update alone does not activate any reasoner premise; a missing or withdrawn premise can make a consequence no longer derivable, not false.
- The default G3 audit gate **blocks export** on malformed attribution, disposition or full claim-level warrant records. `strict_audit=False` returns a blocked diagnostic report and an empty dataset, not an unsafe partial export.

### Snapshot semantics

`snapshot` reevaluates the immutable input; `compare` recomputes **both** snapshots. The comparison distinguishes `new`, `no_longer_present`, `retained` and `changed_support` for seven families: model-scoped consequences, G5 conditional results, G5 structural candidates, G7 hypotheses, source attributions, Guardian dispositions and other Guardian records. Historical results are not deleted or rewritten. The comparison is not an OWL-based truth-maintenance system and does not infer that withdrawal implies negation.

## Run from repository root

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_g9_integrated_reasoning.py
python -m scripts.g9_integrated_reasoning snapshot \
  --input tests/fixtures/evaluation/g4_transfer_cases.ttl \
  --output-json validation-results/g9-snapshot.json \
  --output-trig validation-results/g9-qualified-view.trig
```

To compare an original application graph with a revised one:

```bash
python -m scripts.g9_integrated_reasoning compare \
  --input path/to/before.ttl --after path/to/after.ttl \
  --output-json validation-results/g9-snapshot-delta.json
```

The export can be loaded into an RDF dataset or triplestore for queries of claims and **qualified** conditional results. Do not collapse named graphs into an unqualified factual graph or infer universal equivalences from G5's application-local predicate mappings. Applications extracting from LLMs or research papers must keep source locators, versions, reviewer identity and candidate records separately and evaluate extraction fidelity independently.

## Acceptance requirements

1. Run G3–G9 unit regressions without failures, skips or xfails. Report CI status rather than inferring it from local execution.
2. Demonstrate G4 multi-model transfer and no promotion of attributed claims or transferred premises to factual assertions.
3. Show G5 conditional and proposed outputs in different named graphs and that a G7 hypothetical missing premise is never asserted.
4. Preserve conflicting review dispositions, their evidence dependencies, authentications, challenges and historical revisions.
5. Demonstrate changes to derivations and reviews through independently recomputed, version-qualified snapshot comparisons.
6. Demonstrate TriG export/import of qualified statements while preserving context, model and source identity; no `owl:sameAs` or global property equivalences are generated.
7. Report limited warrant-audit coverage honestly; do not claim automatic paper interpretation, knowledge evaluation, causal identification, proof of universal applicability or full FIBO/XBRL interoperability.

**Current scientific acceptance:** benchmark execution on independently selected, independently formalised and independently adjudicated unfamiliar papers remains **unassessed** (G8 protocol and G10 release gates). This G9 suite is regression and engineering evidence only. The programme should not be declared complete before the real held-out benchmarks pass.
