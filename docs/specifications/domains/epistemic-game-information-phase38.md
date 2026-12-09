# Phase 3.8a–b — Epistemic Game Theory and Information Structures

**Status:** versioned alpha ontology extensions. **Scope:** epistemic game models, information structures and conditional information-theoretic claims. **Not:** a theorem prover, empirical observation system, or a claim that economic agents are perfectly rational or knowledgeable.

## Epistemic interpretation

The game-theoretic epistemic model is separate from the scientific assessment of whether that model is adequate. A theoretical participant's stated belief does **not** establish that an actual participant holds that belief, that its content is true, or that it is justified. The distinction between `EconomicAgent` and `ModelAgentRepresentation` is mediated through the pre-existing `GameParticipantAttribution` class. Nothing in these modules mints an undefined generic `Agent` class.

The Phase 3.8a ontology distinguishes individual knowledge claims, attributed beliefs, nested attitudes, one-level everyone-knows attributions, common-knowledge hypotheses, common-belief hypotheses and common-prior assumptions. These are **different classes** and no entailment from one-level knowledge to common knowledge is asserted. An explicit `EpistemicVerificationAssessment` can record model-level verification status, which is separate from scientific or empirical justification. Properties of accessibility relations (such as reflexivity, transitivity, or seriality) are assumptions about a particular epistemic semantics, not global axioms.

A finite representation of a higher-order belief records a positive integer nesting depth; it does not purport to represent all orders of knowledge or belief by itself. Common knowledge and common belief may require an infinite hierarchy or fixed-point interpretation, whose semantics must be established separately. A common prior is a hypothesis, not a theorem implied by agreement on an equilibrium concept.

## Information, probability and updating

Phase 3.8b models partitions, cells, private and public signals, conditional signal laws, individual observations, subjective posteriors, proposed updates, and disclosure policies. A public signal does not automatically imply common knowledge: publicity, common knowledge of the disclosure mechanism, and common interpretation are separate assumptions. An explicitly model-scoped `GameBayesianUpdate` links a prior belief attribution, the observed signal, the posterior claim and a conditional mathematical rule. This **does not execute Bayes' rule** or check numerical probability measures; those capabilities require later numerical and semantic validators. The existence of a prior and a posterior does not prove that an update was correctly computed.

## Conditional results and admissible evidence

Rules identify all premises, a conclusion and versioned source provenance. Applications record the model, epistemic evaluation context, and each registered assumption's assessment. SHACL checks prevent a claim of `assumptions-satisfied` if a registered premise lacks an adopted model-specific assessment; `assumptions-violated` requires a rejected registered premise. These statuses concern **applicability**, not proof of a mathematical implication or empirical confirmation.

The shapes reject cross-model references for the major attribution and observation relationships. They validate *graph structure and selected semantic commitments*, not the complete set-theoretic semantics of possible-world models, conditional probability calculations, or higher-order belief fixed points. Open-world OWL reasoning does not itself establish SHACL-style closed-world completeness.

## Competency questions

1. Which participant, in which model, is attributed a particular belief or knowledge statement?
2. Is a second-order belief explicitly represented rather than inferred from first-order beliefs?
3. Is an everyone-knows attribution distinct from a common-knowledge hypothesis?
4. Which model and attributed participants are included in a common-prior hypothesis?
5. Which information partition or signal law applies to a particular participant and model?
6. What observation, prior, posterior and conditional rule define a proposed update?
7. Is a signal private to a participant or specified as public to an explicit audience?
8. Which premises of an epistemic or information-theoretic claim are adopted, rejected or unresolved?
9. Can a claim be classified as applicable without mistaking that classification for proof or empirical evidence?

## Theoretical sources and interpretation

- Martin J. Osborne and Ariel Rubinstein (1994), *A Course in Game Theory*, especially Chapters 2–5 (strategic games, Bayesian games, rationalisability, knowledge and common knowledge), and Chapters 11–12 (imperfect information and sequential equilibrium). The book distinguishes game descriptions from solution concepts and discusses deductive versus steady-state interpretations.
- Stephen Morris and Hyun Song Shin (2003/2006 chapter edition), *Global Games: Theory and Applications*, especially the introduction, higher-order beliefs, noisy private signals and model-dependent equilibrium selection. In particular, claims of uniqueness depend on payoff and information assumptions.
- Jennifer Nagel, *Knowledge: A Very Short Introduction*: motivates keeping belief, truth and epistemic justification conceptually distinct; it is not a substitute for the formal semantics of a game-theoretic knowledge operator.
- Peter Godfrey-Smith, *Theory and Reality*: motivates distinguishing formal models and theoretical consequences from empirical adequacy and scientific support; it does not imply any one economic model is universally applicable.
- Hicham El Kaissi (2026), *Strategic Repayment and Latent Fragility in Financial Networks*: a possible specialised application involving generalised Nash games and coordination failures. The financial model's informational assumptions are model-specific and are **not** added as universal axioms.

**Versioned import chain:** 3.8a imports the Phase 3.7 game-theory ontology; 3.8b imports 3.8a. The historical 24-module profile is byte-identical, while the new profiles verify 25 and 26 modules respectively. No new mandatory foundational imports are introduced.
