# Phase 3.2c — Consumer theory: model-relative mathematical specifications

**Status:** alpha, specification and bounded acceptance. **Baseline:** `effo-main (7)` (9 December 2026). This is an additive increment, not a rewrite of the Alpha 11 foundation or the 18-module integrated epistemology profile.

## Scope and competency questions

This increment adds the formal **descriptions** (not asserted economic laws) required to represent a conditional consumer-choice framework: utility maximisation, expenditure minimisation, uncompensated and compensated demand, indirect utility, minimum expenditure, local parameter restrictions and the Slutsky decomposition. Concrete mathematical results remain in propositions with explicit premises and source provenance.

| Requirement | Competency question and pass condition |
|---|---|
| MIC-3C-01 | Which model describes a consumer's utility-maximisation problem? `optimisationModel` matches the referenced `ConsumerChoiceProblem`. |
| MIC-3C-02 | Is Marshallian demand an observation? It remains a `DemandCorrespondenceDescription`, disjoint from observed choice records. |
| MIC-3C-03 | Can Hicksian demand be linked to a different model's optimisation problem? No, SHACL requires model identity and the specified choice problem. |
| MIC-3C-04 | Are indirect utility and expenditure functions derived from the respective optimisation descriptions? Explicit links and mathematical mapping identities are required. |
| MIC-3C-05 | Does the Slutsky formula impose differentiability on every consumer model? No; only a scoped proposition and formula notation are registered. |
| MIC-3C-06 | Can a conditional theorem application omit an explicitly registered premise and still be marked `assumptions-satisfied`? No, via SPARQL anti-join. |
| MIC-3C-07 | Can rejected and adopted assumptions in two different models coexist? Yes, their assessment scopes differ. |
| MIC-3C-08 | Can a single model's application be marked satisfied while an explicitly linked required premise is rejected or undecided? No. |
| MIC-3C-09 | Does a satisfied-premises record entail scientific knowledge, proof, truth or empirical corroboration? No. These require other reasoning and evidence procedures. |
| MIC-3C-10 | Does the new extension break the historical ontology closure? No: the consumer profile pins 19 modules and reproduces each of the 18 historical module entries **unchanged**. |
| MIC-3C-11 | Is a restricted positive-price Cobb–Douglas example computationally consistent with Slutsky decomposition? A small exact-rational test checks the four partial-derivative identities. |
| MIC-3C-12 | Is the analytical demand formula universally valid for consumers with incomplete, non-transitive, non-smooth or non-representable preferences? No. Those alternatives remain representable with different premise assessments. |

## Mathematical interpretations and their boundaries

For an *illustrative* consumption model with an explicitly specified consumption set \(X\), utility representation \(u:X\to\mathbb R\), feasible set \(B(p,m)\), prices \(p\) and resources \(m\), the **primal** problem may be written

\[
\operatorname{argmax}_{x\in B(p,m)}u(x).
\]

Only if model-specific existence and maximisation hypotheses are satisfied does this produce non-empty Marshallian demand. It is a *correspondence*, not necessarily a function. The indirect utility *value*, where defined, is \(v(p,m)=\sup_{x\in B(p,m)}u(x)\). In standard linear-budget examples, \(B(p,m)=\{x\in X:p\cdot x\le m\}\), but EFFO does not impose this on all models.

The **compensated** problem may be written \(\operatorname{argmin}_{x\in X,\;u(x)\ge \bar u}\;p\cdot x\). Its optimal-selection correspondence is Hicksian demand and its conditional value function is \(e(p,\bar u)=\inf\{p\cdot x:x\in X,\;u(x)\ge\bar u\}\). If the target is unattainable, the functional value need not be finite and an optimum need not exist.

A **Slutsky decomposition** can be registered as a conditional proposition when the relevant compensated and uncompensated demand responses and matching welfare target are well-defined and sufficiently differentiable:

\[
\frac{\partial x_i(p,m)}{\partial p_j}
=\left.\frac{\partial h_i(p,u)}{\partial p_j}\right|_{u=v(p,m)}
-x_j(p,m)\frac{\partial x_i(p,m)}{\partial m}.
\]

