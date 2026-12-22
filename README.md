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

## Ontology at a glance

| Active authoring vocabulary | Count |
| --- | ---: |
| Named classes | 1,905 |
| Object properties (relationships between entities) | 493 |
| Datatype properties (attributes with literal values) | 251 |

These counts cover the [complete authoring ontology](ontology/effo-general-consolidation.ttl) and its imports.

## Get started

Clone the repository and install the dependencies with Python 3.12:

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python -m pip install -r requirements-dev.txt
```

The [shared predicates](ontology/shared-authoring-predicates.ttl) and [migration registry](registry/general-consolidation/release.json) support authoring and migration.

| For | Start with |
| --- | --- |
| All authoring modules | [Consolidated EFFO ontology](ontology/effo-general-consolidation.ttl) |
| A specialist vocabulary | [Domain modules](ontology/domains/) |
| Qualified relation records | [Authoring SHACL shapes](constraints/general-consolidation/qualified-relations.ttl) |
| Pre-consolidation graphs | [Original ontology and validation contracts](https://github.com/hichamelkaissi/effo/tree/110ea9ee9dc358f4f16d9a161ce4d3112885b522) |

Export the complete import closure as one Turtle file:

```bash
python -m scripts.effo_migrate schema effo.ttl
```

For an older graph, list the available historical scopes, choose an ontology IRI, and migrate the graph. The TriG output includes the metadata needed to restore it:

```bash
python -m scripts.effo_migrate scopes
python -m scripts.effo_migrate migrate original.ttl authoring.trig --scope LEGACY_ONTOLOGY_IRI
python -m scripts.effo_migrate restore authoring.trig restored.ttl
```

Replace `LEGACY_ONTOLOGY_IRI` with a scope returned by the command. The migration applies declared general relations where that historical import scope licenses them. Proposed relations can be enabled individually with `--accept-proposed`. The migrator checks the subject and value types and keeps exact roles in qualified records when a direct projection would lose them. Keep the migration metadata graph to restore the original triples.

### Generalise while retaining specialist concepts

Shared parent classes support queries across subjects while specialist types retain context. For example, an instance of `FinancialNetworkStrategicBankParameters` is also a `ModelParameterSpecification`. A query over the parent can include Ramsey and Solow parameters alongside bank parameters when subclass inference is enabled.

### Migrating context-transfer assessments

Author a context-transfer assessment with `ContextTransferAssessment` and, when supported by the source, the appropriate domain assessment type. Multiple domains can apply to the same assessment. Add source settings, target settings and bridge premises only when the evidence supplies them. An assessment alone entails no successful transfer.

The five retired wrappers cover information economics, law and economics, political economy, spatial economics and systemic risk.

Run `python -m scripts.effo_migrate generalise input.trig output.trig` on an existing authoring dataset. For a dataset migrated by PR #37 with its intact ledger, this first recovers its pre-PR assertions, then applies the five replacements within their original graphs. Keep both metadata graphs for reversal. `restore-generalisation` recovers the pre-pruning authoring assertions. For data authored directly in the [528-class vocabulary](https://github.com/hichamelkaissi/effo/tree/de1551c9843309c4e945dd29aac6ba52d54b282d), keep that schema available and review any new classifications against the source. The ledger can recover only assertions recorded during migration.

## Run the checks

```bash
python -m scripts.inspect_ontology_modules
python -m pytest tests -q --strict-config --strict-markers -o xfail_strict=true
```

CI uses Python 3.12. Foundation validation exercises the active migrations and SHACL shapes and runs the original competency suite on the pinned compatibility release. The OWL profile workflow checks OWL 2 DL conformance, consistency and named-class satisfiability across both vocabularies.

Use `python -m scripts.check_ontology_coherence --check --json` to inspect the active object property count and duplicate declarations.

EFFO is in active alpha development and is released under the [MIT licence](LICENSE).
