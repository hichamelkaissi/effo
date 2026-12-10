# EFFO Financial Networks — Phase 2: canonical direction and settlement foundations

**Status:** additive, versioned canonical OWL 2 DL vocabulary with an independently importable consumer profile, opt-in SHACL competency tests and a locked 13-document local dependency closure. **Not a public release, a certification of reported debts, an observation of defaults, a verified equilibrium or a conclusion about economic truth.**

## 1. Why the domain is not an isolated graph model

Financial networks connect claims, payment obligations, instruments, scheduled cash flows, accounting records, strategic decisions, source attribution and possible credit/liquidity transmission. Those are different classes of object, even when they describe the same bank and transaction.

Phase 1 established interoperability with EFFO's accounting, game-theory and Epistemic Guardian domains by **reviewing** their shared synthetic examples. Phase 2 adds *canonical, reified information records* for the network layer. The new module imports only `core/financial-instruments`, itself built on existing rights, money, activity and foundational semantics; it **does not** import the historical specialist monolith or force consumers to load accounting, game theory or the Guardian. Optional cross-domain use builds on Phase 1, rather than making foundational network ontology depend on every discipline.

| Layer | Reused EFFO vocabulary | Newly defined record and boundary |
|---|---|---|
| Network membership | `EconomicAgent`, `ModelSpecification`, `SourceVersion` | `FinancialNetworkSnapshot`: a qualified selection of nodes and liability entries, not an exhaustive network |
| Bilateral contractual direction | `FinancialDebtObligation`, `DirectedClaim`, `ScheduledCashFlow` | `FinancialNetworkLiabilityEntry`: reports `L_ij` from debtor *i* to creditor *j*, but does not become a debt, a claim or a payment |
| Settlement time | `SourceVersion`, `PaymentActivity` | `FinancialNetworkSettlementWindow`: opening, early and final cut-offs, not inferred from a narrative |
| Settlement amounts | `PaymentActivity` kept distinct | `FinancialNetworkSettlementRecord`: source/model-qualified early paid, deferred, cumulative final principal paid and final principal unpaid |
| Exposure | `FinancialExposureRecord` | `FinancialNetworkExposureAssessment`: evaluates a reported/modelled position, never an actual realised loss |
| Stress propagation | `ModelSpecification` | `FinancialNetworkStressTransmissionHypothesis`: explicitly stores shock origin/recipient; its direction may be opposite the liability arrow |

This module adds **six classes, 24 object properties and 17 datatype properties**. Each new class is a subclass of `InformationContent`; there are no OWL equivalence, identity, property-chain or automatic classification axioms that convert a report into an event. Reusing terms does not mean that two objects are the same individual.

### No automatic reclassification of source claims

Some ordinary OWL property range axioms can accidentally manufacture a world-level classification: a property's range of `PaymentActivity` would classify *any* referenced URI as an actual payment under OWL semantics, even when it was merely mentioned in a report. Phase 2 therefore **avoids that inference** on `fnSettlementPayment`; it has broad `Entity` range, and SHACL separately demands an **explicitly typed and directionally attributable** `PaymentActivity` before a linked occurrence is accepted. Likewise, `fnEntryObligation`, `fnEntryClaim` and `fnEntryScheduledFlow` deliberately avoid ranges that would turn an unverified or model-assumed reference into a financial debt, legal claim or promised payment. Typed canonical counterparts and their relationships must instead be present in the reviewed data graph.

The model can still include explicitly typed contractual objects, as the Phase 1 synthetic fixture does. Those are *assumptions inside the named synthetic dataset*, not permission to project source claims into the world graph. In production, data provenance, graph separation and human review remain mandatory. OWL/SHACL alone cannot independently determine whether a contract really exists, whether a source is accurate or whether a right is enforceable.

## 2. Liability direction versus transmission direction

**Contractual convention:** `L_ij` denotes an amount attributed as owing by debtor `i` to creditor `j`. The `fnEntryDebtor`/`fnEntryCreditor` pair is validated against `obligor`, `rightHolder`, `claimCounterparty`, `correspondingObligation`, `cashFlowPayer` and `cashFlowPayee`. A reversed claim or scheduled flow fails structural validation.

**Stress transmission:** potential funding, collateral, credit, market-price or information stress can be modelled as travelling either direction. `fnStressFrom` and `fnStressTo` are *not equivalent* to the legal debtor and creditor predicates. E.g. a reported debt A→B can coexist with a model-local B→A funding-pressure hypothesis. A stress-hypothesis record is not a causal claim certified as true and is never made an actual loss event.

The current snapshot uses one declared reporting denomination, e.g. `GBP-millions`. A cross-currency snapshot must not be summed without FX conversion, date, valuation basis and provenance; Phase 2 simply **rejects mixed units in the same snapshot**. A later multi-currency extension should introduce explicit conversion and cross-border settlement semantics rather than assume fungibility.

