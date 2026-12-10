# Economic model extensibility and the ontology / knowledge-graph boundary

Status: architectural contract for subsequent EFFO development. This document introduces no new OWL entailments and does not revise earlier ontology versions.

## Scope

EFFO defines reusable economic and financial concepts and their semantic relationships. It is **not** a catalogue of every paper, numerical calibration, economic theory, or model variation. Published model instances, article-specific assumptions, proofs, parameter values, empirical results, and author attributions ordinarily belong in knowledge graphs or test/reference datasets governed by EFFO.

An `e:ModelSpecification` is open-ended. The possibility of a novel model, a new family, an unclassified model, or a cross-domain hybrid is not exceptional. All models in every economic and financial subdomain may be changed. A family label is descriptive and must never become an exhaustive enumerated list.

## Ontological invariants

1. **Model identity is not model family.** Two specifications sharing a family may have incompatible assumptions or results. A model may have multiple family labels or none.
2. **Model identity is not model version.** A revision, reinterpretation, extension, simplification, or independent reconstruction can identify predecessor and successor without asserting that they are the same model.
3. **Lineage is not logical inheritance of theorems.** Changing one assumption can invalidate results proved for the predecessor. Each theorem retains its original model and premise scope. `e:EconomicModelChangeImpact` records any reassessment; a status is not an automated proof.
4. **Provenance is not truth.** An authentic publication can correctly document a mathematical claim without validating its empirical application. An overlooked source remains eligible for examination.
5. **Model roles are information specifications.** A modelled household, modelled bank or modelled representative agent must not be identified with a corresponding real-world economic actor.
6. **No future family limit.** Neither a fixed family enumeration nor an arbitrary maximum of one, two or three memberships is legitimate for generic model specifications.
7. **No universal textbook equations.** An Euler equation, representative-agent premise, transversality condition or two-period lifetime requirement may characterise one benchmark. It cannot be imposed universally on every descendant, revision or hybrid merely because of its label.

## Three distinct publication layers

| Layer | Responsibility | Canonical examples |
|---|---|---|
| Foundation and domain OWL | Stable, reusable concepts and relationships | ModelSpecification, Proposition, Assumption, CapitalAccumulation, EquilibriumCandidate |
| Optional benchmark / application constraints | Check the **explicitly declared** mathematical specification of a chosen benchmark, with scope and version | Two-period Diamond fixture, canonical Ramsey optimal-control benchmark |
| Reference examples and external knowledge graphs | Papers, authors, equations, datasets, instances, evidence, computed results, calibrated claims | A particular published variant relaxing lifetime assumptions |

Legacy Solow, Ramsey and Diamond vocabularies remain available for backward compatibility. Their very detailed SHACL shapes should be treated as **benchmark-specific contracts** until migrated to opt-in example profiles. Do not apply their requirements to arbitrary `e:ModelSpecification` instances. Do not assert `owl:equivalentClass` between a generic new model and a named textbook subclass merely to reuse a validator.

## Generic model-change handling

The existing `EconomicModelRevision`, `EconomicAssumptionChange`, `EconomicEquationChange`, `EconomicNovelModelRegistration`, `EconomicModelChangeImpact` and `EconomicModelEquivalenceAssessment` concepts support cross-domain evolution. They do **not** require creation of a new OWL module for each research paper.

For each externally registered model: identify a source version; identify the exact model specification; record optional families and lineage; describe retained, relaxed, added and removed assumptions **without forcing complete predecessor inheritance**; attach propositions to explicit premise/model contexts; separately document proofs and empirical warrants. A genuinely unrelated model may have neither a parent nor a textbook family.

## Compatibility and migration discipline

- Do not edit historical hash-locked OWL documents solely to make a model variation valid.
- Separate and version future benchmark validation profiles. Changes to benchmark acceptance tests must not loosen checks of the specifically declared benchmark.
- All generic architecture tests must accept a novel unclassified model and a model with arbitrary family count.
- Stage any removal of over-specific OWL terminology through a documented deprecation and migration plan, never an unreviewed deletion or replacement.
- An ontology is not made more scientifically useful merely by increasing its term count or creating a new module for each paper.

