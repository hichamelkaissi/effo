# EFFO — Economic & Financial Foundational Ontology

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml/badge.svg" alt="Foundation validation" /></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml/badge.svg" alt="OWL profile validation" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-0B315C.svg" alt="MIT licence" /></a>
  <img src="https://img.shields.io/badge/Status-Alpha-247F83.svg" alt="Alpha development" />
</p>

**EFFO** is a modular **OWL 2 DL ontology for economics and finance**. Use it to build context-aware knowledge graphs and apply symbolic reasoning to established theories, new research and competing explanations.

- **Model economic and financial systems.** Reuse shared concepts for agents, institutions, transactions, rights, value and measurements across specialist domains.
- **Keep claims traceable.** Record who claimed what, which versioned source it came from, and the evidence, assumptions, models and objections that bear on it.
- **Reason across contexts.** Make the conditions for transferring a result explicit. Represent conditional inferences, alternative explanations and unknowns under open-world semantics.
- **Publish and query qualified assertions.** Preserve attribution and scope in knowledge-graph exports. Use shared predicates to query across domains.

```mermaid
flowchart TB
    F["Foundations"] --> C["Economic and financial core"]
    F --> E["Epistemic semantics"]
    C --> D["Specialist domains"]
    S["Papers, disclosures and observations"] --> A["Attributed claims"]
    A --> G["Context-aware knowledge graph"]
    D --> G
    E --> G
    G --> Q["OWL reasoning, SHACL and queries"]
```

## Choose what to load

| For | Start with |
| --- | --- |
| Shared foundations | [EFFO entry point](ontology/effo.ttl) and [economic and financial core](ontology/core/economic-financial-core.ttl) |
| A specialist vocabulary | [Domain modules](ontology/domains/) for economic theory, banking, accounting, markets, networks, risk, regulation and more |
| New evidence records | [Combined evidence authoring profile](ontology/profiles/effo-evidence-authoring.ttl) |
| Evidence, assumptions and transfer | [Integrated epistemic profile](ontology/profiles/effo-integrated-epistemic.ttl) |
| Cross-domain queries | [Shared knowledge-graph query profile](ontology/profiles/effo-shared-knowledge-graph-queries.ttl) |
| Instance data validation | [SHACL shapes and review profiles](constraints/) |

The shared query profile groups reviewed roles for scope, propositions, documentary sources, subject matter, evidence, model specifications and assessment methods. For new records, use a shared predicate where it fits and assert the required domain types explicitly. Use the specialised path wherever its shape requires it. Validate asserted data before materialising shared query links.

For new evidence records, use `hasEvidence` with the assessment type, evidence type and standard assessment fields. The combined profile loads the [actuarial](ontology/profiles/effo-actuarial-finance-and-insurance-authoring.ttl) and [institutional economics and economic history](ontology/profiles/effo-institutional-economics-and-economic-history-authoring.ttl) authoring profiles. Existing OWL imports and the shared query profile support the original predicates. The [property retirement registry](registry/governance/property-retirements.json) gives the exact types and compatibility paths.

## Run the checks

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
python -m scripts.inspect_ontology_modules
python -m pytest tests -q --strict-config --strict-markers -o xfail_strict=true
```

CI uses Python 3.12. [Foundation validation](.github/workflows/validation.yml) runs import, entailment and SHACL contracts, including cases that check what the ontology must leave undecided. [OWL profile validation](.github/workflows/owl-profile-validation.yml) uses OWL API and HermiT to check OWL 2 DL conformance, consistency and named-class satisfiability across isolated import closures.

- **Reuse.** [Examples](validation/examples/), [alignments](mappings/) and [machine-readable registries](registry/).
- **Package.** [Module inspector](scripts/inspect_ontology_modules.py) and [alpha candidate packager](scripts/build_alpha_candidate.py).
- **Migrate.** [Legacy Turtle migration](scripts/ontology_consolidation_v1.py) and its [mapping registry](registry/governance/ontology-consolidation-v1.json).

EFFO is in active alpha development and is released under the [MIT licence](LICENSE).
