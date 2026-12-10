# EFFO Financial Networks — Phase 1: cross-domain settlement competency

**Status:** opt-in, non-generative, synthetic cross-domain integration layer. This is the start of the Financial Networks and Systemic Risk workstream, **not** a new canonical ontology release, an empirical validation, a structural default model, or proof of a game-theoretic equilibrium. No historical OWL import, Guardian, accounting or governance lock is edited.

## Design: one integrated case, without collapsing distinct kinds of entities

EFFO already distinguishes financial claims and obligations, payment promises and events, observed accounting records, game-theoretic specifications, and attributed epistemic warrants. The financial network layer should **integrate** these domains without merging their identities. A bank can have a debt obligation, a creditor can hold the corresponding claim, a scheduled cash flow can describe future performance, a journal can describe a recorded event, a model can predict a payment and a Guardian warrant can evaluate the evidence. None is automatically the other. The existence of an authentic document does not entail actual performance, solvency, legal enforceability, or the correctness of a rating.

Phase 1 uses `urn:effo:financial-network-competency:phase1:` to describe and validate **fictional, model-local case records**. It is intentionally NOT added to `ontology/`, because all existing closure and source-byte contracts must remain unchanged while the new financial-network vocabulary and import plan undergo review. Its `constraints/profiles/financial-networks/` shapes are selected explicitly; importing EFFO never activates them.

| Existing domain | Canonical EFFO concepts reused | Distinction retained |
|---|---|---|
| Rights and obligations | `FinancialDebtObligation`, `DirectedClaim`, `obligor`, `rightHolder`, `claimCounterparty`, `correspondingObligation` | Debtor to creditor direction; a record does not prove enforceability |
| Financial instruments and activities | `LoanInstrument`, `ScheduledCashFlow`, `FinancialExposureRecord`, `PaymentActivity` | Future cash-flow promise and exposure record are not an actual payment |
| Game theory and microeconomics | `ModelSpecification`, `GameClearingBenchmark`, `GameFinancialCoordinationOutcome` | Mechanical capacity, a feasible strategy and a verified equilibrium are different |
| Accounting | `AccountingJournalEntry`, `accEntrySource`, `accEntryUnderlyingOccurrence` | A bookkeeping record does not create a payment occurrence |
| Epistemic Guardian | `GuardianInferenceWarrant`, `EvidenceItem`, `SourceVersion`, `Proposition` | Publication provenance and an unresolved warrant never become financial truth |
| Network reasoning | Explicit debtor/creditor linkage and model-only `SettlementScenario`/`SettlementProfile` | Model topology and simulated settlement do not assert contagion, default or observed losses |
| Liquidity design | Model-only `LiquidityCommitmentScenario` | A committed facility cap is not an amount drawn or a payment settled |

## Mathematical orientation and examples

**Direction convention:** `L_ij` means nominal debt owed by debtor `i` to creditor `j`, not the reverse. The debtor-side total is `pbar_i = sum_j L_ij`; creditor `j` has the corresponding contractual receipt. A direction of **modelled stress transmission** can differ from legal liability direction; later phases must model these separately rather than reuse one edge class for both.

**Example A — incoming payment and feasible repayment (El Kaissi, Strategic Repayment, Section II.A).** A model bank owes GBP 100 million, has GBP 20 million in unrestricted cash, and is owed GBP 80 million by another bank. At full receipt its contemporaneous mechanical capacity is GBP 100 million. If only GBP 60 million arrives, its maximum feasible payment falls to GBP 80 million. The fixture contains two **distinct** directional contractual links: A owes B GBP 80 million, while B owes C GBP 100 million. B is simultaneously creditor on the upstream link and debtor on the downstream link. Both legal directions are checked separately, and the two hypothetical receipt states are stored separately. It also stores a third **feasible, not verified optimal** choice of GBP 0 million at full receipt. This stresses the logical separation:

- a contractual claim of GBP 80 million;
- GBP 80 million or GBP 60 million of *assumed* incoming funds;
- the mechanical upper bound on a bank's early payment;
- a *hypothetical strategic choice* within that bound;
- actual payment performance, which is **never asserted** by the fixture.

For positive cash in this model, `maximum_early_payment = min(outgoing_due, outside_cash + assumed_incoming)`. The SHACL-SPARQL profile checks that calculation using typed decimals, confirms the incoming amount does not exceed the stated claim in this simple no-overpayment example, and rejects a choice above feasibility. The numbers are not empirical bank records.

