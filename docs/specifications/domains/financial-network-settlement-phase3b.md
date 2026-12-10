# EFFO Financial Networks - Phase 3B: settlement and priority semantics

**Status:** versioned alpha ontology increment, opt-in SHACL competency profile; NOT release-certified.

**Base:** GitHub `hichamelkaissi/effo` at `c50993bf1788fd2de42714d94d31c7c094d569bc` (Financial Networks Phase 3 CI repair). This package **must not** be applied to an earlier or divergent version without comparing file hashes.

## Scope and ontology commitments

This increment **extends the existing OWL ontology** `ontology/domains/financial-networks/financial-network-topology.ttl` from `0.1.0-alpha.1` to `0.1.0-alpha.2`. It adds no independent ontology import head, changes no imports, and leaves all foundational, core, accounting, Epistemic Guardian, Phase 1 and Phase 2 ontology files and locks unchanged. The historical specialised root (55 documents), accounting consumer (23), original financial-network consumer (13) and opt-in Phase 3 root (13) remain the four independent roots. The repository-wide OWL inventory remains at 59 documents.

The classes below are **ontological information-object types**, not assertions about real institutions:

| New class | Intended meaning and crucial distinction |
|---|---|
| `FinancialNetworkPaymentInstruction` | Source-qualified request to transfer funds; an instruction is not a payment occurrence. |
| `FinancialNetworkInstructionStatusRecord` | Time-indexed status claim (submitted, accepted, queued, rejected, cancelled or execution-reported). Acceptance and reported execution are not independently verified cash movements. |
| `FinancialNetworkSettlementEventRecord` | Modelled or reported assertion about a movement; deliberately **disjoint** with `PaymentActivity`. A separately attested payment may be referenced, not inferred. |
| `FinancialNetworkPriorityRule` | Source/model-qualified ordering convention and rank; not necessarily legal creditor seniority or executed queue order. |
| `FinancialNetworkNettingSet` | Described set, window and netting convention; membership does not establish enforceability, nor that a legal set-off occurred. |
| `FinancialNetworkLiquidityState` | Time-indexed and source-qualified cash position, which may be signed; not a statement of actually observed liquidity. |
| `FinancialNetworkDischargeAssessment` | An attributed or disputed claim concerning release of an obligation; not an executed discharge. |

OWL class subsumption, object/data-property domains and ranges and two explicit `owl:disjointWith PaymentActivity` axioms are the ontology-level commitments. They remain **OWL 2 DL**; no `owl:sameAs`, `owl:equivalentClass`, property chains or SWRL are used. In particular, `fnEventRecordPayment` has range `Entity` rather than `PaymentActivity` to avoid unintended type entailment. The corresponding opt-in SHACL constraint requires an explicit correctly directed `PaymentActivity` if such a reference is supplied.

## Competency questions

1. What did debtor *i* request creditor *j* to receive, when, under which contractual liability and window? This is an instruction description, not proof of remittance.
2. What status was attributed to the instruction at a time? `executed-reported` does not create a payment occurrence or discharge.
3. Can a reported part-payment be distinguished from an actual payment and from the final repayment obligation? Yes: `SettlementEventRecord`, optional separately attested `PaymentActivity`, and Phase 2 `SettlementRecord`/`FinancialDebtObligation` remain different.
4. Which payment-order convention and rank is asserted? A queue rank is not an OWL-implied statutory priority.
5. Which liabilities are assumed to participate in a netting set, and are their windows and units comparable? Set membership and same-unit consistency do not validate netting enforceability or net balances.
6. What liquidity is attributed to an institution at a stated instant? Cash may be signed; cash retained for an interim need is not thereby paid to counterparties.
7. Does a reported settlement suffice to assert legal discharge? No. The discharge is represented as a separate attributed assessment with no automatic inference.

## Mathematical conventions

