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

**EFFO** is a modular **OWL 2 DL ontology for economics and finance**. It connects economic and financial concepts with the models, claims, evidence and assumptions through which we understand them. Its purpose is to support knowledge graphs and reasoning across established theories, new research and unfamiliar questions.

EFFO treats knowledge as something that can be traced, questioned and interpreted in context. A graph can preserve who made a claim, what it concerns, what supports or challenges it, and the conditions under which a conclusion is considered. Competing explanations and unresolved questions remain available for investigation.

## Connected knowledge and reasoning

![EFFO connects sources and specialist concepts to claims, models, evidence and cross-domain reasoning.](assets/effo-knowledge-diagram.svg)

EFFO connects specialist vocabularies across economics and finance. A graph can link an instrument, institution or transaction to observations and theories about it, while distinguishing the subject from a source's claims.

**Reason across domains.** A financial-network paper and a growth-model paper can each describe parameters using specialist classes. Their shared parent, `ModelParameterSpecification`, supports a query across both domains without losing the model-specific type.

**Examine the grounds for a conclusion.** A rule application can link a model, its premises and their assessments to a proposed conclusion. An explicitly rejected premise and an unresolved premise remain distinct. This supports reasoning about where a result may apply, including in a new context.

EFFO also provides a foundation for language-model agents that extract claims, build knowledge graphs and use symbolic reasoning. Controlled tests exercise the ontology. Measuring the effect on LLM extraction and reasoning is a separate evaluation.

### Epistemic gate

A caller proposes a use, proposition, scope and record. The [gate](scripts/epistemic_gate.py) checks them against a current, independently reviewed Turtle snapshot. Supply the snapshot separately from the agent's proposal. For example:

```bash
python -m scripts.epistemic_gate reviewed.ttl attribution urn:claim:1 urn:source:v1 urn:assertion:1
```

For `attribution`, scope identifies the source version. For `model` and `empirical-cause`, it identifies the evaluation context. The JSON decision names its grounds and limitations. Release code must honour the decision and carry the attribution, conditions or review qualifications into the answer. A model review checks explicitly registered scoped-rule premises. A causal review requires its warrants to be explicitly typed as both `GuardianInferenceWarrant` and `CausalIdentificationArgument`. Missing grounds leave a use unresolved. A rejected premise blocks the specific application. Human review establishes graph accuracy and the correspondence between a source passage and its structured proposition.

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

To migrate an older graph, choose a historical scope. The TriG output includes restoration metadata:

```bash
python -m scripts.effo_migrate scopes
python -m scripts.effo_migrate migrate original.ttl authoring.trig --scope LEGACY_ONTOLOGY_IRI
python -m scripts.effo_migrate restore authoring.trig restored.ttl
```

Replace `LEGACY_ONTOLOGY_IRI` with a scope returned by the command. The migrator checks types, applies licensed relations and preserves roles. Use `--accept-proposed` for reviewed mappings. Keep the metadata graphs to restore original triples.

### Context-transfer migration

Use `ContextTransferAssessment` with supported domain assessment types. Record source and target contexts and bridge premises where supplied. An assessment does not establish that a result transfers.

Run `python -m scripts.effo_migrate generalise input.trig output.trig` to migrate earlier authoring data. With an intact PR #37 ledger, it first restores pre-PR assertions. Keep both metadata graphs for `restore-generalisation`. Records authored directly with the [528-class vocabulary](https://github.com/hichamelkaissi/effo/tree/de1551c9843309c4e945dd29aac6ba52d54b282d) need source-informed review. Ledgers recover only recorded assertions.

## Run the checks

```bash
python -m scripts.inspect_ontology_modules
python -m pytest tests -q --strict-config --strict-markers -o xfail_strict=true
```

Foundation validation checks migrations, SHACL and the original competency suite. The OWL profile workflow checks OWL 2 DL conformance, consistency and named-class satisfiability across both vocabularies.

Check the property count and duplicate declarations with `python -m scripts.check_ontology_coherence --check --json`.

EFFO version 1.0.0 is released under the [MIT licence](LICENSE).
