# EFFO specialist-domain roadmap — Amendment v1.1.0

**Status:** committed scope amendment; subject to GitHub CI acceptance on the implementing commit.  
**Architecture:** EFFO Architecture Lock v1.0.0, retained without alteration.  
**Effective canonical registry:** `registry/governance/specialised-domain-roadmap-v1.1.json`.  
**Scope lock:** `docs/validation/specialised-domain-roadmap-lock-v1.1.json`.

## Ratification and historical continuity

This version preserves all fourteen domain identities and priorities from
`registry/governance/locked-specialised-domain-roadmap.json` and adds five
workstreams numbered 15–19. It also expressly broadens the coverage of
**asset pricing / portfolio theory** to include **investments**, and of
**insurance / pensions** to include **actuarial finance**. The original
fourteen-domain registry and Architecture Lock v1.0.0 stay immutable as
historical publication records; this amendment is the effective current scope.

The roadmap **commits development coverage**, not one OWL module per row, not
specific implementation dates, and not a closed enumeration of permissible
models or financial products. A workstream can incorporate many modules, or
reuse existing foundation terms; status updates are permitted without
replacing the scope lock. Newly conceived areas require a new governance
amendment, not informal edits to an earlier record.

## Effective nineteen workstreams

| Priority | Specialised workstream | Disposition |
|---:|---|---|
| 1 | Accounting and financial reporting | Retained from v1.0 |
| 2 | Corporate finance | Retained from v1.0 |
| 3 | Banking and financial intermediation | Retained from v1.0 |
| 4 | Financial instruments and markets | Retained from v1.0 |
| 5 | Fixed income and credit | Retained from v1.0 |
| 6 | Derivatives | Retained from v1.0 |
| 7 | Asset pricing, investments and portfolio theory | Expanded in v1.1 |
| 8 | Risk management | Retained from v1.0 |
| 9 | Market microstructure | Retained from v1.0 |
| 10 | Financial institutions and regulation | Retained from v1.0 |
| 11 | Insurance, pensions and actuarial finance | Expanded in v1.1 |
| 12 | Payments and financial infrastructure | Retained from v1.0 |
| 13 | International finance | Retained from v1.0 |
| 14 | Public economics and fiscal policy | Retained from v1.0 |
| 15 | Behavioural finance | New in v1.1 |
| 16 | Econometrics | New in v1.1 |
| 17 | Financial mathematics | New in v1.1 |
| 18 | Financial networks | New in v1.1 |
| 19 | Machine learning for economics and finance | New in v1.1 |

## Treatment of supplied subject folders

The folder names were provided as *reference-library subject categories*, not
as evidence that any particular textbook or standard was reviewed. The
registry records each route. `CFA` and `core_finance` are cross-domain reference
collections; `economics` is an umbrella reference collection, not a duplicate
OWL workstream. `financial_regulation` and `financial_risk` map to existing
workstreams, while `investments` and `actuarial finance` expand domains 7 and
11 respectively. The remaining new subjects become workstreams 15–19.

British spelling is used in the public roadmap (**behavioural finance**);
the library folder `behavioral_finance` retains its original spelling.

## Architectural conditions and admission process

1. **Ontology is not a KG.** Generic economic and financial concepts belong in
   EFFO; individual papers, model parameters, transactions, firm accounts and
   datasets ordinarily belong in records or reference datasets using EFFO.
2. **Model openness.** Any economic/financial model can be modified or
   introduced, including a model without an established family. Never impose
   textbook-specific requirements in generic domain SHACL.
3. **No automatic theorem inheritance.** Changed assumptions require fresh
   assessment of conclusions; authentic attribution is not evidence of truth.
4. **Source-led implementation.** Obtain relevant primary academic sources
   before developing each specialised domain; review official standards where
   applicable and distinguish them from economic theory.
5. **Interoperability, not duplication.** Evaluate existing EFFO vocabulary and
   FIBO or applicable reporting/regulatory standards before introducing new
   terms. Keep mapping modules opt-in until verified.
6. **Compatibility and tests.** Preserve previous OWL hashes and profile locks;
   test cross-domain semantics, SHACL positive and adversarial cases, OWL/HermiT,
   and unified evidence on the same commit.

## Machine-verifiable governance

```bash
python -m scripts.check_specialised_domain_roadmap --check --json
python -m pytest -q tests/test_specialised_domain_roadmap_v1_1.py
python -m scripts.check_architecture_baseline --check --json
```

The checker ensures exactly nineteen unique workstream IDs with priorities
1–19, preservation of the original fourteen identities and order, the five
approved additions, and the two explicit scope expansions. It verifies all
15 folder routes without declaring the three broad reference collections new
domains. It also confirms that the v1.0.0 architecture lock file has not been
rewritten. Progress statuses and unrelated descriptive wording remain editable.

**Acceptance boundary:** passing local checks establishes consistency of this
amendment; the GitHub Python/SHACL, OWL/HermiT and unified-evidence jobs provide
release acceptance. This version does not claim the new domains have been
implemented or that the user's books have yet been inspected.