For a liability record representing `L_ij`, the direction remains **debtor i -> creditor j**. The corresponding modelled incoming payment to j and outgoing payment by i are distinct from message status and execution. In particular, a submitted amount must be positive and no greater than the stated individual nominal liability *under the stated simplified single-obligation convention*. A source-reported payment fragment `q` linked to an instruction must satisfy `0 <= q <= amount(instruction)`, but the ontology does not compute total execution from a collection of reports. Independent payment evidence and ordering assumptions would be needed for that.

Time checking compares timestamp literals within explicitly stated windows. The instruction can be submitted **before** the window opens; it cannot be submitted after its final cut-off. A reported settlement timestamp must lie within the corresponding window and cannot precede the linked instruction's submission. Settlement and status records are not generated by the ontology.

Liquidity positions can be negative: a negative net unrestricted resource is not automatically a modelled arrear or default. The user's strategic-repayment framework explicitly allows signed outside resources and distinguishes mechanical feasibility, strategic withholding and terminal default. The fixture's hypothetical GBP amounts reuse the preceding synthetic A->B and B->C contractual links for consistency only; it is not an empirical validation.

## Validation architecture

The new constraint profile `constraints/domains/financial-networks/financial-network-settlement-phase3.ttl` is **selected explicitly**, and is not automatically imported into an OWL ontology. It adds **7 NodeShapes and 14 non-generative SHACL-SPARQL SELECT controls** plus typed property constraints. It checks directions, unit/currency, amount limits, window alignment, status sequencing, attested payment direction, priority rank, netting member compatibility, liquidity timing, and discharge assessment consistency. It does not prove authenticity, legal enforceability, bank creditworthiness, Nash equilibrium, systemic risk or payment-system correctness.

The synthetic fixture `tests/fixtures/financial-networks/financial_network_settlement_phase3.ttl` is **loaded on top of** the historical Phase 1 and Phase 2 competency fixtures. The new tests evaluate the actual SPARQL SELECT queries against the positive fixture, test 21 SPARQL mutations and 9 property-level mutations, and require genuine pySHACL to reject all 30 cases. No pySHACL skip or mock is allowed.

Run locally with dependencies installed:

```bash
python -m pytest -q tests/test_domain_financial_network_settlement_phase3.py
python -m pytest -q tests/test_domain_financial_network_foundations_phase2.py tests/test_domain_financial_network_topology_phase3.py
python -m scripts.check_financial_network_foundations_profile
```

Then run the unmodified full Foundation validation workflow on GitHub. Acceptance requires **OWL/HermiT, Python/SHACL and unified evidence all green**; focused tests and RDF parsing do not constitute formal release certification.

## Existing workstreams and references

- Newman, *Networks: An Introduction* (2010), supplies directed/weighted network concepts. This phase does not assert that a topology statistic proves systemic fragility.
- Hurd, *Contagion! Systemic Risk in Financial Networks* (2016), and Gai, *Systemic Risk* (2013), motivate distinct settlement, liquidity and contagion channels, but no default-cascade solver is introduced.
- El Kaissi, *Strategic Repayment and Latent Fragility in Financial Networks* (2026), Section II: `L_ij`, date-0 repayment, signed net resources, strategic retention, and distinction between delayed and defaulted principal.
- El Kaissi, *Liquidity Commitments and Strategic Settlement in Financial Networks* (2026), Section 2: commitment, early settlement, interim funding and final settlement stages, separating a capacity guarantee from its use.

## Deliberate exclusions; next phase

Not yet implemented: payment-system operational message standards, actual event verification, final netting algorithms, legal advice about priority/discharge, systemic shocks, clearing fixed points, or strategic best-response solvers. These belong to separate conditional theory and validation profiles, **not universal OWL axioms**.

Following full CI acceptance, Phase 4 should define explicit, model-scoped mechanical clearing specifications (Eisenberg-Noe and appropriate variants), including the difference between contractual liabilities, available resources, feasible payments, computed fixed points, and observed settlement.
