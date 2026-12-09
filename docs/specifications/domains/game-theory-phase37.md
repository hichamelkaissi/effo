# Phase 3.7 — Game Theory and Strategic Interaction

EFFO represents game-theoretic **models**, **players**, **belief attributions**, **solution concepts**, **equilibrium candidates**, and **conditional claims** without identifying their formal existence with real-world behaviour. The domain is located in `ontology/domains/game-theory/` and extends the previous welfare/social-choice profile without modifying earlier pinned modules.

## Scope

- Strategic, extensive, Bayesian, repeated, coalitional and global games; generalised Nash games with strategy-dependent feasible sets.
- Pure/mixed/behavioural/conditional strategies, strategy profiles, feasible correspondences, best responses and deviations.
- Belief hierarchies, signals, types, information partitions and common knowledge **as distinct modelling conditions**.
- Conditional formal results and rule applications, with explicit premises and model-specific dispositions.
- Financial settlement applications, including cash-feasible repayment, strategic retention, coordination failures and comparison with mechanical clearing.

Classes identify game **forms** without assuming one is a subclass of another; a model may have multiple applicable forms, and a specialisation does not presuppose a universal payoff property. In particular, the existence, uniqueness, stability or implementation of Nash, subgame-perfect, sequential, correlated or global-game outcomes cannot be inferred from the registration of an equilibrium candidate.

## Epistemic and agent boundaries

`GameParticipantAttribution` must use precisely one of `gtActualAgent` (`EconomicAgent`) or `gtModelAgent` (`ModelAgentRepresentation`). Model agents must have a `representedInSpecification` link to their attributed model. `GameBeliefAttribution` represents what a model assigns to a participant; it is not a finding that a real person held the belief, and neither common knowledge nor truthful beliefs follow from a signal definition.

Conditional results register every premise, conclusion and source. `assumptions-satisfied` requires an adopted assessment of every premise. `assumptions-violated` requires an explicitly rejected premise. `unresolved` indicates incomplete or non-adopted assumptions without rejection. These do **not** certify formal proof or empirical support. `verified-in-model` additionally requires recorded best-response assessments but must also be supported by a domain-appropriate completeness and mathematical verification procedure outside SHACL; the ontology alone cannot establish that all deviations were checked.

## Literature-informed design

- **Martin J. Osborne and Ariel Rubinstein**, *A Course in Game Theory* (1994): strategic and extensive games, Nash and mixed equilibria, knowledge/common knowledge, sequential equilibrium, repeated games and coalitional solutions. Chapter 1 also distinguishes abstract models and observed interaction, including steady-state versus deductive interpretations.
- **Stephen Morris and Hyun Song Shin**, *Global Games: Theory and Applications*: higher-order beliefs, private signals, strategic complementarities and equilibrium-selection questions. Global-game uniqueness requires its own information and monotonicity assumptions and is **not** presumed for every incomplete-information game.
- **Hicham El Kaissi**, *Strategic Repayment and Latent Fragility in Financial Networks: Why Banks Delay Payments They Can Make* (November 2026 working paper): motivates a generalised Nash settlement game with other-player-dependent repayment feasibility, a mechanical benchmark, reserve incentives, financial-network feedback and possibly multiple equilibria. Its functional form, equilibrium characterisation and empirical status are specific to the paper's assumptions. Synthetic fixtures are not replications of its calibrations or demonstrations of its propositions.

The epistemic architecture additionally draws on **Jennifer Nagel**, *Knowledge*, and **Peter Godfrey-Smith**, *Theory and Reality* to distinguish theoretical entailment, knowledge attribution, evidence and scientific adequacy.

## Competency questions

1. Which actual institution or model representation is a participant in a specified strategic interaction?
2. Which game form, strategy profile, feasible sets and solution concept define an equilibrium candidate?
3. Which information assumptions, signals and higher-order beliefs enter the selected solution criterion?
4. Has every stated premise of a conditional game-theoretic claim been assessed in the same model?
5. Is a financial repayment outcome a candidate, verified formal equilibrium, or empirically supported observation?
6. How does a strategic liquidity-withholding outcome differ from mechanical feasible repayment?

## Validation boundaries

The 24-module profile verifier checks OWL imports, version identifiers, bytes and term registration. SHACL validates required links, agent types, model coherence and premise assessments. Neither check proves a Nash fixed point, Bayes consistency, completeness of incentive constraints, uniqueness of equilibrium or real-world applicability.
