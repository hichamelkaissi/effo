# Economic and financial ontological commitments

Status: proposed. These are original design commitments, not universal economic laws. The foundational ADRs and release gate remain in force.

## EOC-01 — Reality is distinct from its theoretical and empirical representations

Design consequence: EFFO core MUST preserve this distinction: Reality is distinct from its theoretical and empirical representations.

Acceptance: Retrieve actual household H and representative household R as distinct resources, with R in model M and no identity inference. Model membership must not classify R as an observed household.

Literature pointers: MWG-1, ROM-1.

## EOC-02 — Economic agency is distinct from rationality assumptions

Design consequence: EFFO core MUST preserve this distinction: Economic agency is distinct from rationality assumptions.

Acceptance: Retrieve agent A with an explicitly recorded intransitive choice pattern and model B with a rationality assumption. Do not infer completeness or transitivity for A from economic participation.

Literature pointers: MWG-1, ING-1.

## EOC-03 — Economic roles are contextual and may change over time

Design consequence: EFFO core MUST preserve this distinction: Economic roles are contextual and may change over time.

Acceptance: Retrieve A as borrower in arrangement X during 2025 and lender in Y during 2026 using separate role assignments. A role from X must not appear as a role in Y.

Literature pointers: CWS-1.

## EOC-04 — Organisations are distinct from institutional rules

Design consequence: EFFO core MUST preserve this distinction: Organisations are distinct from institutional rules.

Acceptance: Retrieve organisation O, rule R and applicable interval; changing R does not replace O. Do not infer that a bank is a rule or that every rule is law.

Literature pointers: NOR-1, NOR-2.

## EOC-05 — Economic resources are distinct from rights over resources

Design consequence: EFFO core MUST preserve this distinction: Economic resources are distinct from rights over resources.

Acceptance: Retrieve a machine, a licence to use it, and a service supplied using it with separate identifiers. Do not identify licence with machine or infer ownership from resource use.

Literature pointers: MWG-2, NOR-1.

## EOC-06 — Ownership, possession, control and beneficial interest are independently represented

Design consequence: EFFO core MUST preserve this distinction: Ownership, possession, control and beneficial interest are independently represented.

Acceptance: Retrieve owner A, custodian B, controller C and beneficiary D of resource X in the same interval. Custody must not entail legal title or beneficial ownership.

Literature pointers: NOR-1, NOR-2.

## EOC-07 — Rights, claims, obligations and contractual instruments have distinct identities

Design consequence: EFFO core MUST preserve this distinction: Rights, claims, obligations and contractual instruments have distinct identities.

Acceptance: Retrieve agreement, creditor entitlement, debtor duty and document independently; record their explicitly declared linkage. A claim must not be merged with its document, or every duty classified as financial debt.

Literature pointers: CWS-1, CWS-2.

## EOC-08 — Economic activities are distinct from their recorded and measured quantities

Design consequence: EFFO core MUST preserve this distinction: Economic activities are distinct from their recorded and measured quantities.

Acceptance: Retrieve production event P, output observation Q and quantity value V separately, with Q referring to P. A revised output observation must not imply another production event.

Literature pointers: MWG-3, ROM-1.

## EOC-09 — Economic value is distinct from price, cost and utility

Design consequence: EFFO core MUST preserve this distinction: Economic value is distinct from price, cost and utility.

Acceptance: Retrieve quote GBP 105, transaction GBP 100, cost GBP 80 and a model utility score as four records. Do not equate utility to money or infer price from cost.

Literature pointers: CWS-1, MWG-1.

## EOC-10 — Valuation depends on method, time and context

Design consequence: EFFO core MUST preserve this distinction: Valuation depends on method, time and context.

Acceptance: Retrieve two valuations of one asset at a common date, with different methods and values. Reject an approved valuation lacking required currency, basis or valuation date; do not overwrite one with the other.

Literature pointers: CWS-1, CWS-2, ING-1.

## EOC-11 — Financial instruments are distinct from their cash flows and valuations

Design consequence: EFFO core MUST preserve this distinction: Financial instruments are distinct from their cash flows and valuations.

