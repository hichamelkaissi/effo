# Economic model extensibility and the ontology / knowledge-graph boundary

Status: architectural contract for subsequent EFFO development. This document introduces no new OWL entailments and does not revise earlier ontology versions.

## Scope

EFFO defines reusable economic and financial concepts and their semantic relationships. It is **not** a catalogue of every paper, numerical calibration, economic theory, or model variation. Published model instances, article-specific assumptions, proofs, parameter values, empirical results, and author attributions ordinarily belong in knowledge graphs or test/reference datasets governed by EFFO.

An `e:ModelSpecification` is open-ended. The possibility of a novel model, a new family, an unclassified model, or a cross-domain hybrid is not exceptional. All models in every economic and financial subdomain may be changed. A family label is descriptive and must never become an exhaustive enumerated list.

## Ontological invariants

1. **Model identity is not model family.** Two specifications sharing a family may have incompatible assumptions or results. A model may have multiple family labels or none.
2. **Model identity is not model version.** A revision, reinterpretation, extension, simplification, or independent reconstruction is represented without identifying predecessor and successor.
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
