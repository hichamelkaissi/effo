# IEF1 — Contextual international economic relations (alpha)

**Snapshot reviewed:** `hichamelkaissi/effo` main, commit `57dad41fc39d500a8f4227e527e04fc6b26f4618` (13 December 2026). **Delivery:** additive ontology + optional SHACL review + synthetic KG fixtures + bounded inference/negative competency tests + G5 cross-domain pattern matching. No existing ontology or README is overwritten.

## Why this module exists

International economic questions combine boundaries, residence, goods/services/financial flows, positions, model-based mechanisms, measurement practices and conflicting sources. EFFO already models entities, agents, claims, models, temporal contexts, measurements, economic activities, accounting and monetary arrangements; the missing first-stage bridge is the **external relation as a qualified description**, rather than a universal theory of trade, parity or foreign-exchange behaviour.

**Principle:** "Once you see the way broadly, you can see it in all things" means generality through reusable structure. Reusing a relation in a new domain does not warrant treating that domain as identical to another. It also does not mean that every paper agrees with a particular economic model.

## Architectural commitments

- **Ontology is not a knowledge graph.** All user data remains in separate application graphs. The included Turtle fixture is *synthetic and hypothetical*; it is not imported by the ontology.
- **Descriptions are not occurrences.** An international trade-flow *description* is an `InformationContent`, not a delivered shipment, a banking transfer or a true trade statistic.
- **Cross-area status is contextual.** Two area identifiers do not prove separate residence, differing jurisdictions, imports or exports. `CrossAreaClassificationRecord` captures the relevant criterion and attribution. A region may be geographical, economic, statistical, legal, or otherwise defined.
- **Source does not entail endorsement.** A source, assumption and conditional conclusion stay separate. No `owl:sameAs`, `owl:equivalentClass`, unconditional causal, parity or equality axioms are introduced.
- **OWL reasoning and operational checks are different.** The ontology contains safe subclass/subproperty entailments. The optional SHACL warning shapes review record completeness. The Python runner checks an **RDFS lower bound**, not HermiT or independent scientific generalisation.
- **Open-world modularity.** No `owl:allValuesFrom`, compulsory full residence partition, universal two-country assumption, global amount equality or named country individual is added.

## Scoped conceptual vocabulary

| Category | New classes | Purpose |
| --- | --- | --- |
| General | `InternationalEconomicRelationDescription`, `CrossAreaClassificationRecord` | Versioned contextual relation and classification |
| Flows | `ExternalFlowDescription`, `InternationalTradeFlowDescription`, `InternationalFinancialFlowDescription` | Composable descriptions, not executed events |
| Stocks | `ExternalPositionDescription` | Date-qualified external position, not flow |
| Comparisons | `InternationalRelativeComparisonDescription` | Comparable quantities under declared bases, no parity assumption |
| Mechanisms | `InternationalMechanismDescription` | Explicit model premises/conclusions, not causal certification |
| Accounting | `ExternalAccountingDescription` | Edition- and convention-dependent external accounts |

Reusable typed edges include `externalRelationArea`, its subproperties `referenceArea`/`counterpartArea`, `describedFlowParticipant` with origin/destination subproperties, explicit model, source, context, proposition, accounting basis and reference-time links. These edges support extensible KG integration without conflating area, agent, residence, source or model.

## Source-grounded design rationale (not axioms reproduced from books)

The books inform **competency questions and distinctions**, not universal assertions:

