# Phase 7: independent module discovery and import planning

Baseline: commit `22d976dae8ede0fd656279f8b8d9385e7902493f`, Foundation validation #156 (successful).

## Consumer interface

From the repository root, run:

```bash
python -m scripts.inspect_ontology_modules
python -m scripts.inspect_ontology_modules --select https://w3id.org/effo/ontology/domains/financial-network-strategic-repayment
python -m scripts.inspect_ontology_modules --select https://w3id.org/effo/ontology/domains/financial-network-clearing --select https://w3id.org/effo/ontology/domains/contingent-financial-support
```

The first command discovers ontology IRIs, local paths, direct imports and independent graph heads. The second and third produce dependency-first JSON load plans for the selected roots. Shared dependencies occur once. Consumers can use the IRI/path pairs to configure their own OWL import resolver. This utility does not load a reasoner, merge axioms, activate SHACL profiles or assert facts. Import plans do not certify joint logical consistency.

All local Turtle ontology documents are parsed as RDF rather than matched with regular expressions. Duplicate ontology identifiers, unresolved imports and cycles are reported as errors. The cycle check is a project modularity policy, not an OWL validity rule. No hard-coded document counts are introduced. Existing historical closure tests remain unchanged. The current policy assumes local ontology IRI imports, not remote or version-IRI imports; extending that policy would require a reviewed resolver change.

## Installation

Add the three repository-relative files in this ZIP. No replacements or deletions. Commit: `feat: add independent ontology module discovery and import planning`.

Run `python -m pytest -q tests/test_ontology_module_discovery_phase7.py` and the existing Foundation validation workflow. All three CI jobs must pass before acceptance. The new tests cover local resolution, acyclicity, independent theory selection, shared dependency deduplication and malformed import graphs. Five synthetic tests passed locally; two repository-dependent tests await CI because a complete checkout was unavailable. No existing OWL, SHACL, manifest or workflow files are changed.

## Boundary

The domains remain separate. No cross-domain integration ontology or new economic vocabulary is introduced. This is an import discovery and planning interface, not an economic knowledge graph. Full cross-module reasoning remains a separate validation task.
