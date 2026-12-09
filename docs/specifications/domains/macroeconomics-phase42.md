# Phase 4.2 — Macroeconomic models, conditional claims and epistemic safeguards

## Theoretical reference base

- David Romer, *Advanced Macroeconomics*, fifth edition (2019), chapters 5–7 and introduction: RBC models, price rigidity, canonical dynamic stochastic general equilibrium/New Keynesian models and their distinct assumptions.
- Jordi Galí, *Monetary Policy, Inflation, and the Business Cycle*, second edition (2015), chapters 2–5: classical monetary benchmark, three-equation New Keynesian model, nominal rigidity and policy responses. The reference household is a **model agent**.
- Wendy Carlin and David Soskice, *Macroeconomics: Institutions, Instability, and the Financial System* (2015), preface and financial-system sections: institutional and macro-financial settings and deviations from frictionless benchmarks.
- SNA 2025 and the ONS Blue Book 2026 (Phase 4.1): statistical definitions and accounting conventions, not proofs of behavioural macroeconomic theories.

These books are **sources of competing model specifications**, not universal axioms. Their publication or citation frequencies do not establish the truth of their substantive propositions.

## Competency questions

1. Which specific version of a model produces a given conditional prediction, and under which assumptions?
2. Is a household, firm or central bank an actual institutional unit or a model-specific representation?
3. Does a model have nominal rigidities, imperfect competition, an expectations assumption or a specified shock? Missing values do **not** mean false.
4. Is an equilibrium a **candidate**, an independently checked derivation or an empirically identified phenomenon?
5. Which empirical evidence contradicts a claim? Which competing claims or modelling assumptions change its interpretation?
6. Do several citations describe independent observations, or do they trace back to the same data/method/source?
7. Is a comparison with national accounts a documented bridge with declared valuation, time, calibration and definitional limitations?
8. Does an epistemic synthesis explicitly retain unanswered questions rather than replacing them with an unjustified yes/no verdict?

## Epistemic guardian principles

- **Proof vs evidence**: a theorem can follow logically from assumptions without those assumptions accurately representing actual economies; `MacroModelDerivationAssessment` is not `MacroEvidenceChallenge`.
- **Publication vs truth**: the source object records who said what and when; `MacroSourceAppraisal` evaluates method and relevance, with optional `EvidenceDependenceRecord` for shared data or citation chains. No citation-count property becomes a truth score.
- **Disagreement vs error**: RBC and New Keynesian models may make differing predictions under different premises. Their conditions and contexts must be compared before calling them contradictory.
- **Data diversity**: an evidence synthesis should consider provenance, sampling, measurement standards, uncertainty, common data lineage, methods, causal identification, and possible defeaters. Distinct datasets may still share dependence.
- **Truth-oriented, corrigible agent**: `MacroEpistemicDecision` links a particular claim to its evidence synthesis and context, and must record a qualified state and rationale. It does not itself discover facts, conduct statistical identification, call external tools, verify mathematical proofs or prove objective truth. Those tasks require additional agents, domain solvers, curated datasets and independent checks.
- **Do not suppress small or inconvenient sources**: independent counterevidence should be inspected on relevance, methods and integrity, not discounted merely because it is less famous. An unsupported outlier is not automatically true either.
- **No universal model**: macroeconomic family classes denote frameworks. A named model case, its premises and evidence assessment carry the meaning. Explicit cross-domain bridge objects relate theoretical variables to SNA/ONS aggregates; no equality is inferred automatically.

## Scope boundaries and tests

This phase builds the semantic contracts for source and evidence-aware reasoning. It has SHACL validation for mandatory provenance, models, valid statuses, model consistency of premises and agents, contextualised evidence, synthesis membership and national-account mappings. Inference, statistical source reliability estimation, numerical fitting, and actual theorem proving are not implemented. The synthetic fixture encodes hypothetical interpretations only; it is not empirical evidence of monetary non-neutrality or RBC efficiency.

The SHACL constraints require pySHACL for comprehensive SPARQL constraint execution. Local structural fallback tests are **not** full SHACL or OWL-2-DL assurance. Existing Phase 4.1 lock is byte-identical; this is an additive 32-module versioned profile.
