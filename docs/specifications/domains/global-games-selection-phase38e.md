# Phase 3.8e — Global games and equilibrium selection

This module represents **model-indexed hypotheses and assessments** about global games. It does not establish unconditional equilibrium uniqueness, infer beliefs held by real agents, or calculate Bayesian posteriors.

## Distinctions and competency questions

1. Can the same underlying complete-information game have multiple equilibria while a specified incomplete-information perturbation has a unique equilibrium? Both claims must be scoped to their respective models and assumptions.
2. Is the private signal linked to a particular **model participant**, fundamental and noise process? Is the noise distribution's independence, correlation, scale and support explicitly specified rather than presumed?
3. Are strategic complementarities, state monotonicity, limit dominance, continuity and any prior/noise restrictions recorded as distinct premises, as required by the *particular* source result?
4. Is a threshold strategy merely a proposal, a model-checked best response, or a fully established equilibrium? Threshold cutoffs, ties and the information space must be specified.
5. Is a claim of **equilibrium uniqueness** distinct from a claim of **robust selection** across perturbations, priors, or information structures?
6. Are private and public signals distinguished from their interpretation by participants? A public announcement's existence does not itself establish common knowledge.
7. Are higher-order beliefs, Laplacian heuristics and actual participants' knowledge treated as different epistemic objects?

## Theoretical grounding

Stephen Morris and Hyun Song Shin, *Global Games: Theory and Applications* (2003/2006), sections 1–4, is the principal source. The symmetric binary-action benchmark in section 2.2 registers action monotonicity, state monotonicity, strict Laplacian state monotonicity, limit dominance and continuity **within its own hypotheses**. Alternative priors, common values, public signals and more general games require their own source-specific assumptions. This module does **not** assert that A1–A5 suffice in every global game, nor that all vanishing-noise limits are unique or robust.

Martin J. Osborne and Ariel Rubinstein, *A Course in Game Theory* (1994), supplies the distinction between strategic models, solution concepts and epistemic interpretations. Roger B. Myerson, *Game Theory: Analysis of Conflict* (1991), informs the separation of Bayesian beliefs and equilibrium status. EFFO's permanent epistemology follows the methodological caution of Jennifer Nagel (*Knowledge*) and Peter Godfrey-Smith (*Theory and Reality*): a proposition about agents within a formal model is not evidence that actual economic agents believe, know or act as described.

The user's financial-network strategic repayment model is a potential **separate** instance involving endogenous strategic complementarities and equilibrium multiplicity; a Morris–Shin perturbation should not be presumed equivalent to that game without an explicit reformulation and proof.

## Validation scope

OWL expresses the vocabulary and import dependencies; SHACL validates structural completeness, model and participant alignment, permissible status values, and the exact link between a checked selection conclusion, its own conditional application, and that application's registered premises and assumption assessments. Status `assumptions-satisfied` means **all registered premises were marked adopted**, not that an algorithm proved a uniqueness theorem. `checked-in-model` is a claim of checking, not a computer-verified equilibrium certificate. No measure-theoretic, fixed-point, global-game uniqueness or robustness proof is performed by this alpha module.
