# EFFO Financial Networks — Phase 4: conditional mechanical clearing ontology

**Status:** Versioned alpha, model-scoped and opt-in; **not a public release, an empirical knowledge graph, an executed settlement or an equilibrium certification**.

**Baseline:** `hichamelkaissi/effo` commit `45a78e9329d0025841d9a78b3f1f1e2fdb500b7c`, after Phase 3B settlement-semantic integration (GitHub Actions run #150 passed all three jobs). Do not apply to a diverged ontology tree without checking the exact module versions and validation files.

## Purpose and ontology design

The ontology distinguishes (i) contractual liabilities and their direction, (ii) a **specified mathematical clearing theory**, (iii) its assumptions and external-asset inputs, (iv) a **proposed payment vector** and its numerical assessment, and (v) actual payment occurrences. A theorem from one model is not made a universal economic rule. Passing a structural SHACL or numerical test does **not** warrant the truth of input reports.

This phase adds a **new imported OWL 2 DL module**, `ontology/domains/financial-networks/financial-network-clearing.ttl`, with six classes:

| Class | Meaning |
|---|---|
| `FinancialNetworkENModel` | A model specification for classical Eisenberg–Noe (EN) proportional clearing on a declared snapshot/window. Subclass of existing `ModelSpecification`, with a scoped existential snapshot restriction. |
| `FinancialNetworkENAssumption` | Model-local assumptions, not institutionally established facts. |
| `FinancialNetworkENCandidate` | Hypothetical or model-computed vector; explicitly disjoint from `PaymentActivity`. |
| `FinancialNetworkENNodePayment` | Bank-local node values in the vector; explicitly disjoint from `PaymentActivity`. |
| `FinancialNetworkENRelativeWeight` | Relative liability weight with debtor/creditor direction. |
| `FinancialNetworkENComputationReview` | Explicit, sourced claim about checking a candidate; a review record is not OWL proof of convergence, uniqueness, discharge or performance. |

No OWL `sameAs`, `equivalentClass`, `equivalentProperty`, SWRL, property-chain or SHACL triple generation is added. Historical source bytes and the Phase 2/3 ontology versions remain untouched. New classes and predicates are intentionally scoped to the EN submodel, not the generic financial-network core.

## Mathematical commitments (conditional on the stated assumptions)

Let the nominal liability matrix satisfy `L_ij >= 0`, `L_ii=0`, with the direction **debtor i -> creditor j**. Define total outgoing obligations `pbar_i = sum_j L_ij`. For `pbar_i>0`, set `Pi_ij = L_ij/pbar_i`; the zero-obligation row is all zeros. In **classical EN**, external resources `e_i >= 0` and the simultaneous payment-clearing operator is

`Phi_i(p) = min(pbar_i, e_i + sum_j Pi_ji * p_j)`.

The clearing condition is `p = Phi(p)`, with `0 <= p_i <= pbar_i`. This assumes limited liability, proportional repayment to modelled creditors, fixed contractual obligations, non-negative outside assets and a common simultaneous clearing state. There is no discretionary precautionary cash retention, commitment contract, senior-priority waterfall, valuation feedback or late-interest assessment in this operator. Signed negative external resources, considered in the user's strategic-repayment paper for an **adapted EN-type benchmark**, require a **different** declared mechanism; we must not silently broaden classical EN.

### Exact source-derived synthetic competency

The two contractual entries from the earlier *Strategic Repayment and Latent Fragility in Financial Networks* example are preserved: A owes B GBP 80 million and B owes C GBP 100 million. Set outside assets to `(80,20,0)` for `(A,B,C)`. The unique clearing vector for this acyclic example is `(80,100,0)`; C is a pure creditor, with outgoing zero and incoming 100. If A's outside cash changes to 60 in a **separately interpreted hypothetical shock**, the mechanical vector becomes `(60,80,0)`. These examples are neither empirical bank exposures nor valid claims about actual payment execution. The Python checker recomputes incoming cash independently from the source-attributed bilateral entries and the vector, rather than accepting the asserted `incomingComputed` value.

### Multiple fixed points: do not infer uniqueness

An artificial closed two-bank cycle, with A owing B 50 and B owing A 50 and **zero outside cash**, has least EN payment vector `(0,0)` and greatest vector `(50,50)`; indeed every equal `(t,t)` for `0<=t<=50` is fixed. A numerical candidate is **not evidence of a unique equilibrium**. The `extremal_fixed_points()` comparator iterates from zero and from total obligations and records two **approximate** limits and the stated tolerance. Numerical coincidence at finite precision is not a mathematical uniqueness theorem. This is why the ontology does not define a class `VerifiedUniqueEquilibrium` and the SHACL review status is explicitly bounded to a named model and check.

The computer checker uses `Decimal` to avoid binary-floating point artefacts for the supplied synthetic examples. Relative weights are checked against `L_ij/pbar_i`, with a declared `1e-18` comparison bound when the quotient has a nonterminating decimal expansion. If an input is missing, cross-currency, negative (for classical EN) or improperly directed, the numerical checker fails closed. It **does not manufacture** graph assertions, bank exposures, settlement occurrences or truth claims.

## Opt-in SHACL and competency checks

`constraints/domains/financial-networks/financial-network-clearing.ttl` defines **six NodeShapes and twelve non-generative SPARQL SELECT controls**, plus datatype/class/cardinality/value-range checks. They require:

- A model's snapshot, settlement window, unit, source and all four explicit EN assumptions.
- Full node-vector coverage, including pure creditors, without extra members, duplicate bank rows, or broken candidate back-links.
- Non-negative classical EN outside cash; proposed payment not exceeding due amount or stated available resources; for `computed-model-only` status, equality with the declared local mechanical minimum.
- Relative-weight direction, linked contractual entry, non-negative fractions no greater than one.
- Model-local review methods, tolerances, provenance, and non-certifying statuses.
- No promotion of a candidate or a node-payment information record into a payment or loss occurrence.

**Important limitation:** SHACL cannot by itself certify that a reported liability matrix is correct, independently prove the aggregate incoming flow, or establish global fixed-point uniqueness. Therefore the focused tests exercise a separate exact-arithmetic checker and demonstrate detection of falsified incoming resources and outgoing totals. The checker is a test/reference mechanism, not a substitute for OWL semantics.

## Import architecture and historical governance

The module directly imports **only** `financial-network-topology`; this module itself imports `financial-network-foundations`, which imports existing financial instruments/core/foundations. No accounting, game theory, Guardian, macro or microeconomic specialist module is imported. Neither the foundation/legacy specialised chain nor the standalone accounting or original Financial Networks consumer is edited.

Expected inventory **after installing Phase 4**:

| Closure | Documents |
|---|---:|
| Historical specialised chain | 55 (unchanged) |
| Accounting-only consumer | 23 (unchanged) |
| Original Financial Networks consumer | 13 (unchanged) |
| Phase 3 topology/settlement module | 13 (unchanged) |
| Phase 4 EN clearing module | 14 (new; Phase 3 closure + 1) |
| Entire repository ontology files | 60 (formerly 59) |

There are still **four independent import heads**: the historical head, accounting consumer, original network consumer, and Phase 4 clearing module. The older Phase 3 module remains independently importable, but is no longer a head because Phase 4 imports it. The updated Java and Python inventory checks *preserve all previous closures and add checks* for Phase 4. OWL 2 DL profile, HermiT consistency and named-class satisfiability checks are required for the older roots and the new root.

## Validation and restrictions

Use `python -m pytest -q tests/test_domain_financial_network_clearing_phase4.py` with dependencies. It covers the positive synthetic fixture, property and SPARQL negative mutations, independently recomputed liabilities, EN fixed-point/operator checks, non-uniqueness and governance hashes. Real pySHACL is imported **without skip or mock** and is required on CI. In addition run the earlier Financial Networks tests, `python -m scripts.check_financial_network_foundations_profile`, full Maven/OWL-HermiT checks and the unmodified `foundation-validation.yml` workflow.

An alpha phase is accepted **only after** all three GitHub jobs — OWL, Python/SHACL and unified evidence — pass. A narrower local pass or a reported numeric candidate is insufficient for release certification. This phase deliberately does not prove uniqueness, automate intervention decisions, validate data from financial institutions, or represent contingent funding needs, strategic reserves and liquidity commitments; these belong in Phase 5–6 model-specific extensions.

## Academic orientation

- Eisenberg and Noe (2001), *Systemic Risk in Financial Systems*: the mechanical proportional fixed-point framework. This named result is cited conceptually; the original paper was not supplied as a separate uploaded reference.
- Hurd (2016), *Contagion! Systemic Risk in Financial Networks*: defaults and contagion context, without treating those effects as automatic consequences of this isolated operator.
- Gai (2013), *Systemic Risk: The Dynamics of Modern Financial Systems*: financial feedback mechanisms to be treated as separate conditional submodels.
- Newman (2010), *Networks: An Introduction*: directed weighted liability networks and different graph orientations.
- El Kaissi (2026), *Strategic Repayment and Latent Fragility in Financial Networks*, Section II.A: `L`, `pbar`, `Pi`, signed outside resources for the **adapted** mechanical benchmark, distinction between feasible and chosen early payment, and between deferral and terminal default. The present Phase 4 remains narrower: classical EN with nonnegative outside cash.

**Next:** Phase 5 should add strategic repayment and liquidity retention, with explicit game-theoretic assumptions and model-dependent solution concepts; it must not reclassify mechanical EN clearing as an observed or strategically chosen payment.
