# IEF2 acceptance specification: production, sourcing and trade structure

**Status:** bounded alpha candidate; this is ontology engineering, not populated KG or evidence of scientific truth.

## Sources and intellectual basis

- Robert C. Feenstra, *Advanced International Trade: Theory and Evidence*, 2nd edition, chapters 1-6, especially chapter 4 on intermediate inputs, trade in tasks and production fragmentation; competing trade models and the conditions limiting empirical conclusions are distinct.
- Krugman, Obstfeld and Melitz, *International Economics: Theory and Policy*, 12th edition, chapters 3-8, especially comparative advantage, factor endowments, production location and heterogeneous firms' sourcing choices.
- Obstfeld and Rogoff, *Foundations of International Macroeconomics*, chapters 1-6: formal model assumptions and international allocation, finance and production are kept distinct from empirically observed effects.
- Schmitt-Grohe, Uribe and Woodford, *International Macroeconomics*, chapters 3-6 and 8: conditional mechanisms, terms-of-trade effects, shocks, and financial integration.
- Jeff Madura, *International Financial Management*, 14th edition: separate enterprise finance, foreign-exchange exposure and international financial accounts from the production and trade mechanisms themselves.
- Reinhart and Rogoff, *This Time Is Different*: historical crisis comparisons should be treated as source-attributed evidence, not axioms linking any supply disruption to sovereign default.
- Jennifer Nagel, *Knowledge: A Very Short Introduction*; Peter Godfrey-Smith, *Theory and Reality*: record inferential scope, model assumptions, evidence and reasons for doubt, not universal truth.

The cited books support these distinctions and example problem families; the names and axioms in the TTL are the IEF2 authors' design decisions, *not* quotations or asserted theorems from the texts.

## Reuse over unseen problems

The ontology supplies minimal compositional primitives: a structure describes stages; a dependency describes a directional relation; a sourcing account relates to production stages and an IEF1 external-relation description; a comparison records the basis under which relatives are discussed; a mechanism assessment relates to explicit premises and conditional conclusions through IEF1. These can be reused for non-financial services, biomedical supply, digital systems and unfamiliar sectors. Reasoning must not infer an international border, exact comparative advantage, Pareto improvement, wage change, welfare gain, observed production or causality from nominal stage links.

No universal Ricardian, Heckscher-Ohlin, gravity, input-output, price-pass-through, or comparative-cost formula is inserted in the TBox. These belong in explicitly identified scientific models and scoped application rules if needed.

## Acceptance evidence

Run `python -m pytest -q tests/domains/international_economics_finance/test_ief1_international_relations.py tests/domains/international_economics_finance/test_ief2_trade_production.py` and `python -m scripts.ief2_competency --root . --strict`. Complete repository OWL 2 DL/HermiT import closure and live GitHub CI must be checked after manual upload. `pyshacl` CI checks warning shapes. No independent unseen-paper comprehension claim.

The files under `tests/fixtures/` are synthetic application-level *example ABoxes*, not authoritative ontology modules or real-world KG content.
