# Phase 3.6 — Welfare Economics and Social Choice

This module distinguishes **positive economic description**, **formal derivation**, **ethical appraisal**, and **epistemic justification**. Welfare judgements are explicitly indexed to a model and a normative principle. Neither Pareto efficiency nor a social welfare functional establishes moral truth or public consensus by itself.

## Conceptual scope

- Social alternatives, preference profiles, collective rankings and choice correspondences, including set-valued choice.
- Formal aggregation procedures and social choice axioms, with explicit admissible domains.
- Welfare functionals, interpersonal comparability assumptions, distributive justice and rights constraints.
- Conditional impossibility claims, including potential Arrow-style conditions. No impossibility result is asserted universally or machine-proved by this ontology.
- Attribution to actual economic agents **or** model-agent representations, with exclusive and model-consistent types.
- Separation of normative premises and empirical evidence, including identifiable sources.

## Model and epistemic commitments

Every conditional rule identifies its registered premises, conclusion and source. An application identifies a model, the rule, epistemic evaluation context, and premise assessments. `assumptions-satisfied` requires explicit adopted assessments for **every** registered premise; `assumptions-violated` requires a rejected registered premise; `unresolved` requires at least one absent or unadopted premise and no rejected premise. These are dispositions of a *model-relative rule application*, not formal proofs.

Examples are synthetic specifications, not evidence about actual electors or institutions. For an actual participant, use `wfActualAgent` and `EconomicAgent`. For a representative participant, use `wfModelAgent` and `ModelAgentRepresentation` together with its `representedInSpecification` model link. The two kinds of attribution must not be merged.

Normative conclusions may be disputed even when formal premises are adopted. Evidence about actual welfare or social choice requires a separate epistemic assessment and source. This maintains the distinctions between justification, truth, and scientific adequacy emphasised by Jennifer Nagel's *Knowledge* and Peter Godfrey-Smith's *Theory and Reality*.

## Domain-specific competency questions

1. Which normative principle supports an appraisal of a particular feasible social alternative?
2. Is a ranking derived from model-attributed preferences, or supported by evidence about actual people?
3. Which collective-choice axioms and domain restrictions enter a registered impossibility claim?
4. Are **all** premises of a conditional social choice result explicitly adopted in the model?
5. Does a disputed right or distributive principle conflict with a stated welfare criterion?
6. Which source supports an empirical social-choice claim, as distinct from a formal model statement?

## Validation scope

The versioned 23-module profile checker verifies import closure, byte-pinned ontology identities and registered terms. SHACL checks structural consistency, model agreement, participant-attribution integrity and explicit conditional applicability. Neither mechanism establishes theorem proofs, empirical truth or the philosophical correctness of a normative principle.

**References for theoretical review:** Arrow, *Social Choice and Individual Values*; Sen, *Collective Choice and Social Welfare*; Mas-Colell, Whinston and Green, *Microeconomic Theory*; Jehle and Reny, *Advanced Microeconomic Theory*. These are recommended verification sources rather than claims that all edition-specific results have been cross-checked here.
