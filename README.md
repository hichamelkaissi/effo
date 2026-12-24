# EFFO — Economic & Financial Foundational Ontology

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml/badge.svg" alt="Foundation validation" /></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml/badge.svg" alt="OWL profile validation" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-0B315C.svg" alt="MIT licence" /></a>
  <a href="https://github.com/hichamelkaissi/effo/releases/tag/v1.1.0"><img src="https://img.shields.io/badge/Version-1.1.0-247F83.svg" alt="EFFO 1.1.0 release" /></a>
  <a href="https://arxiv.org/abs/2612.39004"><img src="https://img.shields.io/badge/arXiv-2612.39004-b31b1b.svg" alt="arXiv companion paper" /></a>
</p>

**EFFO** is a modular **OWL 2 DL ontology for economics and finance**. It connects economic and financial concepts with the models, claims, evidence and assumptions through which we understand them. Its purpose is to support knowledge graphs and reasoning across established theories, new research and unfamiliar questions.

EFFO treats knowledge as something that can be traced, questioned and interpreted in context. A graph can preserve who made a claim, what it concerns, what supports or challenges it, and the conditions under which a conclusion is considered. Competing explanations and unresolved questions remain available for investigation.

## Companion paper

**The Economic & Financial Foundational Ontology: From Economic Claims to Warranted Conclusions**

Hicham El Kaissi -, December 2026.