Acceptance: Retrieve an instrument, its terms, scheduled payment and realised payment and separate valuation. A scheduled payment must not be inferred to have occurred.

Literature pointers: CWS-2, ING-1.

## EOC-12 — Stocks, flows, rates and ratios have distinct measurement semantics

Design consequence: EFFO core MUST preserve this distinction: Stocks, flows, rates and ratios have distinct measurement semantics.

Acceptance: Retrieve a GBP 100 stock at date T, GBP 20 flow over interval I, GBP 5 per month rate and 0.2 dimensionless ratio. Reject addition of a stock to a flow without an explicit transformation and aligned units.

Literature pointers: ROM-1, CWS-1.

## EOC-13 — Aggregation is explicitly defined rather than inferred from membership alone

Design consequence: EFFO core MUST preserve this distinction: Aggregation is explicitly defined rather than inferred from membership alone.

Acceptance: Retrieve consolidated total GBP 130 from A=100, B=50 and explicit internal elimination=20 using a named scope and method. Do not infer GBP 150 solely from group membership or silently add different currencies.

Literature pointers: ROM-1.

## EOC-14 — Preferences, utility representations and observed choices remain distinct

Design consequence: EFFO core MUST preserve this distinction: Preferences, utility representations and observed choices remain distinct.

Acceptance: Retrieve preference relation P, representing function U and observed choice C as separate records with scopes. Do not infer preference completeness, revealed preference or a unique utility function without stated conditions.

Literature pointers: MWG-1, ING-1.

## EOC-15 — Expectations and forecasts are distinct from realised outcomes

Design consequence: EFFO core MUST preserve this distinction: Expectations and forecasts are distinct from realised outcomes.

Acceptance: Retrieve dated forecast 2% and subsequent realised observation 3%, retaining forecast issue time and target period. Do not treat the forecast as an observed outcome or allow future information into a historical forecast query.

Literature pointers: ROM-1, ING-1.

## EOC-16 — Risk exposure, risk measurement and uncertainty assessments remain distinct

Design consequence: EFFO core MUST preserve this distinction: Risk exposure, risk measurement and uncertainty assessments remain distinct.

Acceptance: Retrieve exposure E, vulnerability assessment V, loss event L, risk estimate R and uncertainty record U with separate targets. Do not equate exposure amount, possible loss, realised loss and probability of loss.

Literature pointers: ING-1, CWS-2.

## EOC-17 — Market equilibrium is not a universal property of economic systems

Design consequence: EFFO core MUST preserve this distinction: Market equilibrium is not a universal property of economic systems.

Acceptance: Retrieve model equilibrium solution S under specification M and actual market transaction T without equilibrium assertion. Do not infer market clearing, no arbitrage or efficiency from Market membership.

Literature pointers: MWG-1, CWS-1, ING-1.

## EOC-18 — Economic and financial theories may coexist without universal compatibility

Design consequence: EFFO core MUST preserve this distinction: Economic and financial theories may coexist without universal compatibility.

Acceptance: Retrieve two competing mechanisms with different assumptions, contexts and attributed evidence. Do not infer causal effect from association, or reconcile incompatible claims by identity.

Literature pointers: MWG-1, ROM-2, ING-1.

## EOC-19 — Accounting classifications depend on the applicable reporting framework

Design consequence: EFFO core MUST preserve this distinction: Accounting classifications depend on the applicable reporting framework.

Acceptance: Retrieve two recognition records for the same economic resource under explicitly different reporting bases. Do not infer legal ownership from accounting recognition or assert universal equivalence of classifications.

Literature pointers: CWS-2.

## EOC-20 — Legal and regulatory effects are qualified by jurisdiction and validity

Design consequence: EFFO core MUST preserve this distinction: Legal and regulatory effects are qualified by jurisdiction and validity.

Acceptance: Retrieve rule applicability for jurisdiction J, date T and explicit exception status; preserve distinct legal text and rule. Do not infer enforceability in another jurisdiction, or from the mere existence of a signed document.

Literature pointers: NOR-1, NOR-2.
