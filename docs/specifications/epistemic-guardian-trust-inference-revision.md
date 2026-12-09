# EFFO Epistemic Guardian 1 — Trust, inference and belief revision

## Purpose and scope

An authenticated economic record can establish an attribution within a bounded evidential scope without warranting all conclusions drawn from it. A source's citation frequency, publication status, institutional prestige or popularity does not make its statements true. The Guardian introduces **recorded authentication assessment**, **source-specific authority scope**, **explicit inferential warrants**, **evidence challenges**, **economic reliance** and **revisable dispositions**.

The extension intentionally **does not** implement autonomous fact-checking, reliability scoring, counterfactual causal identification, formal proof checking or truth determination. It supplies machine-checkable conditions for documenting an epistemic investigation. External tools and empirical work are needed to evaluate warrant strength.

## Core distinctions

- **Provenance / authenticity:** `GuardianRecordAuthentication` associates an `AssertionRecord`, its `SourceVersion`, an `AssessmentMethod` and a claim-specific `GuardianAuthorityScope`. The status `verified` means the *reported authentication check* succeeded; the ontology itself does not authenticate a document.
- **Authority / scope:** `GuardianAuthorityScope` identifies the exact proposition which a particular source is taken to document. Source authority is not a blanket presumption of truth.
- **Inference / warrant:** `GuardianInferenceWarrant` identifies the separate conclusion, premises, inquiry context and limitations; `supported` is an epistemic disposition, not the truth of the conclusion.
- **Defeaters / evidence:** `GuardianInferenceChallenge` links evidence to the exact inferential step challenged and may reuse the existing `DefeaterAssessment`. The pre-existing `EvidenceDependenceRecord` documents common data or methodological origins.
- **Reliance as economic action:** `GuardianRelianceRecord` identifies an actual `EconomicAgent`, the proposition it relied upon and the described decision or exposure. Its existence does **not** imply that the proposition was correct or that the claimed consequences were causally identified.
- **Revision:** two `GuardianEpistemicDisposition` records preserve a before-and-after evaluation of *the same proposition and context*. A `GuardianBeliefRevision` cites the new evidence and documents why the view changed; historical assertions remain intact.

## Adversarial rating-agency vignette (synthetic)

A report is independently authenticated as containing a high credit rating. The claim **"the agency assigned this rating"** can be supported by the report. The larger proposition **"the financial system is resilient"** remains open: it depends on credit quality, common exposures, correlated defaults, assumptions and other evidence. A bank's reliance upon the rating is a further economic event, distinct from epistemic justification. A record of shared rating assumptions or a contrary loss observation may challenge the inference without rewriting the genuine source record. `tests/fixtures/epistemology/guardian_rating_positive.ttl` illustrates this *synthetic* narrative; it is not an assertion about historical mortgage markets.

## Epistemic constraints

The SHACL shapes enforce required links and statuses for a conforming Guardian record. SPARQL checks require authentication sources, stated scopes and assertion provenance to agree; a revision must preserve proposition and context, but record a changed disposition. SHACL validation is a documentation contract, not a scientific truth test.

The new ontology imports `effo-full-specialised-reasoning.ttl`, adding one new document to the previous 33-document closure. Older ontology bytes and the Phase 4.2 32-module version lock remain unchanged. `scripts/check_epistemic_guardian_profile.py` checks the 34-module closure, byte hashes, ontology IRIs, new terms and registry. The existing specialised Java OWL 2 DL/HermiT gate discovers the new single import-chain head automatically.

## Competency questions

1. Which precise proposition does an authenticated source record actually establish?
2. Which additional inference is being made from the source, and on which premises?
3. What directly challenges that inference, independently of the authenticity of the record?
4. Which banks or other agents acted on the claim, and what decisions or exposures are recorded?
5. What new evidence prompted a change in a particular epistemic disposition?
6. Are purportedly corroborating source reports dependent on the same underlying evidence?

## Related theory and epistemology

This design retains the existing distinction between actual economic agents and model representations, between asserted propositions and their truth, and between formal derivations and empirical support. It is compatible with philosophical concerns about justification, evidence, fallibility and theory-ladenness, but does not claim to formalise any author's complete theory of knowledge.
