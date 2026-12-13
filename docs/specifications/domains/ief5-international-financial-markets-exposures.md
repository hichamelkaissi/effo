# IEF5 -- International financial markets, capital flows and exposures

## Scope and ontology engineering decision

This is an **optional ontology module**, not a populated knowledge graph. It extends IEF1--IEF4 through a single import of IEF4. It does **not** replace EFFO's financial-network, risk-management, financial-instruments, debt, accounting or measurement semantics. In particular, links to financial-network entries or risk specifications are application-level correspondences, not global `owl:equivalentClass`, `owl:sameAs`, or universal causal axioms.

Ten open-world information-content classes cover funding, capital movements, market participation, exposures, possible currency mismatch, qualified directed links, partial network views and capital mobility assessments, with generic scoped view/link parent classes reusable outside finance. Currency denomination alone does not prove mismatch, financial flows do not establish unrestricted capital mobility, and directed funding edges do not establish stress or contagion direction.

## Grounding

- Madura, *International Financial Management* (uploaded 2020 edition), chapters 2--3, 10--12, 16--20: international fund flows, markets, currency exposure, multinational financing and country risk; these are distinct concepts, not one universal financial mechanism.
- Schmitt-Grohe, Uribe and Woodford, *International Macroeconomics* (uploaded 2016 text), chapters 3, 6, 8, 12: external financing, capital controls, integration, risk premia and debt, often under explicit assumptions. A model's welfare or parity conclusion is not automatically an empirical fact.
- Krugman, Obstfeld and Melitz, *International Economics: Theory and Policy* (uploaded 12th edition), financial globalisation and international capital markets: conditional implications and the potential for crises.
- Nagel, *Knowledge: A Very Short Introduction*, and Godfrey-Smith, *Theory and Reality*: preserve attribution, assumptions, evidence quality, disagreement and defeaters.

## Competency questions and negative controls

1. Can an attributed funding arrangement identify provider, recipient and a related described financial flow, without asserting an actual loan or payment?
2. Does an international financial movement remain a flow description rather than an external asset stock?
3. Can a currency-sensitive exposure be linked to an assessment without deriving an actual loss or a mismatch automatically?
4. Can a network view retain separately attributed directed links and provenance without becoming a complete or verified liability network?
5. Does an explicitly scoped two-link structural pattern produce a *candidate* in both financial and nonfinancial fixture graphs, never a world fact?
6. Do missing, multiple, reversed or context-mismatched links block that candidate?
7. Are mobility or causal contagion conclusions *not* inferred from mere funding, exposure or link existence?

## Diagnostic contract

`python -m scripts.ief5_competency --strict` checks local ontology/RDFS consequences and produces reified JSON candidate paths. They are NOT asserted in the RDF graph. No open-world negation is inferred from the absence of facts. This small diagnostic performs no scientific source extraction, real-market fact-checking, measure calculation, causal reasoning or independent OWL 2 DL inference. Additional deliberate cross-domain bridges and their epistemic warrants should be handled by G4/G5/G9, not global class axioms.

## Validation boundary

The local test cases are authored synthetic scenarios and are not independent unseen-paper generalisation evidence. PySHACL and full offline HermiT import-closure consistency must be checked in the real repository CI before promotion. Soft SHACL warnings do not mean an incomplete source is logically inconsistent.
