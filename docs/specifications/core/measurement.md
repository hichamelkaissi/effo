# Economic measurement — development alpha 1

Phase 2.8a implements CORE-12, CORE-13 and CORE-19 through ECQ-023/024, 025/026 and 037/038. The independent module imports financial instruments and preserves the previous eleven-module closure. This is not a release or a claim of accounting standards compliance.

## Bounded record profile

A monetary measurement explicitly identifies its subject, context, basis, reference time and existing QuantityValue. Stock and flow are disjoint in this profile. Stocks use exact instants; flows use exact intervals. A rate records a monetary flow divided by the number of whole UTC calendar months between its endpoints; its currency is that of the source flow. A ratio is the quotient of two comparable monetary magnitudes; it need not be a probability. Both derived magnitudes are exact terminating decimals in this profile; no implicit rounding or annualisation is permitted. Nominal and real measurements are explicitly classified; real records identify a price reference instant. No deflation operation or price-index inference is implemented.

An aggregation identifies a result, at least two direct components, a common context and a versioned method. Components and result must share the stock/flow category, temporal extent, currency and measurement basis. Distinct component subjects are required; nested aggregates are excluded. A consolidation subtracts explicitly identified nonnegative internal eliminations, at most one per component in this bounded profile. Arithmetic uses exact rational values. These controls cannot establish that economically overlapping exposures are absent; scope and elimination completeness must be assessed separately.

Reconciliation requires opening and closing stocks for the same subject, basis and context. All signed net flows and adjustments cover exactly the interval between the stock reference instants and use the same currency. Adjustments are separately classified and may not also be counted as transaction flows. Closing stock equals opening stock plus flows plus adjustments. No automatic causal or legal conclusion follows.

Accounting recognition records identify the subject, applicable framework, context, time and conclusion content. Two frameworks can recognise the same subject differently. Neither recognition nor the absence of a recognition record establishes legal ownership. No accounting recognition criteria, jurisdiction-specific classifications or compliance assessments are asserted.

## Verification

Synthetic fixture: GBP 100 stock, GBP 20 four-month flow, GBP 5/month, ratio 0.2; consolidation 100 + 50 - 20 = 130; reconciliation 100 + 20 - 5 = 115; separate recognition under two frameworks. Python checks arithmetic, exact period compatibility and explicit type/cardinality; SHACL checks structural profile; OWL checks closure, satisfiability, entailment and non-entailment. The fixture is synthetic, not economic data. No external imports or implicit FX. Formal CI remains pending until execution evidence is obtained.

Source grounding: original EFFO economic core requirements and competency contracts, existing core reference register (Romer, Copeland–Weston–Shastri, Ingersoll). This is an engineering profile, not a new exhaustive literature or standards review. Specialist national accounts and accounting frameworks are deferred to domain modules.