1. **Krugman, Obstfeld & Melitz, _International Economics: Theory and Policy_, 12th ed.**, chapters 3–8 and 13–20: multiple models of trade, national accounts, exchange rates, international interdependence. These are examples of distinct assumptions and contexts.
2. **Feenstra, _Advanced International Trade: Theory and Evidence_, 2nd ed.**, chapters 1–6: differences between Ricardian, factor-proportions, intermediate-input, gravity and heterogeneous-firm explanations; do not identify models as equivalent.
3. **Schmitt-Grohé, Uribe & Woodford, _International Macroeconomics_**, 4 May 2016 manuscript, chapters 1–4, 8–10, 12–13: balance-of-payments conventions, stock-flow valuation, current-account models, exchange-rate, debt and crisis problems; a book-specific accounting sign convention is not an unconditional OWL fact.
4. **Obstfeld & Rogoff, _Foundations of International Macroeconomics_**, 1996, chapter 1 and the contents outline on pp. vii–xi: intertemporal trade, external assets, uncertainty and international finance under explicit model assumptions. The supplied upload is a partial scan; broad later-chapter claims must not be presented as having been fully inspected.
5. **Madura, _International Financial Management_, 14th ed.**, chapters 2–12 and 19–21: firms' currency exposure, flows, hedging, financial markets and multinational funding. Institutional practices require source- and time-qualification.
6. **Reinhart & Rogoff, _This Time Is Different_**, 2009/2011 edition supplied: comparative historical crises motivate source-version, time and methodological distinctions; observed historical regularities are not universal causal laws.
7. **Nagel, _Knowledge: A Very Short Introduction_**, and **Godfrey-Smith, _Theory and Reality_, 2nd ed.**: contested epistemic warrant, model-relative claims, scientific evidence and rival explanations justify the ontology's conservative commitment to explicit qualification.

## IEF1 competency contract

1. Given a hypothetical `InternationalTradeFlowDescription`, infer `ExternalFlowDescription` and `InformationContent`, **not** a completed economic occurrence.
2. Given explicitly oriented `describedFlowOrigin`/`describedFlowDestination`, infer `describedFlowParticipant`, **not** their inverses or seller/buyer roles.
3. Given `referenceArea` and `counterpartArea`, infer both as `externalRelationArea`, **not** `owl:differentFrom`, sovereign status or proof of an international border.
4. Given a model's premise and conditional conclusion, infer they are `externalRelationProposition` objects, **not** model-adopted premises or established scientific results.
5. Preserve external position vs flow, and accounting basis vs identity. Do not infer numerical balances or current account equality without applicable conventions and solver/checks.
6. Apply generic `ExternalFlowDescription` to a synthetic health-logistics case without misclassifying it as international trade or a financial instrument. An additional explicitly *proposed* G5 rule must match both a trade-origin/destination pattern and a healthcare-origin/destination pattern; removing one premise blocks the relevant candidate. No new real-world relationship is asserted.
7. If a classification record lacks its relation or boundary criterion, emit **optional SHACL warnings**, not OWL inconsistency or automatic data repair.

## Tests, imports, nonclaims

```bash
python -m pytest -q tests/domains/international_economics_finance/test_ief1_international_relations.py
python -m scripts.ief1_competency --root . --strict --output validation-results/ief1-rdfs.json
python -m scripts.inspect_ontology_modules --select https://w3id.org/effo/ontology/domains/international-economics-finance/international-relations-foundations
```

The CI workflow also runs G5 regressions, pySHACL and the existing offline import inspector. No new inference engine was introduced and the G0–G10 scientific generalisation result stays **unassessed**. Before promoting IEF1 from alpha, run the actual OWL 2 DL/HermiT import closure and ontology-wide consistency/satisfiability checks; independently selected papers require independent annotations, with both successful and rejected transfers documented.

## Next IEF stages — provisional, not textbook chapter mirroring

- **IEF2:** cross-area goods, services, input and task flows; comparative-model and source-aware trade arguments.
- **IEF3:** external accounts, international positions and price/valuation changes under explicitly versioned statistical frameworks.
- **IEF4:** currencies, exchange rates, arbitrage and parity propositions conditional on contracts, costs, risk and assumptions.
- **IEF5:** international capital markets, multinational claims, contracts, exposures, hedging and external funding.
- **IEF6:** cross-border transmission, sovereign/crisis mechanisms, policies and interdisciplinary counterexamples; integrative adversarial validation.

These are scheduling labels, not promises to add narrow classes or force one model on all problems.
