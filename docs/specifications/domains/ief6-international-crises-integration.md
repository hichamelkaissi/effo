# IEF6 — International crises, contingent transmission and interdisciplinary integration

## Status and scope

This is an **optional OWL ontology module**, not a crisis dataset, knowledge graph or automatic crisis predictor. It imports IEF5 (which imports earlier IEF modules). It reuses IEF5's generic scoped network views rather than declaring universal causal links, plus EFFO's already existing propositions, models, provenance and contexts. The relation to existing risk and financial network modules is by **optional application-level correspondence**; no globally asserted equivalence and no forced new import closure.

Eight new open-world description classes represent disturbances, adjustments, hypotheses, crisis assessments, interventions, possible policy effects and cross-domain scenarios. New object properties express context, source, model, hypothetical outcomes, assumptions, selected partial views and links to existing risk/exposure vocabularies. All named individuals are confined to synthetic test fixtures.

## Philosophical commitment

A source *reports* a crisis; it does not thereby prove it occurred. A formal model *implies* a conditional outcome under adopted assumptions; that does not prove the mechanism adequately describes any observed economy. Observational disagreement, alternative measurement and defeaters remain possible. These follow Nagel, *Knowledge: A Very Short Introduction*, and Godfrey-Smith, *Theory and Reality*. There are no global axioms stating that an observed exposure causes default, that every withdrawal causes a sudden stop, or that any policy necessarily mitigates risk.

## Reference grounding from uploaded books

- Schmitt-Grohé, Uribe and Woodford, *International Macroeconomics* (user-uploaded 2016 text), chapters 10–12: the Argentine sudden-stop episode, a *model* of real-exchange-rate adjustment with stated assumptions, wage rigidities and external debt; these must not be collapsed into a universal causal law. Chapters 3 and 6 distinguish capital-control outcomes by model and welfare criterion.
- Madura, *International Financial Management* (user-uploaded 2020 edition), chapters 10–12 and 16–20: transaction and economic exposures, country risk, multinational financing and financial policies are distinguishable from their measured consequences.
- Krugman, Obstfeld and Melitz, *International Economics: Theory and Policy* (user-uploaded 12th edition): international capital markets, financial-globalisation mechanisms and the importance of institutional and exchange-rate assumptions.
- Reinhart and Rogoff, *This Time Is Different*: crisis typologies and comparative historical empirical studies can inform competing claims but are not ontologically exhaustive or automatic proof of a future crisis.

## Competency questions

1. Can an external funding disturbance, the affected entity, a hypothetical transmission mechanism, and a proposed intervention be separately represented, with explicit model/context/source?
2. Can the same **two-link structure** be recognised in finance and an unfamiliar healthcare-supply setting without classifying the latter as a financial crisis?
3. Does the presence of a reported risk, external exposure, funding arrangement or graph path avoid claiming any realised loss, contagion, default or crisis?
4. Do missing, reversed or ambiguous link directions and context/view mismatches block structural candidates rather than supply invented edges or bridge unrelated contexts?
5. Can competing interventions and counterfactual policy assessments be recorded without asserting either has been enacted or effective?
6. Are hypothetical conclusions traceable to the selected model and context and left as candidates pending explicit reviewed inferential warrants and independent scientific evidence?

## Test contract

`python -m scripts.ief6_competency --strict` tests a limited local RDFS lower bound and the same read-only IEF5 `two_step_candidates` engine. Every result is a **conditional candidate path**, not an OWL triple or fact. Scenario/view/context/model alignment is required; ambiguity fails closed. No transitive causality, absence-as-falsity or truth promotion. Soft SHACL warnings signal incomplete metadata, not OWL inconsistency. `tests/domains/international_economics_finance/test_ief6_crises_integration.py` includes positive, negative, ablation and cross-domain authored tests.

## Acceptance and limitations

The GitHub workflow runs IEF1–IEF6 tests and local inventory, the IEF6 competency gate, and pySHACL advisory checks. A full independent OWL 2 DL reasoner run and externally selected, unseen-paper formalisation and scientific review remain necessary before claiming independent generalisation. Passing a generated healthcare case demonstrates **formal pattern reuse**, not autonomous understanding or validity of an analogy in the real world.
