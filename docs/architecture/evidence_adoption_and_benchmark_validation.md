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

A supported Solow or Ramsey empirical transfer must have at least one warrant
that is currently labelled supported, belongs to the same inquiry, explicitly
uses the cited theoretical claim as a premise, has a concrete conclusion, and
shares an identifiable evidence item with the transfer. Multiple statuses on
one transfer are prohibited; different assessors or revision times need
separate assessment records.

This is an *existential* warrant test: additional challenged or withdrawn
warrants are retained for dissent and provenance. It does not certify a
mathematical proof or independent support. The current growth-transfer schema
still lacks a direct `empirical target proposition` link, so exact proposition
alignment between multiple warrants remains a documented future extension;
we should address that via a reusable, cross-domain assessment abstraction,
not more one-off model-specific properties.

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
