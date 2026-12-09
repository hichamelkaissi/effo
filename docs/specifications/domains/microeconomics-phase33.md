# EFFO Phase 3.3 — Production Theory (alpha)

## Scope and integration

This versioned module introduces model-indexed production sets, technologies, production functions, firm cost and profit optimisation, conditional input demand, supply correspondences, cost and profit value functions, returns to scale and a conditional production-duality description. It **imports the 19-module consumer profile** and thereby inherits the epistemic evaluation extension; it leaves all earlier modules, identifiers and historical byte pins untouched.

An `optimisation` description does not assert that a firm actually optimises. The role of an ontology model is to represent theoretical and empirical claims *as claims*, including conflicting ones, rather than equate descriptive adequacy with mathematical consistency. Production sets need not be convex, closed, free-disposal or even have a well-defined finite optimum. Production functions need not represent every general production relation. Market power, behavioural objectives, adjustment costs, time and uncertainty can require different problems and additional assumptions.

## Conditional mathematical interpretations

Under a **specified** model with feasible net-output set `Y`, price vector `p` and an objective to maximise profit, an illustrative profit-value expression is `π(p) = sup_{y∈Y} p·y`. A supremum need not be finite or achieved. A supply *correspondence* can be empty, multivalued or otherwise only partly defined.

For input-price vector `w`, output target `q` and a technology-specific feasible-input set `V(q)`, an illustrative cost-value expression is `c(w,q)=inf_{z∈V(q)}w·z`. When a minimiser exists, the conditional factor-demand correspondence lists its optimal input vectors. Neither minimum existence nor uniqueness is universal.

Under suitable regularity and an explicitly defined local optimum, **Shephard's lemma** can be registered as a conditional claim `∂c(w,q)/∂wᵢ=hᵢ(w,q)`. Under other regularity assumptions, **Hotelling's lemma** can be registered as a separate rule `∂π(p)/∂pᵢ=yᵢ(p)`; it is **not** asserted universally in this module. Envelope relations and duality require carefully scoped constraints on representation, valuation, differentiability, convexity and/or attainment, depending on the formulation. For non-differentiable technologies one may need set-valued or subgradient formulations. A registered rule is not itself a mathematical proof.

### Worked synthetic example

Take the illustrative technology `q = sqrt(z₁z₂)` for non-negative inputs. Given output target 12 and factor prices `(4,9)`, the conditional optimum is `(z₁,z₂)=(18,8)` and cost is 144. The cost value is `c(w,q)=2q sqrt(w₁w₂)` for strictly positive factor prices and the stated local technology assumptions. At these values, the two partial derivatives of cost with respect to prices equal 18 and 8, respectively. The test uses exact rational arithmetic for these point identities, **not** a general numerical theorem prover.

A second synthetic model explicitly rejects differentiability; its status is `assumptions-violated`, not `theorem false`. It is not an empirical counterexample. A third case demonstrates an unresolved assessment. These epistemic distinctions are essential: a mathematical consequence in a model, truth in the actual world, and justified knowledge are separate.

## Competency questions

| ID | Question / integrity requirement |
|---|---|
| PRO-01 | Which specific model defines this production technology and its production set? |
| PRO-02 | Can a non-convex or non-differentiable technology be represented without inconsistency? Yes, no global regularities imposed. |
| PRO-03 | Does a reported cost/profit optimum exist automatically? No; a description and the relevant premise assessments must be provided. |
| PRO-04 | Are cost and profit value functions explicitly linked to an optimiser and a model? Yes. |
| PRO-05 | Can conditional input demand be confused with observed input transactions? No; it is a theoretical description. |
| PRO-06 | Does a registered Shephard-type identity imply empirical truth or mathematical proof? No. |
| PRO-07 | Can an `assumptions-satisfied` record omit any registered premise? No, via SPARQL anti-join. |
| PRO-08 | Can one assessed premise be rejected in one model and adopted in another? Yes, without logical inconsistency. |
| PRO-09 | Must assessed premises and epistemic context match the application model? Yes, via SHACL. |
| PRO-10 | Are the original 19 consumer-profile module hashes unchanged? Yes; the new closure adds exactly one module. |

## Epistemological discipline

Inspired by the methodological themes of Jennifer Nagel's *Knowledge* and Peter Godfrey-Smith's *Theory and Reality*, this module distinguishes the **formal content of a model**, **conditional applicability**, **evidential support**, **justification**, and **empirical correspondence**. Neither book is being treated as a source of production-function theorems, and neither endorses the particular SHACL design. The ontology's `assumptions-satisfied` status is an explicitly bounded data-validity outcome, not a proof that a theorem's complete mathematical hypotheses were identified or satisfied in the world. Failing an applicability check may reflect a scope mismatch or a missing premise, not the falsity of the theorem.

## Sources for further subject-matter review

The standard topics and mathematical interpretations follow conventional graduate microeconomics; verify exact assumptions and references from the primary books before academic publication:

- Mas-Colell, Whinston and Green, *Microeconomic Theory* (1995), production and profit maximisation.
- Jehle and Reny, *Advanced Microeconomic Theory*, 3rd edition, production, cost and profit theory.
- Varian, *Microeconomic Analysis*, 3rd edition, production and duality.
- Nagel, *Knowledge: A Very Short Introduction*; Godfrey-Smith, *Theory and Reality*, for philosophical context, not production-theory proofs.

## Validation boundary

OWL stores conceptual distinctions and imports; SHACL/SPARQL checks a bounded data-entry profile; RDF fixtures test positive and adversarial records; the version-lock checker verifies 20 modules. None replaces an OWL DL reasoner, a mathematical prover, empirical identification or cross-model scientific judgement.
