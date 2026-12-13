# EFFO evaluation Gate 1 — shared inference and epistemic boundaries

**Role:** Additive, domain-neutral reasoning capability. **Status:** locally tested; full-repository CI/HermiT acceptance pending upload. **Scope:** no claim that an unseen paper, causal mechanism, legal requirement or economic model has been empirically verified.

## Baseline and objective

The previous Gate 0 inventory and independent benchmark contract remain in force. Gate 1 is deliberately *not* a new domain ontology or populated knowledge graph. It preserves the existing scoped conditional engine, model/assumption vocabulary, Guardian evidence assessments and OWL truth conditions, while enabling **inspectable positive deductions** and **snapshot-based dependency-sensitive re-evaluation**.

At packaging time the repository `main` head was `f6dedea77c0fbb0462496e81ed5ac648e0e5706b` (Gate 0). This ZIP is an overlay and is not automatically committed.

## Changed/new files

- `ontology/extensions/reasoning/scoped-conditional-inference.ttl` — existing optional module, patch release `0.1.0-alpha.2`, adds three object properties only:
  - `resultAppliedRule`: which explicitly adopted rule generated one `ScientificResult`.
  - `resultPremise`: the exact direct proposition identifiers used by that rule.
  - `resultDependency`: one **deterministic, acyclic witness** for an inferred direct premise; when alternatives exist they retain separate result records.
- `scripts/scoped_conditional_reasoning.py` — backward-compatible `derive_model_results` unchanged in its four output predicates, with two opt-in APIs:
  - `derive_model_results_with_trace(graph) -> Graph` returns the original results plus rule/premise/dependency triples. It never mutates the input.
  - `compare_model_snapshots(before, after) -> dict` recomputes results under two independently supplied graphs. It reports `newly_derivable`, `no_longer_derivable`, `still_derivable`, `changed_proofs`, and the explicit marker `assessment_status: not_assessed`. Every conclusion key is `(application, model, context, proposition)`.
- `tests/test_g1_scoped_reasoning.py`, `tests/fixtures/evaluation/g1_*.ttl` — non-KG synthetic test graphs, independent propositional model-enumeration oracle, proof dependencies, alternative proofs, model/context isolation and snapshot changes.
- `scripts/plan_g1_competencies.py`, `.github/workflows/g1-reasoning-acceptance.yml` — strict offline OWL import planner, dedicated pytest, independent OWLAPI/HermiT consistency/coherence, positive range/domain/superclass entailments and selected forbidden positive classifications.
- `docs/specifications/evaluation/g1-competencies.json` — versioned questions linking each acceptance claim to a test.

## Distinctions enforced

**OWL:** The three new optional object properties are ordinary domain/range axioms. They do not make `ScientificResult` equivalent to `AssertionRecord`, assert that a proposition is true, attach a Guardian warrant automatically, or derive financial events. No cardinality, universal, existential, inverse or property-chain assumptions are introduced.

**Conditional deduction:** Given explicitly adopted premises and explicit same-model/same-context Horn rules, the external engine computes a finite positive fixed point. An inferred proposition identifier is new when it was not among the adopted premises; the output is a *model-scoped information record*. This is not the same thing as OWL 2 DL entailment, and test results report them separately.

**Proof witness:** A result's witness links to the rule and direct inputs. Where two rules support the same intermediate proposition, both results are kept; downstream reasoning selects a deterministic first available witness. The witness is not a complete enumeration of all possible proofs. `changed_proofs` compares transitive witness fingerprints as well as distinct rule firings.

**Snapshot revision:** Remove an adopted premise or an applicable rule and re-run; some model-local consequences may cease to be derivable. This does not delete archival assertions or reverse a monotonic OWL entailment. A newly cited source alone does *not* automatically change adopted premises. A human or separately authorised process must make a new model-application/adoption decision. This makes evidence assessment, source authenticity, argument support and model derivability separable.

**Guardian:** Existing `GuardianInferenceWarrant`, `GuardianEpistemicDisposition`, `EvidenceAssessment`, dependence/defeater and as-of records remain the source of epistemic appraisal. Proof traces never fill Guardian status fields. A demonstrated formal conditional consequence is not automatically justified empirical knowledge.

## Locally executed checks and limits

The new Gate 1 acceptance regression has no intentionally skipped cases. It checks model-novel conclusions, three-domain synthetic composition, direct and transitive proof dependencies, alternative derivations, source independence, competing propositions, missing inputs, unseeded cycles, invalid model/context, deterministic result identity, a depth > 1000 chain and a small independent truth-table oracle for positive Horn implication. Tests deliberately retain unverified or contested claims as *records*, not world facts.

The GitHub workflow additionally fails on any skipped or unsuccessful test, checks full **local** import closure, and invokes the existing HermiT reasoner for the optional extension. Results of the new workflow **must not** be described as green before it runs on the uploaded commit. The user-facing Gate 0 *held-out paper benchmarks remain unassessed*; the synthetic examples are regression tests, not proof of generalisation to newly published work.

## Philosophy and scope

Nagel, *Knowledge: A Very Short Introduction* (2014), treats the distinction between belief, evidence and knowing as substantive; neither citation nor logical derivation alone establishes empirical knowledge. Godfrey-Smith, *Theory and Reality*, second edition, discusses the role and limitations of theories, models, observations and evidential testing in science. Accordingly, Gate 1 *only* certifies model-local consequence and inspectable provenance of the computation. It does not choose one epistemological theory, economic theory, institutional regime or legally binding framework.

Cross-domain examples are intentionally non-institution-specific. BoE, Federal Reserve and Basel mandates/requirements remain **versioned sources and application contexts**, not additional automatic rules. A particular application can explicitly adopt a regulatory or economic premise with the correct model/context, but the engine does not treat official publication as a logical rule or a truth certificate.

## Acceptance commands (repo root)

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_g1_scoped_reasoning.py
python -m scripts.plan_g1_competencies --output validation-results/g1-owl-cases
```

The dedicated CI workflow runs the equivalent tests and Java HermiT validation with the existing pinned dependencies. The pre-existing Foundation validation and Gate 0 evaluation should also run before a release decision.

## Boundaries of Gate 1

- The finite Horn engine is **not** a theorem prover for arbitrary first-order logic, non-classical logic or quantitative models.
- It does **not** automatically reassess scientific support when a paper is corrected; it detects formal derivability changes after *explicitly revised inputs*. Guardian review remains separate.
- Proof witnesses are local computational artefacts, not canonical financial entities, guaranteed explanations of any real-world event, or exhaustive argumentative justifications.
- Missing rules, data, negative assumptions and independent citations do not imply falsehood.
- G2 must run frozen, independently authored unseen-paper and interdisciplinary benchmarks before claims of generalisation.
