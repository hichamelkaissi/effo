# EFFO Financial Networks — Phase 5: Strategic Repayment, Reserve Choice and Latent Fragility

**Status:** alpha.2 independent strategic theory ontology; conditional theory only. **Not a knowledge graph of banks, payment execution record, empirically calibrated equilibrium, or release certification.**

**Required baseline:** the successful Phase 5 CI repair commit `773ef4a9325331d08d472c32807ab15864ba05a4` (run #154). The current refactor updates only the strategic theory module to alpha.2; its alpha.1 source is archived intact. Historical OWL modules and the earlier Phase 2–4 ontology versions remain unchanged.

## 1. Ontology boundary

The alpha.2 module `ontology/domains/financial-networks/financial-network-strategic-repayment.ttl` imports exactly the common `financial-network-topology` ontology; **it does not import mechanical Eisenberg–Noe clearing**. The earlier alpha.1 version has been archived byte-for-byte in the versioned source archive. It adds seven OWL 2 DL classes:

| Class | Formal role |
|---|---|
| `FinancialNetworkStrategicRepaymentModel` | Conditional generalised Nash game with reserves and early-payment choices; a `ModelSpecification` |
| `FinancialNetworkStrategicAssumption` | Identified, source-qualified modelling assumptions |
| `FinancialNetworkStrategicBankParameters` | One active debtor's model inputs and derived reserve parameters |
| `FinancialNetworkStrategicCandidate` | A proposed vector of early repayment fractions, **not** an EN clearing vector or observed settlement |
| `FinancialNetworkStrategicNodeDecision` | A debtor's possible choice, liquidity, feasible bound, reserves and withholding |
| `FinancialNetworkStrategicComputationReview` | Attribution and limitations of numerical checking, not global equilibrium proof |
| `FinancialNetworkLatentFragilityAssessment` | Hypothetical coexistence diagnostics and the zero-profile margin, **not** realised default |

Only `ModelSpecification`, `InformationContent` and existing core financial-network terms are imported. Game-theory specialist and Guardian modules are **not mandatory imports**; other disciplines can consume this ontology through explicit cross-domain mappings. Model output and a genuine `PaymentActivity` are disjoint in the new candidate and node-decision classes. No OWL sameAs, equivalentClass, property chain or SHACL fact generation is added.

## 2. Source-derived mathematics (exactly conditional)

Source: El Kaissi, *Strategic Repayment and Latent Fragility in Financial Networks: Why Banks Delay Payments They Can Make* (November 2026), Sections II.A-II.D, III.A-III.C, IV.A-IV.B, V.A-V.C, Proposition 3, Proposition 4, Proposition 6, Proposition 8, Proposition 11 and Proposition 16.

The nominal matrix `L_ij` means **debtor i owes creditor j**. For each active debtor with `pbar_i = sum_j L_ij > 0`, the repayment fraction `s_i` satisfies `0<=s_i<=1`. Incoming early receipts are `z_i(s)=sum_j L_ji*s_j` and contractual claims are `zbar_i=sum_j L_ji`. Outside resources `e_i` are **signed** (in contrast to the Phase 4 *classical* EN submodel).

The paper's feasible cash and early-payment maximum are

`a_i = max(0, e_i + z_i)`,

`q_i = min(pbar_i, a_i)`.

Under Assumption 2, the interim funding-need scale is `kappa_i=omega_i+psi_i*(zbar_i-z_i)` with `omega_i>0` and `psi_i>=0`. When the funding-shortfall marginal cost `chi_i` exceeds the total marginal cost of deferral `delta_i`, the optimal critical retention quantile is `c_i=Gbar_i^{-1}(delta_i/chi_i)`; otherwise `c_i=0`. This yields `h_i=omega_i*c_i` and `nu_i=psi_i*c_i`.

The desired reserve and conditional best-response **payment amount** are

`H_i = h_i + nu_i*(zbar_i-z_i)`,

`p_i^BR = min(pbar_i, max(0, e_i+z_i-H_i))`.

The feasible/strategic wedge, `w_i = q_i-p_i >= 0`, is **delayed payable cash**, not necessarily final principal default. The model assumes early reserves can meet a temporary need before final principal falls due; late-interest charges come from a separate pledged account; terminal receipts are not recycled into the same settlement round. No later principal settlement event is inferred by this ontology.

The paper's Proposition 11 states that, for all active debtors, the zero profile is a best-response fixed point iff `e_i<=h_i+nu_i*zbar_i`, and the full profile is a fixed point iff `e_i+zbar_i>=pbar_i+h_i`. Both coexist iff both inequalities hold. The zero-profile margin is

`Gamma_0 = max_i (e_i-h_i-nu_i*zbar_i)/pbar_i`.

These are **conditional properties of one model**, not universal economics. A structural SHACL pass never proves the distributional assumption, the existence of a real liquidity need, or the correctness of a financial institution's reports. The complete-lattice result, monotone best-response iteration and any spectral sufficient condition remain **theory statements tied to those assumptions**. A tolerance-based computed candidate does not constitute a mathematical uniqueness proof.

## 3. Synthetic competency: mechanical full payment versus strategic coexistence

A **newly constructed** test case (NOT a case asserted to appear numerically in the paper) contains two active debtors A and B and a pure creditor C. Liabilities are `L_AB=L_BA=8` and `L_AC=L_BC=2` in arbitrary `GBP-millions`; both active banks owe 10 and are owed 8. Each has signed outside resources `e=3`, baseline reserve `h=1` and confidence response `nu=1`.

A fully specified illustrative funding shock uses a Lomax normalised law with shape 3 and scale 2, survival `Gbar(y)=(1+y/2)^(-3)`, strictly positive density and finite mean 1. With `omega=1`, `psi=1`, `chi=27`, `delta=8`, the source's quantile condition holds exactly at `c=1` because `Gbar(1)=8/27`. This is not an empirically estimated distribution.

- In **classical EN**, each active debtor's proportional exposure has 80% to the other bank and 20% to C, so the active block's spectral radius is 0.8. EN yields **unique full early clearing** `(10,10,0)` for e=(3,3,0).
- In the **strategic game**, the all-zero active repayment profile is a best-response fixed point: when z=0, desired reserves are 9, available cash 3, and chosen early payment zero.
- Full early repayment is also a best-response fixed point: when z=8, reserve target is 1, available cash 11, and chosen early payment 10.
- The fragility margin is `Gamma_0=(3-1-8)/10=-0.6`, satisfying the model's zero-profile condition. Full payment is also feasible and optimal. Hence the illustrative strategic model admits both extremal fixed points without asserting an observed crisis.
- An intermediate hypothetical profile `s=(0.5,0.5)` pays 5 each, is mechanically feasible (`q=7`) but is **not** a best response (`p_i^BR=2`). The distinct status is preserved by the validation and exact arithmetic checker.

This example is directly based on the paper's **analytical conditions**, but its link amounts and parameter values are original constructed test inputs. No real banks, empirical observations, calibration, payment or insolvency are claimed.

## 4. Validation and epistemic integrity

Seven opt-in SHACL NodeShapes and 27 SPARQL SELECT controls enforce enumerated theory assumptions, exact active-debtor coverage, direction/unit/window continuity, positive/zero reserve parameters, source attribution, candidate/position backlinks, arithmetic feasibility and distinction between mechanically feasible and assessed best-response payments. No SHACL constraints are automatically activated merely by importing EFFO. The profile is explicitly selected by consumer tests.

The independent Decimal checker in `scripts/check_financial_network_strategic_phase5.py` recomputes bilateral receipts from the **as-asserted** liability entries, checks the critical-quantile formula for the narrow illustrative Lomax law, reconciles claimed bank-level totals and reserves, checks best response for `assessed-model-best-response` candidates, and checks the conditional coexistence inequalities and Gamma_0. The checker **fails closed on unknown shock laws**, rather than claiming a universal quantile algorithm. This is a *synthetic competency checker*, not a general-purpose bank payments solver or a theorem prover.

Adversarial tests challenge source/type attribution, currency/timing scope, missing debtors, duplicate choices, falsified incoming cash, false best-response claims, spurious legal-event identities and false fragility labels. Mandatory pySHACL tests run in GitHub CI and do not skip when pySHACL is unavailable. OWL 2 DL and HermiT checks remain in the Java validation chain.

## 5. Source integrity and import policy

After the Phase 4 corrective patch has passed:

| Root | OWL documents |
|---|---:|
| Historical specialised chain | 55 (unchanged) |
| Independent accounting consumer | 23 (unchanged) |
| Original financial-network consumer | 13 (unchanged) |
| Phase 3 topology/settlement ontology | 13 (unchanged) |
| Phase 4 EN clearing ontology | 14 (unchanged) |
| **Phase 5 strategic repayment ontology alpha.2** | **14** |

Exactly **61 ontology documents** with **five independent import heads** are expected: historical specialised, accounting consumer, financial-network consumer, mechanical EN clearing and strategic repayment. Both theory modules are sibling imports of topology. Earlier canonical OWL files, Phase 2/3/4 version IRIs and their historical SHA-256 governance locks are not overwritten. The live specialised validator and Python regression tests check both independent theory closures rather than conflating them; original Phase 4 test and validator snapshots remain independently auditable in `docs/validation/archive/financial-networks-phase4/`. The previous Phase 5 alpha.1 source and manifest are archived as immutable text while alpha.2 is the active source.

## Next phase

Financial Networks Phase 6 will formalise **liquidity commitment contracts and their effect on strategic early settlement**, keeping facility entitlements, capacity, contingent drawdown and actual payment distinct. The user-supplied *Liquidity Commitments and Strategic Settlement* paper will be the primary theoretical source; current Phase 5 does not implement that contract mechanism.


## Independent mechanism architecture (alpha.2)

- Mechanical Eisenberg–Noe (`financial-network-clearing`) and strategic repayment
  (`financial-network-strategic-repayment`) are **sibling modules**, each importing
  `financial-network-topology`. Neither requires the other's assumptions or axioms.
- `FinancialNetworkStrategicCandidate` remains disjoint with `PaymentActivity`,
  but its former unconditional disjointness with `FinancialNetworkENCandidate`
  was removed: a generic comparison should not make two descriptions of one
  hypothetical payment profile logically inconsistent by default. A future
  explicit comparison ontology may introduce reviewed alignment axioms.
- The separately opt-in `financial-network-strategic-structural.ttl` SHACL profile
  is for *incomplete or alternative-theory representations*. It accepts an
  unsupported shock law as an attributed string and does not infer proof of its
  validity. The existing `financial-network-strategic-repayment.ttl` SHACL
  profile remains the **complete, theory-specific numerical competency**. The
  exact-arithmetic checker continues to reject unsupported shock laws when
  mathematical verification is actually requested.
- Existing Phase 4 ontology, Phase 3 topology and historical root files are
  byte-for-byte unchanged. The original Phase 5 ontology and Phase 5 lock
  are retained as immutable text snapshots in `docs/validation/archive/`.
