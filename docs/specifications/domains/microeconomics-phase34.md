# Phase 3.4 — Choice under uncertainty

## Scope

This module describes model-relative acts, state spaces, consequences, beliefs, risk, ambiguity, information and conditional preference representations. It extends the production-theory versioned import profile. The module does **not** assert that agents satisfy any particular decision axioms, that subjective beliefs are objective chances, or that mathematical coherence provides evidence of empirical truth.

## Conceptual distinctions

- **Risk** may involve a model with a specified probability distribution; **ambiguity** accommodates sets of priors or other uncertainty representations. This is a modelling distinction, not an exhaustive metaphysical taxonomy.
- A **subjective probability** represents a modelled agent's belief; an **objective-chance** claim requires separate justification.
- Expected utility is a **conditional representation**, not an axiom governing all agents. Independence, completeness and other conditions are explicitly registered per theorem formulation.
- Bayesian updating requires a specified conditioning event and positive-probability evidence in ordinary conditional-probability formulations; conditioning on null events needs additional machinery.
- Risk aversion is relative to a specified outcome/wealth utility representation and domain. Curvature and preference interpretations must not be conflated.
- Competing approaches, including non-expected utility, maxmin decision-making and non-probabilistic beliefs, can coexist in separate models.

## Conditional mathematical examples

For finite states and a stipulated probability distribution, an expected-utility representation may take the form

\[EU(a) = \sum_s p(s)u(c(a,s)).\]

For a finite ambiguity set \(P\), an illustrative maxmin representation is

\[V(a) = \min_{p\in P} \sum_s p(s)u(c(a,s)).\]

These expressions are **formalisms within selected models**. The ontology neither proves representation theorems nor infers behavioural truth from data.

## Competency questions

1. Which model and agent own a subjective belief representation?
2. Which probability measure is used by a given expected-utility representation, and to which state space does it belong?
3. Is an asserted objective-chance claim explicitly separate from the agent's subjective belief?
4. Does every registered premise have an adopted assessment within the model of an application marked assumptions-satisfied?
5. Are non-EU models expressible without declaring contradictory universal axioms?
6. Can an application with one rejected premise be marked assumptions-violated without forcing all other premises to be true or false?

## Epistemological safeguards

Following the methodological themes of Jennifer Nagel's *Knowledge* and Peter Godfrey-Smith's *Theory and Reality*, distinguish belief from knowledge, formal representation from scientific explanation, and source-attributed theory from corroborated fact. An `assumptions-satisfied` status concerns the **registered premises only**; it is not a formal proof, empirical endorsement or justified-true-belief certification. Model-relative alternative hypotheses, underdetermination and revision remain expressible.

## Limitations

The Alpha module is a vocabulary and validation layer: it does not compute actual optimal policies, estimate Bayesian posteriors, verify numerical probability axioms, or resolve foundational debates about epistemic justification. Later increments may add computational and source-provenance evidence under separate acceptance gates.