[arXiv:2612.39004](https://arxiv.org/abs/2612.39004) | [Full paper (PDF)](https://arxiv.org/pdf/2612.39004)

The companion paper presents the theoretical and epistemological foundations of EFFO, its ontological architecture, executable reasoning mechanisms and formal evaluation. It examines how economic propositions can be connected to their models, measurements and evidential warrants, and how those connections determine what may legitimately be inferred from research.

The paper makes five principal contributions:

- A shared economic and financial vocabulary supporting cross-domain retrieval and reasoning.
- Model-specific inference that preserves assumptions, applicability conditions and model lineage.
- An executable epistemic gate that assesses proposed uses of findings, including causal inference, independent corroboration and transfer across contexts.
- Passage-level comparison of economic meanings across sources.
- An answer X-ray that traces claims, qualifications and inferential steps to their supporting grounds.

The evaluation includes OWL 2 DL reasoning, SHACL validation, controlled epistemic contrasts and reproducible literature cases concerning aggregate markups, systemic risk and payment timing in interbank and supplier networks.

## Connected knowledge and reasoning

![EFFO connects sources and specialist concepts to claims, models, evidence and cross-domain reasoning, with Amānah at encoding and reporting.](assets/effo-knowledge-diagram.svg)

EFFO connects specialist vocabularies across economics and finance. A graph can link an instrument, institution or transaction to observations and theories about it, while distinguishing the subject from a source's claims.

**Reason across domains.** A financial-network paper and a growth-model paper can each describe parameters using specialist classes. Their shared parent, `ModelParameterSpecification`, supports a query across both domains without losing the model-specific type.

**Examine the grounds for a conclusion.** A rule application can link a model, its premises and their assessments to a proposed conclusion. An explicitly rejected premise and an unresolved premise remain distinct. This supports reasoning about where a result may apply, including in a new context.

EFFO also provides a foundation for language-model agents that extract claims, build knowledge graphs and use symbolic reasoning. Controlled tests exercise the ontology. Measuring the effect on LLM extraction and reasoning is a separate evaluation.

### Question X-ray — intellectual autonomy of inquiry

The [Question X-ray](scripts/question_xray.py) examines independently reviewed interpretations of an inquiry before committing to an answer. It preserves the original question verbatim, distinguishes presuppositions from adopted assumptions and hypothetical stipulations, and records multiple framing findings independently of answerability. A reformulation is a proposal, never a silent replacement of the original intent.

The executable review checks nominated commitments against the reviewed graph and, where supplied, the epistemic gate. Open-ended interpretations and alternative framings require independent review; missing evidence alone does not establish underidentification. See [Question X-ray usage](docs/question-xray.md).

### Amānah — custodial faithfulness

Knowledge entrusted to an agent should be represented, transformed, reasoned with and communicated without unwarranted addition, material omission or distortion. New interpretations and conclusions must remain distinguishable from inherited knowledge and retain their own inferential grounds.

Encoding faithfulness concerns the source-to-graph transformation; reporting faithfulness concerns the preservation of reviewed conclusions and qualifications in an answer. Neither authentication nor warrantedness implies faithfulness. A contested claim can be faithfully represented, and a true conclusion can be misattributed. Faithfulness permits abstraction, paraphrase and novel reasoning when material commitments are preserved for the intended use.

The [faithfulness extension](ontology/epistemology/faithfulness.ttl) provides a general assessment record and explicit reference and failure-mode relations. Its [review functions](scripts/faithfulness.py) consume independent assessments rather than automatically verifying arbitrary prose. Integration into the full gate and X-ray workflows requires repository-wide validation.

### Epistemic gate

A caller proposes a use, proposition, scope and record. The [gate](scripts/epistemic_gate.py) checks them against a current, independently reviewed Turtle snapshot. Supply the snapshot separately from the agent's proposal. For example:

```bash
python -m scripts.epistemic_gate reviewed.ttl attribution urn:claim:1 urn:source:v1 urn:assertion:1
```

The gate distinguishes observations, associations, hypotheses, predictions and model conclusions. For causal claims it examines warrants, challenges and the sensitivity of reviewed diagnostics. Independent corroboration and transfer to another setting each require additional grounds.

The [answer X-ray](docs/answer-xray.md) checks the final wording against those decisions. It checks whether papers use comparable meanings, identifies missing qualifications and shows which claims the evidence supports.

## Ontology at a glance

EFFO 1.1.0 comprises four foundational modules, eight economic core modules and 296 specialist modules spanning 39 subject areas. The complete modular import closure contains 372 modules.

| Active authoring vocabulary (1.1.0 baseline) | Count |
| --- | ---: |
| Named classes | 1,905 |
| Object properties (relationships between entities) | 493 |
| Datatype properties (attributes with literal values) | 251 |
| **Total named vocabulary terms** | **2,649** |

These counts cover the [complete ontology in one Turtle file](effo-complete.ttl) for the released baseline.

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

Export a fresh copy of the complete ontology:

```bash
python -m scripts.effo_migrate schema effo-1.1.0.ttl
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

## Research reproducibility

The companion paper evaluates EFFO 1.1.0 and the associated epistemic reasoning implementation. The following versioned resources preserve the basis of the reported evaluation:

| Research artefact | Reference |
| --- | --- |
| Companion paper | [arXiv:2612.39004v1](https://arxiv.org/abs/2612.39004v1) |
| Ontology release | [EFFO 1.1.0](https://github.com/hichamelkaissi/effo/releases/tag/v1.1.0) |
| Epistemic gate, source-meaning review and answer X-ray | [Commit 11f655e626c7](https://github.com/hichamelkaissi/effo/tree/11f655e626c73945c25abb05e7f0d135ce195c77) |
| Published markup case | [Replication implementation](https://github.com/hichamelkaissi/effo/commit/e4061604f4684dfed881c7f06c3bb8c73e119988) |
| Graphon and dollar-risk literature case | [Replication implementation](https://github.com/hichamelkaissi/effo/commit/48de3d01bcaa1c4d59887c8233b3b91002272474) |

The replication materials include source passage locators, knowledge graphs, executable checks and expected results. The accompanying arXiv source supplement also contains the synthetic payroll case and its executable evaluation.

The companion paper reports:

- All 136 tests passing for the released implementation.
- All 144 tests passing following the addition of cross-paper meaning checks.
- OWL 2 DL conformance and consistency under HermiT.
- SHACL validation of the published literature cases.
- Controlled evaluations of model applicability, evidential dependence, epistemic defeaters, cross-source comparability and sentence-level answer auditing.

These results establish the behaviour of the ontology and reasoning mechanisms on the evaluated graphs. Large-scale evaluation of LLM-assisted knowledge extraction, knowledge graph construction and reasoning over unseen research remains a separate empirical investigation.

## Citation

If you use EFFO in your research, please cite the companion paper:

El Kaissi, H. (2026). *The Economic & Financial Foundational Ontology: From Economic Claims to Warranted Conclusions*. arXiv:2612.39004. https://arxiv.org/abs/2612.39004

```bibtex
@misc{elkaissi2026effo,
  author        = {El Kaissi, Hicham},
  title         = {The Economic \& Financial Foundational Ontology:
                   From Economic Claims to Warranted Conclusions},
  year          = {2026},
  month         = {dec},
  eprint        = {2612.39004},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2612.39004}
}
```

For reproducible research, please also specify the EFFO release or repository commit used in your implementation.

## Licence

EFFO version 1.1.0 is released under the [MIT licence](LICENSE).