## 3. Synthetic examples from supplied papers

The fixture **reuses and extends** `financial_network_cross_domain_phase1.ttl` without altering its bytes. The two-node/three-bank illustration is based on El Kaissi, *Strategic Repayment and Latent Fragility in Financial Networks* (2026), Section II.A, and its definition of the nominal matrix `L`, scheduled pro-rata payments and net settlement resources:

- A owes B **£80 million**; B owes C **£100 million**. B is a creditor in one relationship and a debtor in the other. This is a **synthetic network** with source-attributed contractual objects.
- With B's opening cash of £20 million, receiving £80 million makes £100 million mechanically feasible; receiving £60 million leaves £80 million mechanically feasible. **Feasible payment, chosen payment and an observed payment are not interchangeable.**
- The Phase 2 companion includes a separate **illustrative** B→C settlement record with £100 million due, £20 million early, £80 million deferred, £100 million ultimately paid and £0 million final principal unpaid. That particular partial profile is a deliberately constructed modelling check, **not a claim that the paper proves the profile is an equilibrium**.
- The supplied paper's four-bank example, retained in Phase 1, illustrates the broader distinction: £233 million of £255 million can be delayed at the early cut-off while all principal is ultimately settled, under the stated assumptions. Late payment is not automatically final default.

The supplied El Kaissi paper *Liquidity Commitments and Strategic Settlement in Financial Networks* (2026) supplies a distinct future competency involving *committed capacity* versus *facility usage* and equilibrium implementation. Phase 2 deliberately does **not** equate a £17 million commitment with a £17 million drawing; Phase 1 already tests this separation. These issues will become detailed settlement and liquidity ontologies in later phases.

Foundational background: Newman, *Networks: An Introduction* (2010), directed and weighted network representation; Hurd, *Contagion! Systemic Risk in Financial Networks* (2016), static cascades, liquidity cascades and fire sales; Gai, *Systemic Risk: The Dynamics of Modern Financial Systems* (2013), liquidity hoarding, dynamic credit relationships and feedback. They motivate different *model families* and should not be used as evidence that a particular reported bank exposure is factual.

## 4. Validation policy and acceptance

There are **six opt-in SHACL NodeShapes and sixteen SPARQL SELECT constraints**. They check:

1. Network members, internal entry references, denomination consistency and duplicate obligation/window records.
2. Debtor/creditor direction, matching claim/obligation, cash-flow payer/payee and non-negative, strictly positive nominal amounts.
3. Ordered opening, early and final settlement cut-offs.
4. Settlement-window identity and both principal arithmetic identities: `early_paid + deferred = due` and `final_paid + final_unpaid = due`, with final paid at least early paid and final unpaid at most previously deferred.
5. Exposure assessments and optional actual payment references do not become loss or payment events merely by virtue of a record link.
6. Explicit, distinct stress endpoints and no equivalence to realised losses or causal proof.

The synthetically sourced fixtures and 32 adversarial variants are subjected to local RDFLib SELECT tests and full pySHACL verification in CI. These results are **format, identity, attribution and arithmetic controls**; they do not verify contractual rights, clearing algorithms, systemic risk or source truth. No SHACL `sh:rule`, `CONSTRUCT` or global OWL `owl:sameAs` is added.

## 5. Protected import roots and historical evidence

Phase 2 adds an independently importable root `ontology/profiles/effo-financial-networks.ttl` that directly imports `ontology/domains/financial-networks/financial-network-foundations.ttl`, which directly imports only the existing core financial-instruments module. Its complete expected local closure contains **13 modules**: 6 core, 5 foundation/root, and the two new financial-network files. It contains **no accounting, game theory, macroeconomics, microeconomics or Epistemic Guardian imports**.

The historical specialised import-chain closure remains **55 modules** and the independent accounting closure remains **23**. With the two new network files, there are **58** OWL documents and **three** deliberate independent roots. The replacement closure test and Java validator preserve the exact historical `PASS:` labels and run OWL 2 DL and HermiT checks on all three roots. Historical source files, their release hashes and existing OWL test fixtures remain untouched.

The new `docs/validation/financial-networks-foundations-profile-lock.json` includes source hashes, the precise import graph and immutable Phase 1 dependencies. Changes require a newly versioned reviewed change; modifying old byte hashes or reducing tests does not count as a fix.

## 6. Next phases

Phase 3 should add **time-indexed settlement events, payment instructions, unsettled obligations, priority and netting sets**, preserving the distinction between accepted instructions, executed cash movements, deferral and legal discharge. Subsequent work can add clearing fixed points (mechanical Eisenberg–Noe and strategic repayment as different mechanisms), liquidity reserves, committed facilities, insolvency and recovery, fire sales, contagion and network reconstruction/graphons. Graphon or simulation outputs remain model-local and must not automatically become observed bank-to-bank liabilities.
