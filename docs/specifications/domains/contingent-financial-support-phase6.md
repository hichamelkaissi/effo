# EFFO Phase 6 - Contingent Financial Support (reusable ontology)

**Status:** opt-in alpha, ontology engineering; not a dataset, economic-truth certificate, or released inference policy.

## Objective and design choice

The Phase 6 task is NOT to encode one paper or a particular liquidity contract design as universal financial ontology semantics. This independent module formalises two reusable **information roles**, reusing existing EFFO agents, agreements, instruments, monetary records and source/model concepts:

1. `ContingentFinancialSupportSpecification`: an attributed specification of *potential* financial support. It is **not itself** a legally enforceable agreement, a cash commitment that has been accepted, or a payment.
2. `FinancialSupportAvailabilityAssessment`: an attributed or model-local statement about support access or availability; it is **not** a funding occurrence or verified entitlement.

Both are `InformationContent`, explicitly disjoint from `PaymentActivity`. An actual `EconomicAgreement`, `FinancialInstrument` or `PaymentActivity` must be described or evidenced separately. The ontology imports **only the existing `financial-instruments` core** (12 documents in its closure, including this module); it does not import mechanical clearing, strategic repayment, game theory, the Guardian or network topology.

**Reuse over proliferation:** 2 classes, 11 optional object properties and zero new scalar numerical datatypes. Existing `MonetaryValueRecord` records measurements in their own context. Multiple monetary assessments or incompatible sources may coexist; neither OWL nor this SHACL profile selects which assertion is true.

## Generality and examples

The same vocabulary can describe an unverified standby credit line, an emergency guarantee, a public liquidity programme, collateral-backed contingent finance, or a reserve-preserving commitment. It does not require that the provider be a bank, that the support be collateralised or unconditional, that a cap be positive, that a facility is drawn, or that an equilibrium is unique.

The user's paper *Liquidity Commitments and Strategic Settlement in Financial Networks* motivates one **application**: a reserve-preserving entitlement contingent on incoming settlement shortfalls. Its canonical and affine schedules, caps, utilisation charges, spectral tests and equilibrium claims are theory-specific **validation or application profiles**. They are deliberately not asserted as EFFO-wide axioms. No results from the paper are silently promoted to facts about real banks.

## How to use

Import the ontology explicitly:

`https://w3id.org/effo/ontology/domains/contingent-financial-support`

This module is not added to the historical profile or mandatory Financial Networks consumer profile. If source information is incomplete, asserting only the specification type is valid under OWL open-world semantics; SHACL constraints are separately opt-in. The `contingent-financial-support-structural.ttl` profile checks **only** the declared types of present relations and has no `sh:minCount`, mandatory cap, status enumeration, fixed provider or one-model assumption. Do not mistake SHACL conformance for claim verification or legal enforceability.

## Ontological competency boundaries

- Can an attributed contingent support description exist without a signed agreement? **Yes.**
- Can an alternative model, unknown shock distribution or cross-currency support be represented without new ontology classes? **Yes.** Source-specific conditions and monetary value records provide interpretation.
- Does providing an availability assessment entail actual funds, a valid claim, a payment or absence of insolvency? **No.**
- Can the same vocabulary represent a guarantee unrelated to a financial network? **Yes.** No network ontology import is required.
- Are specific eligibility functions, optimality claims and price schedules universally validated? **No.** Such profiles must be explicitly chosen.

## Scope and future work

This is a general conceptual bridge **within the economic and financial domain**. It cannot literally solve any mathematical or scientific problem by itself; rather, it should accommodate any financial-support theory without revising the historical economic vocabulary. Subsequent application profiles may reference theoretical rules, game-theoretic concepts, policy instruments or empirical evidence **without making their imports mandatory for this ontology**.

Historical ontology versions, the standalone accounting profile, the canonical financial-network consumer, EN clearing and strategic repayment are not modified. Old SHA-256 locks remain untouched. New source hashes are recorded in the independent Phase 6 lock.

## Integrity across development versions

Phase 5 alpha.2 recorded exact SHA-256 hashes of the live Java validator and associated regression tests. Phase 6 preserves the original source bytes of all four evolved files under `docs/validation/archive/contingent-financial-support-phase6/phase5-alpha2/` with `.txt` suffixes. The **original Phase 5 lock is not changed**. Its historical governance test is updated to check the archived bytes, while the newly added Phase 6 lock covers current source bytes. This is a provenance-preserving development migration, not a relaxation of previous acceptance.
