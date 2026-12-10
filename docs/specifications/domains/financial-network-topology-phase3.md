# EFFO Financial Networks — Phase 3: attributed topology and exposure semantics

Status: **alpha, opt-in; not release-certified**.

This increment adds an independent extension to Phase 2's canonical financial-network foundations without changing historical OWL byte locks, the Phase 2 ontology, or its consumer profile. It does not change the default ontology import closure.

## Semantics

- A `FinancialNetworkLayer` is a source-qualified channel and date within an existing network snapshot. It is not assumed to be the complete financial network. Its entries retain the Phase 2 debtor-to-creditor liability convention.
- A `FinancialNetworkExposureEstimate` may be `observed-reported`, `model-assumed`, `reconstructed` or `disputed`. These are epistemic descriptions, not truth certifications. Estimate direction refers to the debtor and creditor roles explicitly named by the record, and may not automatically describe a contagion pathway.
- A `FinancialNetworkTopologyMeasure` records a numerical metric with an explicit model, layer and convention. Directionality, weighting and the treatment of isolates must be stated. A metric does not establish causality or systemic fragility.
- A `FinancialNetworkNettingAssessment` records a gross-versus-net numerical scenario with an explicit netting-set identifier, unit, source and assumptions. It does not assert the legal enforceability of netting, nor may it be treated as executed settlement.

Phase 3 deliberately does not create a universal formula for network density, centrality, gross-to-net conversion, currency conversion, or cascade probability: these depend on graph type and modelling assumptions. Nor does it infer an actual payment, financial loss, solvency, legal claim or institutional truth.

## Validation

Select `constraints/domains/financial-networks/financial-network-topology.ttl` explicitly with pySHACL. The constraints check record completeness, layer membership, date alignment, endpoint membership, nonnegative estimates and gross/net values, and uncertainty bounds. These checks validate asserted data structure only.

Run the focused tests:

```bash
python -m pytest -q tests/test_domain_financial_network_topology_phase3.py
```

No existing profile or formal-reasoner acceptance result is superseded. Full release acceptance requires independent OWL profile review, complete CI, dependency closure inspection, adversarial coverage and formal reasoner checks.

## Bibliographic orientation

Newman (2010), *Networks: An Introduction*, provides general directed/weighted network terminology and metrics. Hurd (2016), *Contagion!*, and Gai (2013), *Systemic Risk*, motivate financial layers, asymmetry, contagion channels and the difference between topology and economically meaningful transmission. El Kaissi (2026), *Strategic Repayment and Latent Fragility in Financial Networks* and *Liquidity Commitments and Strategic Settlement in Financial Networks*, motivate distinguishing contractual obligation direction from liquidity, strategic settlement and model-specific transmission. These sources motivate the schema; this increment does not implement or verify their models.

## Next boundary

The next increment should formalise layer-specific model operators (gross settlement, clearing, strategic reserves, liquidity cascades) with explicit assumptions and numerical reference solvers; reconstructing bilateral exposures and graphons requires separate observational and epistemic profiles.
