
# EFFO — Economic & Financial Foundational Ontology

<p align="center">
  <img src="assets/logo.png" alt="EFFO — Economic & Financial Foundational Ontology" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/validation.yml/badge.svg" alt="Foundation validation" /></a>
  <a href="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml"><img src="https://github.com/hichamelkaissi/effo/actions/workflows/owl-profile-validation.yml/badge.svg" alt="OWL profile validation" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-0B315C.svg" alt="MIT licence" /></a>
  <a href="https://github.com/hichamelkaissi/effo/releases/tag/v1.2.0"><img src="https://img.shields.io/badge/Release-1.2.0-247F83.svg" alt="EFFO 1.2.0 release" /></a>
  <a href="https://arxiv.org/abs/2612.39004"><img src="https://img.shields.io/badge/arXiv-2612.39004-b31b1b.svg" alt="arXiv companion paper" /></a>
</p>

**EFFO** is a modular **OWL 2 DL ontology for economics and finance**. It connects economic and financial concepts with the models, claims, evidence and assumptions through which we understand them. Its purpose is to support knowledge graphs and reasoning across established theories, new research and unfamiliar questions.

EFFO treats knowledge as something that can be traced, questioned and interpreted in context. A graph can preserve who made a claim, what it concerns, what supports or challenges it, and the conditions under which a conclusion is considered. Competing explanations and unresolved questions remain available for investigation.

EFFO extends epistemic examination to the question itself, the representation of knowledge, the grounds for inference and the communication of conclusions. It seeks to preserve intellectual autonomy while maintaining faithfulness to the knowledge entrusted to an agent.

## Companion paper

**The Economic & Financial Foundational Ontology: From Economic Claims to Warranted Conclusions**

Hicham El Kaissi — December 2026.

