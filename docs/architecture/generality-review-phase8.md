# Phase 8 — Generality and semantic review

Baseline: `8d01b07e4f99c9152c5218f0ba95f4382e36b3d9`, CI #157 successful.

## Findings from inspected live sources

- `financial-network-clearing.ttl` and `financial-network-strategic-repayment.ttl`: both independently import topology. Their assumption, candidate and computation-review roles are analogous, but not established as equivalent. Keep them optional; prefer existing generic concepts for future work. Do not add a class per equation or parameter. Their existential snapshot/model restrictions are theory-scoped and do not require explicit data under OWL open-world semantics.
- Strategic repayment has named properties for omega, psi, chi, delta and Gamma zero. These are unusually specific. Retain compatibility for existing consumers; do not copy this pattern into general domain modules. Future generic parameter reuse needs a separately reviewed migration, not automatic equivalence.
- `financial-network-strategic-structural.ttl`: no minimum counts, but maximum-one source, model, window and other slots may reject multi-source descriptions. Select this profile only for a single-context record; use separate attributed records or omit this optional profile for broader representation. Review cardinality relaxation separately if needed. No claim that missing information is false.
- `contingent-financial-support.ttl`: two reusable information roles, no mandatory model or numerical properties. Preserve independent financial-instruments import. Its structural SHACL has no min/max counts, but checks types of supplied links; with inference disabled, absent explicit typing can cause nonconformance. That is not economic falsity.
- Preserve disjointness of model candidates and actual payments; it protects category distinctions rather than imposing a behavioural theory. Source authenticity never implies claim truth.

## Review policy

Keep domains independently importable. No compulsory alignment ontology. Use papers as examples of combinations, not templates for new TBoxes. Before minting a term, search existing declarations and definitions, test a competency question, distinguish universal semantics from conditional model rules, and check whether optional validation suffices. Repeated labels and declarations are prompts, not proof of duplication. Never automatically merge or remove terms. Domain/range axioms infer types; they are not mere input checks. OWL restrictions and SHACL constraints must be reviewed separately.

## Run and upload

Add the three files in this ZIP at repository-relative paths. No replacements or deletions. Commit: `chore: add ontology generality review and semantic inventory`.

Run `python -m scripts.review_ontology_generality --repo .` to produce a repository-wide review inventory; inspect findings manually. Run `python -m pytest -q tests/test_ontology_generality_phase8.py` and the full Foundation validation workflow. The inventory does not perform OWL reasoning, establish semantic equivalence, or certify generality. Only five live source files were inspected for this review; a full repository checkout was unavailable locally. No accepted ontology axioms, SHACL profiles or locks are modified. Phase 9 should test independent and selected joint competency cases without mandatory integration.
