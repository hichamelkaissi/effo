# EFFO Phase 3.5 — General Equilibrium (alpha)

General equilibrium is represented as a family of **model-relative specifications and conditional claims**, not an assertion that any actual economy reaches competitive equilibrium. This module extends the Phase 3.4 uncertainty profile with 18 OWL classes, price/allocation structures,  and explicit conditional rules.

## Scope and competency questions

- Identify which commodity space, participants and initial endowments define an exchange economy.
- Link a competitive-equilibrium *candidate* to its economy, price system and proposed allocation.
- Record market-clearing, budget feasibility and individual optimality as separately evaluated propositions; a candidate alone does **not** establish their satisfaction.
- Identify an equilibrium-existence claim and the actual premises registered for a particular existence theorem. Continuity, convexity, local non-satiation and related assumptions must be scoped to the theorem used, not asserted universally.
- Represent a potential First Welfare Theorem application and its relevant hypotheses (competitive equilibrium, locally non-satiated preferences, appropriate markets, absence of relevant distortions), independently from an empirical or ethical endorsement.
- Represent a potential Second Welfare Theorem application only where the relevant convexity, local non-satiation, transfer and institutional conditions are explicitly specified; no claim of universal implementability.
- Support non-convex, incomplete-market, asymmetric-information and out-of-equilibrium models without forcing a positive verdict.

## Interpretation boundaries

1. **Price-taking, completeness, convexity and existence are not axioms of all economies.** The typed structures represent claims made *within* chosen mathematical models.
2. **A candidate is not a verified equilibrium.** `EquilibriumConditionAssessment` is separate from `WalrasianEquilibriumCandidate`. No SHACL rule infers mathematical existence or Pareto efficiency merely because a candidate has been described.
3. **Pareto efficiency is not social desirability.** `ParetoEfficiencyAssessment` and `WelfareCriterionSpecification` expose the normative choices in welfare judgements.
4. **Premise adoption does not prove the result.** The status `assumptions-satisfied` means each *registered* premise has an adopted, model-matching assessment. Correctness/completeness of the theorem formalisation, deductive proof, and real-world fit require separate evaluation.
5. **Empirical claims and epistemic status remain separate.** The extension imports the earlier epistemology architecture for explicit context, assumptions, sources and claim assessment; synthetic fixtures are not observational evidence.

## Non-exhaustive mathematical exemplars

Under *appropriately specified finite-dimensional models*, candidate market clearing can be written as \(\sum_i x_i - \sum_i \omega_i - \sum_j y_j = 0\), but alternative technologies, disposal assumptions and asset/contingent commodities alter the meaning of the condition. Walras's law is conditional on the relevant budget accounting and behaviour. Existence results based on fixed-point theorems require theorem-specific hypotheses; they cannot be represented as universal properties of the economy class.

The First and Second Welfare Theorems are distinct conditional propositions. Their premises, direction of implication and economic/normative interpretations must be preserved when creating individual `GeneralEquilibriumRule` records.

## Sources and limits

The initial conceptual coverage follows the standard exchange, production, existence and welfare distinction in Mas-Colell, Whinston and Green, *Microeconomic Theory*; Jehle and Reny, *Advanced Microeconomic Theory*; and Varian, *Microeconomic Analysis*. This phase does **not** claim page-accurate extraction from those editions, nor does it machine-verify their proofs. Following Jennifer Nagel's *Knowledge* and Peter Godfrey-Smith's *Theory and Reality*, theory representation, evidential warrant and knowledge claims remain explicitly different.

The 22-module profile lock checks local import closure and byte identity. SHACL checks instance integrity, registered-premise completeness, matched models and epistemic contexts; it is not an OWL reasoner, formal proof assistant or empirical test.