[arXiv:2612.39004](https://arxiv.org/abs/2612.39004) | [Full paper (PDF)](https://arxiv.org/pdf/2612.39004)

The companion paper presents the theoretical and epistemological foundations of EFFO, its ontological architecture, executable reasoning mechanisms and formal evaluation. It examines how economic propositions can be connected to their models, measurements and evidential warrants, and how those connections determine what may legitimately be inferred from research.

The paper makes five principal contributions:

- A shared economic and financial vocabulary supporting cross-domain retrieval and reasoning.
- Model-specific inference that preserves assumptions, applicability conditions and model lineage.
- An executable epistemic gate that assesses proposed uses of findings, including causal inference, independent corroboration and transfer across contexts.
- Passage-level comparison of economic meanings across sources.
- An answer X-ray that traces claims, qualifications and inferential steps to their supporting grounds.

The evaluation includes OWL 2 DL reasoning, SHACL validation, controlled epistemic contrasts and reproducible literature cases concerning aggregate markups, systemic risk and payment timing in interbank and supplier networks.

Amānah and the Question X-ray extend the architecture beyond the version evaluated in the companion paper. Their development and evaluation are distinct from the results reported for EFFO 1.1.0.

## Connected knowledge and reasoning

![EFFO connects question examination, custodial faithfulness, sources, specialist concepts, knowledge graphs, epistemic reasoning and answer auditing.](assets/effo-knowledge-diagram.svg)

EFFO connects specialist vocabularies across economics and finance. A graph can link an instrument, institution or transaction to observations and theories about it, while distinguishing the subject from a source's claims.

**Reason across domains.** A financial-network paper and a growth-model paper can each describe parameters using specialist classes. Their shared parent, `ModelParameterSpecification`, supports a query across both domains without losing the model-specific type.

**Examine the grounds for a conclusion.** A rule application can link a model, its premises and their assessments to a proposed conclusion. An explicitly rejected premise and an unresolved premise remain distinct. This supports reasoning about where a result may apply, including in a new context.

**Examine the inquiry itself.** A question may contain unresolved presuppositions, ambiguous concepts or restrictive assumptions. EFFO distinguishes examining those commitments from accepting them as established knowledge.

**Preserve knowledge faithfully.** A representation, inference or synthesis should preserve the material commitments of its reference while distinguishing inherited knowledge from newly generated interpretations and conclusions.

EFFO also provides a foundation for language-model agents that extract claims, build knowledge graphs and use symbolic reasoning. Controlled tests exercise the ontology. Measuring the effect on LLM extraction and reasoning is a separate empirical evaluation.

The architecture diagram is maintained in [D2 source format](assets/effo-knowledge-diagram.d2).

## Epistemological architecture

EFFO distinguishes four complementary epistemological mechanisms and principles.

| Component | Principle | Central question |
| --- | --- | --- |
| Question X-ray | Intellectual autonomy of inquiry | Is the question appropriately framed? |
| Amānah | Custodial faithfulness | Are the material commitments of knowledge preserved? |
| Epistemic gate | Epistemic justification | Do the available grounds warrant the proposed use? |
| Answer X-ray | Communicative accountability | Does the answer faithfully convey what is warranted? |

These address different problems. A well-posed question may remain unanswered. A faithful representation may convey a false or contested claim. A logically consistent graph may contain an inaccurate representation. A warranted conclusion may be communicated without its necessary qualifications.

EFFO preserves these distinctions rather than reducing them to a single measure of correctness or reliability.

### Question X-ray

The [Question X-ray](scripts/question_xray.py) treats a question as an object of epistemic examination rather than accepting its framing uncritically.

A question can contain presuppositions about the existence of a phenomenon, the direction of a causal relationship, the meaning of a concept or the desirability of an outcome. Answering it immediately may implicitly adopt commitments that have not been established.

The Question X-ray examines reviewed records concerning:

- Explicit and inferred presuppositions.
- Assumptions adopted for the inquiry.
- Hypothetical and counterfactual stipulations.
- Competing interpretations of concepts.
- Scope, applicability and objectives.
- Causal and normative framing.
- Answerability and identification.
- Alternative formulations of the inquiry.

Presuppositions, assumptions and hypothetical stipulations play different epistemic roles. A proposition presupposed to be true in one question may be explicitly stipulated for hypothetical reasoning in another. The latter does not require the proposition to have been empirically established.

For example:

> What explains the increase in systemic risk associated with greater financial interconnectedness?

The question presupposes that greater interconnectedness increases systemic risk. Depending on the network structure, balance sheets and behavioural mechanisms, interconnectedness may instead facilitate risk sharing or mitigate particular forms of financial distress.

A possible reformulation is:

> Under what network structures, behavioural mechanisms and balance-sheet conditions does financial interconnectedness amplify or mitigate systemic risk?

The original question remains identifiable. A proposed reformulation is not an automatic replacement of the questioner's intended inquiry.

The Question X-ray distinguishes the primary assessment disposition from individual findings. A question may contain several unresolved issues simultaneously. Answerability is assessed separately from whether the question is well-posed.

The executable assessment operates on reviewed interpretations and structured records. Language models may propose presuppositions, alternative meanings and reformulations, but those proposals do not establish their own correctness.

The inquiry may also be reconsidered when subsequent reasoning reveals new assumptions, evidence or alternative explanations.

### Amānah — custodial faithfulness

Amānah expresses the responsibility associated with receiving, representing, transforming and transmitting entrusted knowledge.

Within EFFO, custodial faithfulness requires preserving the material meaning, provenance, epistemic status, applicability conditions and inferential grounds of knowledge, without unwarranted addition, material omission or distortion.

Faithfulness is distinct from trust, authentication, truth and evidential warrantedness.

| Concept | Question |
| --- | --- |
| Trust | Can an agent or source be relied upon? |
| Authentication | Is the identified source or record authentic? |
| Truth | Does the proposition correspond to reality? |
| Warrantedness | Do the available grounds justify the proposed use? |
| Faithfulness | Are the material commitments of the reference preserved? |

A contested or false claim can be represented faithfully. Conversely, a conclusion that happens to be true can be communicated unfaithfully if it is incorrectly attributed, stripped of material conditions or presented as following from evidence that does not support it.

EFFO distinguishes two principal applications of faithfulness:

**Encoding faithfulness.** Whether a knowledge representation preserves the material commitments of its original source, including its meaning, attribution, stance and qualifications.

**Reporting faithfulness.** Whether a generated statement or synthesis preserves the material commitments of its reviewed grounds, including necessary assumptions, limitations and the distinction between attribution and inference.

Faithfulness assessments distinguish three general forms of discrepancy:

- **Unwarranted addition:** introducing a commitment not supported by the reference.
- **Material omission:** removing a commitment necessary for the intended use.
- **Distortion:** altering the meaning, referent, measure, attribution, scope or epistemic status of a commitment.

Faithfulness does not require literal reproduction. Paraphrasing, summarisation, abstraction, mathematical reformulation and generalisation can remain faithful when the material commitments relevant to the intended use are preserved.

Nor does faithfulness require intellectual obedience. An agent may challenge a source, derive a new conclusion, propose a hypothesis or develop an alternative explanation. The origin and grounds of that intellectual contribution must remain distinguishable from the knowledge inherited from its sources.

Amānah is a cross-cutting principle. It applies to the interpretation of the original question, knowledge representation, inference, communication and subsequent application.

### Epistemic gate

A caller proposes a use, proposition, scope and record. The [gate](scripts/epistemic_gate.py) checks them against a current, independently reviewed Turtle snapshot. Supply the snapshot separately from the agent's proposal. For example:

```bash
python -m scripts.epistemic_gate reviewed.ttl attribution urn:claim:1 urn:source:v1 urn:assertion:1
```

The gate distinguishes observations, associations, hypotheses, predictions and model conclusions. For causal claims it examines warrants, challenges and the sensitivity of reviewed diagnostics. Independent corroboration and transfer to another setting each require additional grounds.

The same proposition can receive different decisions depending on its proposed use. A source attribution may be permitted while an empirical causal conclusion or claim of independent corroboration remains unresolved.

An epistemic decision is not an assertion of objective truth. It identifies what the reviewed records warrant for a particular use and scope.

Faithfulness and warrantedness remain independently assessable. An accurately represented claim need not be warranted for every proposed use, and an internally consistent inference does not establish the accuracy of its upstream representation.

### Answer X-ray

The [Answer X-ray](docs/answer-xray.md) checks the final wording against reviewed epistemic decisions.

It examines whether papers use comparable meanings, identifies missing qualifications and traces which claims and inferential links the available grounds support.

The audit distinguishes:

- Source attribution from direct assertion.
- Association from causal inference.
- Hypothesis from established finding.
- Model-conditional conclusion from empirical observation.
- Documentary agreement from independent corroboration.
- Source-specific findings from warranted transfer.
- Supported individual statements from supported inferential connections.

A sentence may be held because its proposed use is unwarranted, because its wording is unfaithful to the reviewed grounds, or both. These outcomes should remain distinguishable.

Unregistered or ambiguous wording remains subject to interpretation and review. The executable audit does not establish the semantic correctness of arbitrary unrestricted prose.

## Philosophical influences

EFFO draws on epistemology, philosophy of science and the philosophy of intellectual responsibility.

Two philosophical influences are particularly relevant to the development of Amānah and the Question X-ray.

### Taha Abderrahmane — Amānah

The conception of Amānah within EFFO is inspired by the philosophy of **Taha Abderrahmane**, particularly the ethical responsibility associated with what is entrusted to an agent.

EFFO develops this inspiration into a principle of custodial faithfulness governing the representation, transformation, reasoning, communication and application of knowledge.

The computational interpretation distinguishes the responsibility to preserve knowledge faithfully from the credibility of its source and the truth or warrantedness of its content.

### Mohammed Abed al-Jabri — Intellectual autonomy of inquiry

The Question X-ray is inspired by a distinction articulated by **Mohammed Abed al-Jabri** in an interview concerning the relationship between the questioner and the question: the distinction between owning a question and being owned by it.

The underlying idea is that immediately attempting to answer a question may implicitly surrender intellectual autonomy to its existing framing, assumptions and conceptual boundaries.

EFFO develops this inspiration into a computational mechanism for examining questions, identifying their commitments and considering alternative formulations without silently replacing the original inquiry.

The original question remains identifiable, and any reformulation must preserve the questioner's intended objective or explicitly disclose a proposed change.

### From philosophical principles to computational mechanisms

These philosophical perspectives provide intellectual inspiration rather than pre-existing computational specifications.

EFFO's ontological representations, formal assessment mechanisms, symbolic reasoning procedures, validation constraints and experimental evaluation protocols are original operational developments of these inspirations.

Amānah and intellectual autonomy are complementary. Intellectual autonomy permits an agent to question inherited assumptions and established framings. Amānah requires that it does so without misrepresenting the knowledge or inquiry entrusted to it.

## Ontology at a glance

The EFFO 1.1.0 release comprises four foundational modules, eight economic core modules and 296 specialist modules spanning 39 subject areas. Its complete modular import closure contains 372 modules.

| Active authoring vocabulary (1.2.0) | Count |
| --- | ---: |
| Named classes | 1,908 |
| Object properties (relationships between entities) | 495 |
| Datatype properties (attributes with literal values) | 252 |
| **Total named vocabulary terms** | **2,655** |

EFFO 1.2.0 added three classes, two object properties and one datatype property to 1.1.0. Its reported evaluation comprised 223 passing tests, including 31 focused cases. The active development edition is 1.2.1-dev. [EFFO 1.2.0 evaluation protocol and results](replication/standalone-paper/epistemic-extension-evaluation.md)

The current consolidated distribution is available in the [complete ontology in one Turtle file](effo-complete.ttl).

Subsequent extensions follow the same design principles: reuse general concepts and relationships wherever semantically appropriate, introduce new vocabulary only where necessary, and avoid domain-specific duplication of general epistemological mechanisms.

## Get started

Clone the repository and install the dependencies with Python 3.12:

```bash
git clone https://github.com/hichamelkaissi/effo.git
cd effo
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

| For | Start with |
| --- | --- |
| All authoring modules | [Consolidated EFFO ontology](ontology/effo-general-consolidation.ttl) |
| A specialist vocabulary | [Domain modules](ontology/domains/) |
| Qualified relation records | [Authoring SHACL shapes](constraints/general-consolidation/qualified-relations.ttl) |
| Question examination | [Question X-ray](scripts/question_xray.py) |
| Epistemic assessment | [Epistemic gate](scripts/epistemic_gate.py) |
| Answer auditing | [Answer X-ray](docs/answer-xray.md) |
| Integrated release assessment | [Reviewed-answer assessment](docs/repository-audit.md#integrated-assessment) |
| Independent release assessment | [Release readiness and execution evidence](docs/validation/final-independent-audit/RELEASE_READINESS.md) |
| Offline import resolution | [Local XML catalogue](catalog-v001.xml) |
| Native, exact-role and historical validation | [Validation profiles](docs/repository-audit.md#shacl-profiles) |
| Pre-consolidation graphs | [Original ontology and validation contracts](https://github.com/hichamelkaissi/effo/tree/110ea9ee9dc358f4f16d9a161ce4d3112885b522) |

Export a fresh copy of the complete ontology:

```bash
python -m scripts.effo_migrate schema effo-complete-export.ttl
```

To migrate an older graph, choose a historical scope. The TriG output includes restoration metadata:

```bash
python -m scripts.effo_migrate scopes
python -m scripts.effo_migrate migrate original.ttl authoring.trig --scope LEGACY_ONTOLOGY_IRI
python -m scripts.effo_migrate restore authoring.trig restored.ttl
```

Replace `LEGACY_ONTOLOGY_IRI` with a scope returned by the command. The migrator checks types, applies licensed relations and preserves roles. Use `--accept-proposed` for reviewed mappings. Keep the metadata graphs to restore original triples.

The `legacy-view` command exports a separate exact-role validation dataset from qualified records present in the input. A broader relation carries no authority to recreate a specific role. Migration ledgers are used for explicit restoration only.

### Context-transfer migration

Use `ContextTransferAssessment` with supported domain assessment types. Record source and target contexts and bridge premises where supplied. An assessment does not establish that a result transfers.

Run `python -m scripts.effo_migrate generalise input.trig output.trig` to migrate earlier authoring data. With an intact PR #37 ledger, it first restores pre-PR assertions. Keep both metadata graphs for `restore-generalisation`. Records authored directly with the [528-class vocabulary](https://github.com/hichamelkaissi/effo/tree/de1551c9843309c4e945dd29aac6ba52d54b282d) need source-informed review. Ledgers recover only recorded assertions.

## Run the checks

```bash
python -m scripts.inspect_ontology_modules
python -m pytest tests -vv --strict-config --strict-markers -o xfail_strict=true --durations=0
python -m scripts.shacl_profiles inventory
```

Foundation validation checks migrations, SHACL and the original competency suite. The OWL profile workflow checks OWL 2 DL conformance, consistency and named-class satisfiability across both vocabularies.

Check the property count and duplicate declarations with:

```bash
python -m scripts.check_ontology_coherence --check --json
```

The architecture distinguishes structural validation, logical reasoning, executable assessment and substantive semantic review.

Passing OWL and SHACL checks establishes properties of the represented graph and its formal constraints. It does not independently establish the truth of its propositions, the faithfulness of its source interpretations or the completeness of its question assessments.

## Research reproducibility

The companion paper evaluates EFFO 1.1.0 and the associated epistemic reasoning implementation. The following versioned resources preserve the basis of the reported evaluation:

| Research artefact | Reference |
| --- | --- |
| Companion paper | [arXiv:2612.39004v1](https://arxiv.org/abs/2612.39004v1) |
| Original ontology release | [EFFO 1.1.0](https://github.com/hichamelkaissi/effo/releases/tag/v1.1.0) |
| Extended ontology release | [EFFO 1.2.0](https://github.com/hichamelkaissi/effo/releases/tag/v1.2.0) |
| Epistemic gate, source-meaning review and Answer X-ray | [Commit 11f655e626c7](https://github.com/hichamelkaissi/effo/tree/11f655e626c73945c25abb05e7f0d135ce195c77) |
| Published markup case | [Replication implementation](https://github.com/hichamelkaissi/effo/commit/e4061604f4684dfed881c7f06c3bb8c73e119988) |
| Graphon and dollar-risk literature case | [Replication implementation](https://github.com/hichamelkaissi/effo/commit/48de3d01bcaa1c4d59887c8233b3b91002272474) |

The replication materials include source passage locators, knowledge graphs, executable checks and expected results. Run `python -m scripts.replay_frozen_ipm` for the checksum-pinned historical IPM replay. Run `python replication/standalone-paper/ipm_replay.py` for the active comparison. The standalone literature cases and pre-consolidation compatibility suite also require their pinned Git objects. [Replay and upload instructions](docs/repository-audit.md)

The companion paper reports:

- All 136 tests passing for the released implementation.
- All 144 tests passing following the addition of cross-paper meaning checks.
- OWL 2 DL conformance and consistency under HermiT.
- SHACL validation of the published literature cases.
- Controlled evaluations of model applicability, evidential dependence, epistemic defeaters, cross-source comparability and sentence-level answer auditing.

These results establish the behaviour of the ontology and reasoning mechanisms on the evaluated graphs. They should not be interpreted as validation results for subsequent extensions.

## Ongoing research

The development of EFFO extends beyond knowledge representation towards neuro-symbolic reasoning over established and unfamiliar economic and financial material.

Ongoing research concerns:

- LLM-assisted knowledge extraction and knowledge graph construction.
- Faithfulness of source-to-graph and graph-to-answer transformations.
- Examination of question framing, presuppositions and conceptual ambiguity.
- Reasoning under changing assumptions and counterfactual conditions.
- Cross-document synthesis and evidential dependence.
- Generalisation across economic and financial domains.
- Comparative evaluation of language models with and without EFFO's symbolic and epistemic mechanisms.

The evaluation must distinguish the accuracy of an answer from its faithfulness, warrantedness and responsiveness to an appropriately framed inquiry.

It must also distinguish successful detection of problematic questions from unnecessary challenges to legitimate questions and hypothetical reasoning.

Large-scale evaluation of these capabilities remains a separate empirical investigation.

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

EFFO is released under the [MIT licence](LICENSE).
