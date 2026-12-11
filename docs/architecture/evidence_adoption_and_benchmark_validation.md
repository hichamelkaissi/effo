# Evidence adoption and benchmark validation

This specification supplements `economic-model-extensibility.md`.

## Open-ended economic model descriptions

The EFFO ontology describes economic models, their assumptions, propositions,
and evidence. An additional model parameter does not imply a new OWL class or
that the model is no longer recognisably Solow-derived. The five parameter
names in a particular textbook illustration do **not** form a global schema
enumeration. In this patch, the `SolowGrowthParameter` SHACL class still
requires a model owner and a string identifier; it permits additional names.

Benchmark completeness tests for a particular publication may be specified in
**optional** profiles. They must not be mistaken for universal requirements
on later model variants. Further consolidation of other named-model shapes
remains a separate compatibility task.

## A current supported judgement is different from an archived belief

The Epistemic Guardian stores historical dispositions without rewriting the
past. A supported disposition is considered *current for this local SHACL
contract* if it is **not** the earlier record of a documented belief revision.
For such a current disposition, a supporting warrant must:

- target the identical proposition and epistemic inquiry context;
- have status `supported`;
- link to at least one identifiable `EvidenceItem` node.

A disposition documented as the earlier state of a revision remains an
archival record, even if its linked warrant is now challenged or withdrawn.
This is **not** a complete temporal validity model: if an update is not
recorded as a revision, EFFO cannot infer an absent change or a real-world
as-of time. The required evidence link shows an inspectable record in the
graph, not independent empirical verification of its contents.

## Growth-model empirical transfers

A supported empirical transfer in Solow, Ramsey or Diamond identifies its empirical proposition using `<urn:effo:empirical-adoption:targetProposition>`. Record the intended target independently when posing the question. Solow and Ramsey retain their existing transfer-context properties. Diamond uses `<urn:effo:empirical-adoption:inquiry>`. These two predicates belong to the validation profile. The target and inquiry each identify one resource.

At least one supported warrant must conclude that proposition in that inquiry, use the stated theoretical premises and share a sourced evidence item with the transfer. Additional dissenting warrants may be recorded. For a legacy supported transfer, recover its intended proposition and inquiry from the original assessment before revalidating. If either is unknown, preserve the original as an attributed record and leave the new adoption unresolved.

A model-revision impact can record an author's judgement. An agent adopting that judgement should create a Guardian disposition with its own matching warrant. A mathematical claim requires grounds appropriate to its derivation. An application to observed economies also needs empirical support.

The design draws on Jennifer Nagel’s discussion of testimony and the grounds for knowledge in *Knowledge: A Very Short Introduction*, and Peter Godfrey-Smith’s treatment of confirmation and corroboration in *Theory and Reality*, second edition. Validation checks whether the recorded grounds address the claim. Their substantive adequacy remains open to challenge and revision.

## Adversarial test obligations

`tests/test_epistemic_model_adoption_contract.py` tests historical versus
current support, withdrawn warrants, different inquiries, missing propositions,
missing or mismatched evidence, ambiguous status and legitimate additional
parameters. It runs the structural checks everywhere and executes the same
scenario against real `pySHACL` whenever available.

These tests make the formal boundary clearer. They do not constitute a
controlled LLM study. A future paper should separately evaluate independent
agents with and without the EFFO representation, using dependent reports,
contrary evidence and relaxed-assumption theorems.
