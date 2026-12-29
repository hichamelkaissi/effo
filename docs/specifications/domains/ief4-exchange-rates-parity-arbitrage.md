# EFFO IEF4 — Exchange rates, parity and arbitrage: acceptance contract

## Purpose
IEF4 extends IEF1–IEF3 with seven informational classes and a small number of qualified comparison properties. It is **ontology vocabulary and opt-in reasoning assistance**, not a production market data set, a taxonomy of all currencies, a knowledge graph, or a new universal financial model.

* A directionally identified quote is not an executed trade or future realisation.
* Spot, forward, expected future spot and price-index comparisons have distinct meanings.
* Covered interest parity (CIP), uncovered interest parity (UIP) and purchasing-power parity (PPP) are different conditional propositions; no global OWL identity/equivalence is introduced.
* Arbitrage requires executable, synchronized bid/ask quotes, settlement/funding terms, capacity and costs. A midpoint or hypothetical path factor greater than one does **not** establish profit.
* Missing data, unknown rates, incompatible time conventions and wrong quote directions **fail closed**. No zero-by-default, zero-risk-by-default or negation-as-failure.
* A source citation, a conditional calculation, and an observation are distinguishable; confidence and scientific truth remain unassessed.

## Source grounding (uploaded reference editions)
- Madura, *International Financial Management*, 14th ed., Chapters 3–8: quotations, forwards, currency derivatives, triangular arbitrage, interest-rate parity, inflation and exchange rates.
- Schmitt-Grohé, Uribe and Woodford, *International Macroeconomics* (2016 manuscript), Chapter 8 (CIP; pricing kernel and UIP; forward premium puzzle) and Chapter 9 (law of one price, PPP and non-tradables). Chapter 8 explicitly shows UIP need not hold merely because capital is mobile.
- Krugman, Obstfeld and Melitz, *International Economics: Theory and Policy*, 12th ed., Chapters 14–18: exchange rates, asset markets, monetary policy and price levels.
- Obstfeld and Rogoff, *Foundations of International Macroeconomics*, international asset market and nominal exchange rate chapters, as broad context (uploaded scan is incomplete).

These references motivate conditional models and non-identical theories; nothing in them warrants applying a numerical parity as an unrestricted axiom. Nagel's *Knowledge* and Godfrey-Smith's *Theory and Reality* motivate the continued separation of truth, justification, evidence, model assumptions and empirical tests.

## Formal transfer competence
An exchange quotation is a ratio of explicitly specified units. This is reusable for trade, non-financial conversion systems, resource accounting and other unfamiliar domains. Reusing the *ratio structure* does not imply the system contains currency, actual payments, trade, or arbitrage. A pattern match may be a **candidate**, not an adopted scientific assertion.

## Numerical comparison contract
- `counter-per-base`: one base unit corresponds to `rate` counter units; no automatic inversion of prices.
- Explicit spot and forward/expected observations must match base unit, counter unit, context and observation time.
- `internationalMechanismDescriptionComparableRatio` is a supplied positive, comparable **ratio under the chosen horizon**, not proof of a traded return. The assessment horizon must be explicit and match the forward or expectation horizon, or the spot valuation horizon in the price-parity demonstration.
- CIP example: `F/S` compared to declared gross-return ratio, with direction fixed. UIP example substitutes an expected future rate but does not assert that forward equals expectation.
- PPP example compares the quote with an application-supplied price-level ratio, conditional on matching basket and price basis.
- An application-provided **ordered** exchange path can be multiplied, but un-ordered RDF edges never establish sequence. The output explicitly reports no executable arbitrage.

## Acceptance and limitations
`python -m pytest -q tests/domains/international_economics_finance/test_ief4_exchange_parity.py`
`python -m scripts.ief4_competency --strict`

Selected RDFS closure is an independent limited test oracle, **not** an OWL 2 DL reasoner. A full-repository import audit, SHACL verification and independent OWL 2 DL HermiT reasoning must pass on GitHub before the stage can be declared integrated. All examples are synthetic authored cases. Independent held-out paper-level reasoning remains untested.

## Follow-on work
IEF5: international finance exposures, funding, heterogeneous exchange risks and cross-border instruments. Keep currency convention and source distinction reusable, avoid copying OTC contract standards into domain-neutral vocabulary.
