# EFFO repository-wide ontology coherence repair

This repair is limited to **confirmed** cross-module OWL/RDFS property-IRI collisions and preventative governance. It does not merge classes because their labels resemble one another, weaken existing class restrictions, or alter the core rights, mechanisms and financial risk vocabulary.

## Semantic repair

| Existing core property (unchanged) | Former conflicting use | Scoped replacement |
| --- | --- | --- |
| `e:mechanismContext` — `EconomicMechanismRecord` | market mechanism specification | `e:marketMechanismContext` |
| `e:riskOutcome` — `FinancialRiskEstimate` | general risk-situation specification | `e:riskSituationOutcome` |
| `e:riskHorizon` — `FinancialRiskEstimate` | general risk-situation specification | `e:riskSituationHorizon` |

RDF(S) interprets multiple domain declarations on one property as a conjunction, not as a choice. The original cross-module re-declarations therefore wrongly classified a market mechanism as an economic mechanism record, and an ordinary risk situation as a financial risk estimate. Distinct properties retain narrow, positive RDFS typing while preventing these false inferences. We intentionally introduce **no** `owl:equivalentProperty` or `rdfs:subPropertyOf` link across these pairs.

### Data migration

Only when the subject describes a `MarketMechanismSpecification`, change `e:mechanismContext` to `e:marketMechanismContext`. Retain `e:mechanismContext` for `EconomicMechanismRecord` and its specialisations, including `PricingMechanismRecord`.

Only when the subject describes a `RiskSituationSpecification`, change `e:riskOutcome` and `e:riskHorizon` to `e:riskSituationOutcome` and `e:riskSituationHorizon`. Retain the original IRIs for `FinancialRiskEstimate` data.

Do not apply a blind global find-and-replace: some market microstructure examples use *both* mechanism senses. Existing published data may require a controlled migration; the old IRIs cannot be made OWL-equivalent to the replacements without reviving the original error.

## Preventative validation

Run `python -m scripts.check_ontology_coherence --check --json` for full-repository duplicate OWL declarations, illegal object/datatype dual declaration and shared-label review. The corresponding pytest regressions verify positive domain/range typing and absence of accidental cross-domain type inference on the six explicitly repaired properties.

Shared labels and legitimate transitive import redundancy are **review findings**, not unconditional reasons to merge or delete concepts. Full compositional OWL 2 DL acceptance and external, unseen-paper scientific validation require additional independent evaluation.

The W3ID publication namespace is intentionally unchanged pending the coordinated EFFO release update.
