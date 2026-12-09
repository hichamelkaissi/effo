# Phase 3.8d — Equilibrium refinements

This module records model-relative **assessments**, not certified equilibrium proofs or claims about observed behaviour. Its conditional-theory vocabulary distinguishes the content of mathematical propositions, their premises, a source, and a model-specific epistemic evaluation.

## Theoretical distinctions

- **Nash equilibrium:** no profitable unilateral deviation at the strategy profile, under the specified game. A proposed profile is not itself a proof.
- **Subgame-perfect equilibrium:** Nash equilibrium in each proper subgame, under its particular definition; this differs from local sequential rationality at information sets that do not start subgames.
- **Perfect Bayesian equilibrium:** sequential rationality and belief restrictions *under a specified version of PBE*. The term does not have a single universally agreed off-path consistency criterion.
- **Sequential equilibrium:** an assessment of strategies and beliefs that satisfies sequential rationality at information sets and consistency as the limit of beliefs induced by completely mixed behavioural strategies (for the relevant finite extensive-game setting). Merely declaring off-path beliefs is insufficient.
- **Trembling-hand perfection and proper equilibrium:** stronger, specifically defined perturbation-based restrictions; neither may be inferred simply from the existence of a Nash candidate.

The ontology deliberately separates reachability of an information set from its rationality condition; a zero-probability information set cannot be omitted from the sequential-equilibrium assessment. SHACL checks identification, data typing, source links, and cross-model/cross-candidate alignment; it **does not perform probability convergence, quantify over all deviations, or derive equilibrium mathematically**. Status `checked-in-model` records a check *claim*, not independently verifies a proof.

## References and source interpretation

- Roger B. Myerson, *Game Theory: Analysis of Conflict* (1991), Chapters 4–5, especially the treatment of sequential rationality and consistent beliefs.
- Martin J. Osborne and Ariel Rubinstein, *A Course in Game Theory* (1994), Chapters 6, 11 and 12 for extensive-form games, information and sequential equilibrium.
- Patrick Bolton and Mathias Dewatripont, *Contract Theory* (2005), Chapter 3 for signalling and refinements. Contractual enforceability, type attribution and incentive compatibility remain model-specific assumptions, not universals.
- Jennifer Nagel, *Knowledge*; Peter Godfrey-Smith, *Theory and Reality*: model-imputed beliefs, mathematical truth, knowledge, justification and evidence about the world are distinct.

## Competency questions

1. Does a sequential-equilibrium candidate have rationality assessments at on-path *and* off-path information sets?
2. Are its consistency checks grounded in an explicitly specified criterion and a candidate in the same model?
3. Are beliefs assigned to model participants rather than silently asserted as beliefs of actual economic agents?
4. Is a PBE classification linked to a particular definition instead of implying unique off-path criteria?
5. Have all assumptions of a conditional refinement result been individually assessed in the same model and epistemic context?

This alpha adds vocabulary, structural verification, and adversarial fixtures. It does not promise automated theorem proving or empirical validation.
