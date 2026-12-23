# EFFO — Economic & Financial Foundational Ontology

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml/badge.svg" alt="Foundation validation" /></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml/badge.svg" alt="OWL profile validation" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-0B315C.svg" alt="MIT licence" /></a>
  <img src="https://img.shields.io/badge/Version-1.0.0-247F83.svg" alt="Version 1.0.0" />
</p>

**EFFO** is a modular **OWL 2 DL ontology for economics and finance**. It provides shared concepts for building knowledge graphs that connect economic and financial subjects with the claims, models, evidence and assumptions used to understand them.

A source can accurately report a finding while leaving its causal explanation open. EFFO gives the claim, its source and the assessment of its grounds distinct identities, so a graph can retain competing explanations and unanswered questions.

## From evidence to reasoned knowledge

```mermaid
flowchart TB
    S["Papers, disclosures and observations"] --> A["Attributed claims"]
    E["Economic and financial concepts"] --> A
    A --> R["Model or inference application"]
    M["Models and assumptions"] --> R
    V["Evidence and challenges"] --> R
    R --> C["Contextual assessment"]
    C --> Q["Knowledge graph and cross-domain queries"]
    C --> U["Unresolved or conditional conclusions"]
```

The diagram shows a possible workflow. EFFO represents the economic subject and the grounds for a claim. An application can combine those records with OWL reasoning and SHACL validation to examine what follows under stated conditions.

For example, a financial-network paper and a growth-model paper can each specify parameters using their specialist classes. Their common parent, `ModelParameterSpecification`, supports a query across both domains. A proposition's source, assumptions and assessment remain available to inspect.

EFFO is designed to help language-model agents construct and use such graphs. Controlled ontology and validation tests exercise the representation. The effect on LLM extraction and reasoning remains a separate evaluation.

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

The [migration registry](registry/general-consolidation/release.json) records the property mappings.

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

Replace `LEGACY_ONTOLOGY_IRI` with a scope returned by the command. The migrator checks endpoint types, applies relations licensed by that scope and preserves exact roles in qualified records when needed. Proposed relations can be enabled with `--accept-proposed`. Keep the metadata graphs to restore original triples.

### Context-transfer migration

Author transfer assessments with `ContextTransferAssessment` and any supported domain assessment types. Record source and target contexts and bridge premises when supplied. An assessment does not establish that a result transfers.

To migrate earlier authoring data, run `python -m scripts.effo_migrate generalise input.trig output.trig`. With an intact PR #37 ledger, this restores pre-PR assertions before applying the five context-transfer replacements. Keep both metadata graphs. `restore-generalisation` recovers pre-pruning authoring assertions. For records authored directly under the [528-class vocabulary](https://github.com/hichamelkaissi/effo/tree/de1551c9843309c4e945dd29aac6ba52d54b282d), retain that schema and review new classifications against their sources. The ledger restores only recorded assertions.

## Run the checks

```bash
python -m scripts.inspect_ontology_modules
python -m pytest tests -q --strict-config --strict-markers -o xfail_strict=true
```

Foundation validation checks migrations, SHACL and the original competency suite. The OWL profile workflow checks OWL 2 DL conformance, consistency and named-class satisfiability across both vocabularies.

Use `python -m scripts.check_ontology_coherence --check --json` to inspect the active object property count and duplicate declarations.

EFFO version 1.0.0 is released under the [MIT licence](LICENSE).
