# Phase 3.8c — Signalling and Screening

## Scope

This extension represents sender–receiver games, hidden characteristics, signal choice, receiver responses, screening menus, type-dependent costs, participation constraints, incentive compatibility, off-path beliefs, adverse selection and moral hazard. These are **model-dependent descriptions**, not claims that actual agents necessarily optimise or have the stated information.

## Epistemic commitments

A private type is an attribution to a `GameParticipantAttribution` in a `ModelSpecification`. It is not an asserted fact about an `EconomicAgent`. A sender signal is not automatically a truthful disclosure, a receiver posterior is not automatically justified knowledge, and a pooling or separating classification does not itself establish equilibrium.

Incentive compatibility and participation are separately stated propositions. Applicability of a theoretical result requires an assessment for **every registered premise** in the same model. The `assumptions-satisfied` flag records premise adoption, not mathematical proof or empirical confirmation.

The versioned profile imports the Phase 3.8b information-structures profile, retaining earlier version pins.

## Competency questions

1. Which model-specific types, signals and sender/receiver strategies are associated with a signalling candidate?
2. What is the model-specific cost of a signal for a given attributed type?
3. Which contracts belong to a screening menu, and which incentive-compatibility and participation conditions are attached?
4. Is an off-path belief attributed to a model receiver rather than asserted as an observed fact?
5. Have all premises supporting a separating, pooling or existence claim been assessed in the same model?
6. Does a stated candidate remain distinct from a verified equilibrium and from claims about real-world behaviour?

## Intellectual sources

- Osborne and Rubinstein, *A Course in Game Theory* (1994), particularly Bayesian and extensive games with imperfect information.
- Spence, *Job Market Signaling* (1973), foundational signalling motivation; Rothschild and Stiglitz, *Equilibrium in Competitive Insurance Markets* (1976), screening motivation. These last two works are contextual references, not newly uploaded books or machine-verified proof imports.
- Nagel, *Knowledge*, and Godfrey-Smith, *Theory and Reality*, provide our interpretive discipline about belief, truth, justification, models and evidence.

## Limits

OWL and SHACL encode vocabulary, linked provenance and declared consistency constraints. They do not solve general sender–receiver games, verify inequalities symbolically, or establish existence and uniqueness of perfect Bayesian equilibria. Detailed equilibrium refinements remain a separate Phase 3.8d task.