This is **not** a universal schema axiom. The values and existence of derivatives, uniqueness of selections when required, utility representation, feasibility and regularity must be assessed against an individual economic model. The formula is stored as `MathematicalNotation` for attribution and retrieval; EFFO's existing bounded mathematical expression vocabulary does not yet provide a complete differentiation operator or verified theorem implementation. The `ConsumerTheoryRule` records a *registered finite list* of required premises. Other assumptions may still be discovered, and all premises marked adopted do not constitute proof.

Potential extensions such as Roy's identity, Shephard's lemma, integrability and the negative semidefiniteness of the Slutsky substitution matrix **require their own specific hypotheses and evidence**, and are not asserted as unconditional laws in this increment.

## Exact numerical check (illustrative, not empirical)

For \(u(x_1,x_2)=\sqrt{x_1x_2}\), \(p_1=2\), \(p_2=8\) and \(m=80\), the model's interior optimum is \(x=(20,5)\); \(u=10\) and \(e(p,u)=80\). Both compensated quantities equal their Marshallian counterparts at \(u=v(p,m)\). The four entries of the price-derivative matrix obey the Slutsky equation using *exact fractions*. This test verifies one construction under a specified price/income/utility family, not the general theorem, other preference structures or empirical behaviour.

## Epistemological and ontological safeguards

- `ConsumerTheoryRule` records its source, required propositions and conditional conclusion. It does not identify a proposition as a truth merely by being registered.
- `ConsumerRuleApplication` references exactly one model and epistemic evaluation context and explicitly assessed premises.
- `assumptions-satisfied`, `assumptions-violated` and `unresolved` are **data-integrity/applicability classifications only**. None means theorem proved, knowledge established, or real-world validity confirmed.
- A `rejected` or `undecided` premise does not make the ontology logically inconsistent; it limits **that application**.
- OWL classes and SHACL constraints have different functions. SHACL validates supplied data under a bounded closed-world profile; it does not prove a mathematical proposition under open-world OWL semantics.
- Conflicting reports, historical changes to models and defeaters remain assessable in EFFO's epistemic evaluation framework.

## Sources and attribution

References are used for subject-matter verification and to identify appropriate conditional economic claims. No source text or illustrations are redistributed.

1. Mas-Colell, Whinston and Green (1995), *Microeconomic Theory*: preference and choice, consumer demand, duality and welfare. Supplied DJVU; details requiring exact page confirmation should be checked directly before citation in a publication.
2. Jehle and Reny (2011), *Advanced Microeconomic Theory*, 3rd ed., Chapter 1 §§1.1–1.5; Chapter 2 §§2.1–2.3; Mathematical Appendix A2.
3. Varian (1992), *Microeconomic Analysis*, 3rd ed., Chapters 7–9 (utility, choice, demand), Chapter 6 (duality) and Chapter 27 (optimisation).
4. Godfrey-Smith (2021), *Theory and Reality*, 2nd ed., and Nagel (2014), *Knowledge: A Very Short Introduction*, motivate explicit separation between theoretical applicability, evidence and knowledge; they do not certify these constraints.

## Files and validation

- OWL: `ontology/domains/microeconomics/microeconomics-consumer.ttl`.
- SHACL: `constraints/domains/microeconomics/microeconomics-consumer.ttl` (including SPARQL conditions).
- Registry: `registry/domains/microeconomics/microeconomics-consumer.json`.
- Positive and adversarial fixtures: `tests/fixtures/domains/microeconomics_consumer_positive.ttl` and `tests/test_domain_microeconomics_consumer.py`.
- Byte-pinned 19-module closure: `docs/validation/consumer-theory-profile-lock.json` and `scripts/check_consumer_theory_profile.py`.

Run from repository root:

```bash
python scripts/check_consumer_theory_profile.py
python -m pytest -q tests/test_domain_microeconomics_consumer.py
python scripts/run_strict_validation.py
```

**Validation note:** The last command requires the exact pinned dependencies in `requirements-dev.txt`, including `pyshacl==0.30.1`, and full GitHub Actions validation. A local RDFLib fallback is intentionally more limited and must not be reported as pySHACL or OWL reasoner certification. The historical `docs/validation/integrated-epistemic-profile-lock.json`, the foundational OWL modules and the root README are intentionally unchanged.