## The epistemic guardian's boundary

The ontology can express assertion provenance, defeaters, evidence dependence, claims, assumptions and model evolution. It cannot establish truth from labels, citation counts, author reputation or source authentication alone. Proof checking, empirical tests and counterevidence searches are separate processes; no SHACL "supported" label constitutes such a check.

## First implemented migration: opt-in benchmark completeness (Phase 4 consolidation)

The general macroeconomic constraints in `constraints/domains/macroeconomics/` now verify only the structural consistency and epistemic scope of fields **actually declared** by a research model. They do not require a canonical Solow savings law, Ramsey first-order system, or two-period Diamond household merely because the researcher used a historical model-family class. `mmFamily` is optional for a model which has no established family; if supplied, it must reference a macroeconomic model family. Likewise, the kind of a theoretical claim is an open-ended string rather than a four-item catalogue. The generic guard against an asserted `universally-true` claim kind remains.

To validate a **faithful reference implementation**, explicitly add one of the separate files below to the SHACL graph (alongside the relevant domain constraints):

- `constraints/benchmarks/macroeconomics/solow-swan-benchmark.ttl`
- `constraints/benchmarks/macroeconomics/ramsey-cass-koopmans-benchmark.ttl`
- `constraints/benchmarks/macroeconomics/diamond-olg-benchmark.ttl`

These are **opt-in acceptance profiles**, not OWL imports and not universal domain rules. They retain the original strict benchmark-component checks. Existing benchmark tests deliberately load them; application code assessing an unfamiliar paper does not. Domain-specific conditions on any explicitly supplied component, including model ownership, citations and support warrants, remain active in the default domain files.

The synthetic `tests/fixtures/domains/model_architecture_open_variants.ttl` demonstrates cross-domain model registration, model revisions with altered assumptions, an unclassified macroeconomic case, and an unfamiliar financial theory without a predecessor or existing family. No paper, equation or class for the new theory was added to the OWL TBox. The fixture describes candidate knowledge for validation, not authoritative published results.

This stage **does not delete or deprecate IRIs** for historically published Solow, Ramsey and Diamond terms. Removing their OWL declarations would break hash-locked import closures and existing users. Future reduction of term proliferation is a versioned vocabulary-governance exercise, not a covert history rewrite.

## Granularity audit and future vocabulary governance

The first migration examined the five current macroeconomic theory modules. They retain 75 (general macroeconomic models), 32 (model evolution), 42 (Solow), 57 (Ramsey) and 45 (Diamond) declared OWL terms, respectively. Those are **historical vocabulary counts**, not targets for growth. In particular, `SolowGrowthParameter`, `RamseyParameter`, `solowParameterName`, `ramseyParameterName` and `RamseySolowComparison` overlap with more general parameter and model-comparison concepts. They remain available because their existing ontology documents are hash-locked and consumers may reference their IRIs; they are **not** templates for creating one fresh ontology term per paper, model coefficient, named comparison or equilibrium equation.

Before introducing a new OWL term, record the competency question that cannot be answered using `ModelSpecification`, `Proposition`, existing model comparisons, the model-evolution layer or an instance record. If the difference is only a source-specific equation, an altered assumption, a parameter label or a benchmark completeness requirement, record it as external data or in an optional SHACL benchmark. Do not make the reusable ontology an inventory of particular research manuscripts.

This phase does not reassign existing IRIs to new domains or claim that a string-valued equation is a formally checked proof. The correct long-run way to retire redundant OWL terms is a separately versioned migration with mappings and compatibility tests, after downstream consumers and the current release locks are accounted for.

The legacy SHACL identifiers `MM42MacroTheoreticalClaimEnumShape` and `SOL43ClaimEnum` retain their names for compatibility. The first now checks an open datatype rather than a closed claim-kind enumeration; the second is available only when the Solow benchmark profile is intentionally selected. These identifiers are validation-layer resources, not new OWL terms.
