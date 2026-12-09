# Core competency scenarios and acceptance contracts

All cases are synthetic, planned and not executable yet. Positive cases require exact selected records; negative cases require a reasoner non-entailment check or explicit validation rejection according to the claim. Each future executable case must specify fixture, query or probe, entailment regime, comparator and exact RDF-term expectations. No absence-of-triple test alone establishes non-entailment.

## ECQ-001 (positive) — CORE-01

Retrieve actual household H and representative household R as distinct resources, with R in model M and no identity inference.

Owner: agents. Status: planned.

## ECQ-002 (negative) — CORE-01

Model membership must not classify R as an observed household.

Owner: agents. Status: planned.

## ECQ-003 (positive) — CORE-02

Retrieve agent A with an explicitly recorded intransitive choice pattern and model B with a rationality assumption.

Owner: agents. Status: planned.

## ECQ-004 (negative) — CORE-02

Do not infer completeness or transitivity for A from economic participation.

Owner: agents. Status: planned.

## ECQ-005 (positive) — CORE-03

Retrieve A as borrower in arrangement X during 2025 and lender in Y during 2026 using separate role assignments.

Owner: agents. Status: planned.

## ECQ-006 (negative) — CORE-03

A role from X must not appear as a role in Y.

Owner: agents. Status: planned.

## ECQ-007 (positive) — CORE-04

Retrieve organisation O, rule R and applicable interval; changing R does not replace O.

Owner: agents. Status: planned.

## ECQ-008 (negative) — CORE-04

Do not infer that a bank is a rule or that every rule is law.

Owner: agents. Status: planned.

## ECQ-009 (positive) — CORE-05

Retrieve a machine, a licence to use it, and a service supplied using it with separate identifiers.

Owner: resources. Status: planned.

## ECQ-010 (negative) — CORE-05

Do not identify licence with machine or infer ownership from resource use.

Owner: resources. Status: planned.

## ECQ-011 (positive) — CORE-06

Retrieve owner A, custodian B, controller C and beneficiary D of resource X in the same interval.

Owner: rights-obligations. Status: planned.

## ECQ-012 (negative) — CORE-06

Custody must not entail legal title or beneficial ownership.

Owner: rights-obligations. Status: planned.

## ECQ-013 (positive) — CORE-07

Retrieve agreement, creditor entitlement, debtor duty and document independently; record their explicitly declared linkage.

Owner: rights-obligations. Status: planned.

## ECQ-014 (negative) — CORE-07

A claim must not be merged with its document, or every duty classified as financial debt.

Owner: rights-obligations. Status: planned.

## ECQ-015 (positive) — CORE-08

Retrieve production event P, output observation Q and quantity value V separately, with Q referring to P.

Owner: activities. Status: planned.

## ECQ-016 (negative) — CORE-08

A revised output observation must not imply another production event.

Owner: activities. Status: planned.

## ECQ-017 (positive) — CORE-09

Retrieve quote GBP 105, transaction GBP 100, cost GBP 80 and a model utility score as four records.

Owner: value-money. Status: planned.

## ECQ-018 (negative) — CORE-09

Do not equate utility to money or infer price from cost.

Owner: value-money. Status: planned.

## ECQ-019 (positive) — CORE-10

Retrieve two valuations of one asset at a common date, with different methods and values.

Owner: value-money. Status: planned.

## ECQ-020 (negative) — CORE-10

Reject an approved valuation lacking required currency, basis or valuation date; do not overwrite one with the other.

Owner: value-money. Status: planned.

## ECQ-021 (positive) — CORE-11

Retrieve an instrument, its terms, scheduled payment and realised payment and separate valuation.

Owner: financial-instruments. Status: planned.

## ECQ-022 (negative) — CORE-11

A scheduled payment must not be inferred to have occurred.

Owner: financial-instruments. Status: planned.

## ECQ-023 (positive) — CORE-12

Retrieve a GBP 100 stock at date T, GBP 20 flow over interval I, GBP 5 per month rate and 0.2 dimensionless ratio.

Owner: measurement. Status: planned.

## ECQ-024 (negative) — CORE-12

Reject addition of a stock to a flow without an explicit transformation and aligned units.

Owner: measurement. Status: planned.

## ECQ-025 (positive) — CORE-13

Retrieve consolidated total GBP 130 from A=100, B=50 and explicit internal elimination=20 using a named scope and method.

Owner: measurement. Status: planned.

## ECQ-026 (negative) — CORE-13

Do not infer GBP 150 solely from group membership or silently add different currencies.

Owner: measurement. Status: planned.

## ECQ-027 (positive) — CORE-14

Retrieve preference relation P, representing function U and observed choice C as separate records with scopes.

Owner: decisions. Status: planned.

## ECQ-028 (negative) — CORE-14

Do not infer preference completeness, revealed preference or a unique utility function without stated conditions.

Owner: decisions. Status: planned.

## ECQ-029 (positive) — CORE-15

Retrieve dated forecast 2% and subsequent realised observation 3%, retaining forecast issue time and target period.

Owner: decisions. Status: planned.

## ECQ-030 (negative) — CORE-15

Do not treat the forecast as an observed outcome or allow future information into a historical forecast query.

Owner: decisions. Status: planned.

## ECQ-031 (positive) — CORE-16

Retrieve exposure E, vulnerability assessment V, loss event L, risk estimate R and uncertainty record U with separate targets.

Owner: financial-instruments. Status: planned.

## ECQ-032 (negative) — CORE-16

Do not equate exposure amount, possible loss, realised loss and probability of loss.

Owner: financial-instruments. Status: planned.

## ECQ-033 (positive) — CORE-17

Retrieve model equilibrium solution S under specification M and actual market transaction T without equilibrium assertion.

Owner: activities. Status: planned.

## ECQ-034 (negative) — CORE-17

Do not infer market clearing, no arbitrage or efficiency from Market membership.

Owner: activities. Status: planned.

## ECQ-035 (positive) — CORE-18

Retrieve two competing mechanisms with different assumptions, contexts and attributed evidence.

Owner: decisions. Status: planned.

## ECQ-036 (negative) — CORE-18

Do not infer causal effect from association, or reconcile incompatible claims by identity.

Owner: decisions. Status: planned.

## ECQ-037 (positive) — CORE-19

Retrieve two recognition records for the same economic resource under explicitly different reporting bases.

Owner: measurement. Status: planned.

## ECQ-038 (negative) — CORE-19

Do not infer legal ownership from accounting recognition or assert universal equivalence of classifications.

Owner: measurement. Status: planned.

## ECQ-039 (positive) — CORE-20

Retrieve rule applicability for jurisdiction J, date T and explicit exception status; preserve distinct legal text and rule.

Owner: rights-obligations. Status: planned.

## ECQ-040 (negative) — CORE-20

Do not infer enforceability in another jurisdiction, or from the mere existence of a signed document.

Owner: rights-obligations. Status: planned.