**Example B — strategic freeze distinct from default (El Kaissi, Strategic Repayment, four-bank illustration, Table 1).** Of GBP 255 million due at the morning cut-off, the model's low-payment equilibrium pays GBP 22 million early and defers GBP 233 million. Under the paper's stated continuation-cash and pledge assumptions, all principal ultimately settles at the final cut-off. Another equilibrium pays all GBP 255 million early. The fixture therefore has explicit separate values for `paidEarly`, `deferredAtCutoff`, `terminalPrincipalSettled` and `terminalPrincipalDefault`. The identities `due = early_paid + early_deferred` and `due = final_settled + final_default` are validated, but they are **numerical consistency checks**, not independent certification of the model's equilibrium.

**Example C — commitment distinct from usage (El Kaissi, Liquidity Commitments, Section 5.3).** A canonical entitlement schedule with a GBP 17 million committed cap and 0.4 basis-point usage charge uniquely implements full early repayment in the paper's specified model, whereas the affine comparison permits a partial-payment equilibrium with Bank A paying nothing early and Bank B paying GBP 14.7 million. The facility can remain undrawn at full payment. The Phase 1 records retain a separate `committedCapacity` and `drawnAtFullPayment`; they do not claim that an institution actually offered, used or honoured such a contract.

## Sixteen opt-in SHACL-SPARQL controls

| IDs | Group | What is checked |
|---|---|---|
| F1-01–F1-06 | Contract, clearing model, accounting and Guardian | Incoming and outgoing obligation directions, common game model, journal source, unresolved warrant and avoidance of actual-payment/identity promotion |
| F1-07–F1-11 | Payment scenarios | Claim bounds, exact mechanical capacity, hypothetical choice feasibility, matching source attribution, no real payment/loss assertions |
| F1-12–F1-14 | Four-bank settlement | Early and final principal accounting, freeze vs full-payment status, no realised-loss promotion |
| F1-15–F1-16 | Liquidity commitment | Cap vs drawn amount, hypothetical facility vs real payment/loss |

Each target also has mandatory typed SHACL property constraints. `SHACL` is used for non-generative validation; shapes contain no `sh:rule`, `sh:construct`, OWL `sameAs`, OWL `equivalentClass` or global subclass assertions. A well-formed document can still be factually false, miss a counterparty or misstate a contract. The Guardian remains non-endorsing.

## What the policy does not prove

This phase does **not** calculate strategic best responses, solve the Eisenberg–Noe fixed point, verify equilibrium uniqueness, estimate a graphon, identify empirical bilateral exposures, enforce regulatory accounting, validate liquidity stress mechanisms, determine contractual enforceability, or demonstrate real contagion. In particular, SHACL's arithmetic and source checks do not supply evidence for the truth of their inputs. The ledger entry in the fictional example is explicitly illustrative, without `accEntryUnderlyingOccurrence`.

The Phase 1 test suite checks every embedded SELECT query against a positive synthetic fixture, isolates adversarial mutations for each type of mistake, and separately requires the *real pySHACL engine* to accept valid cases and reject invalid ones. Tests do not skip pySHACL if it is absent: CI fails instead. Existing historical OWL/HermiT, JUnit and unified-evidence checks remain unchanged.

## Phase 2 migration boundary and subsequent work

1. Review the Phase 1 competency vocabulary against canonical ontology identity, import closure, licensing and byte locks; only then define a new *versioned canonical* Financial Networks module and consumer profile, with explicit import-head and independent-root validation.
2. Introduce time-indexed bilateral liabilities, currencies, netting sets, creditor seniority, contractual enforceability assessments and precise distinctions between a claim, a liability, an exposure estimate and a recognised accounting position. Preserve legal, reporting and epistemic status separately.
3. Add clearing and settlement semantics: gross/net flows, actual versus promised payment, early versus final settlement, incomplete information, reserve and liquidity timing, funded late interest, default and recovery.
4. Add opt-in mechanism profiles for Eisenberg–Noe, strategic payment games, liquidity hoarding, fire-sale externalities and counterparty revaluation, with explicit hypotheses, model assumptions and identified source/validation status.
5. Add network reconstruction and graphon specifications with observed versus reconstructed links and uncertainty qualifications; validate using known-ground-truth synthetic networks before empirical analysis.

The new network domain must exploit the existing accounting, game theory, microeconomics, financial-instrument and epistemic modules **without** flattening their boundaries into a single undifferentiated bank-transaction type.
