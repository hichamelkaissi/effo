# Integrated economic and financial core (Phase 2.10a)

Status: development candidate, pending integrated CI and semantic acceptance.

## Entry point and version

`ontology/core/economic-financial-core.ttl` is the aggregate ontology. Its canonical identifier is `https://w3id.org/effo/ontology/core/economic-financial-core`; its version identifier ends in `/0.1.0-alpha.1`. Both are local identifiers for this candidate, not claims of working public resolution. It directly imports the eight core modules and transitively the five Alpha 11 foundation modules. The aggregate declares no domain axioms or additional terms. The foundation root remains independent of the core. `integrated-dependency-lock-alpha1.json` records the complete 14-module closure, including exact bytes, import edges and version identifiers. The individual child locks remain unchanged.

## Validation

- `scripts.validate_core_integrated.integrated_closure` verifies the aggregate against the child locks and exact import inventory. `registry_inventory` compares the combined declared vocabulary with the foundation and core registries, checks unique ownership and compares labels and definitions. The expected inventory is 344 foundation and 336 core resources, excluding ontology identifiers.
- `validate` applies existing explicit-record validators to the integrated graph, projecting only named superclass types from the reviewed local schema. It preserves the explicit RoleAssignment requirement before projection. It does not perform OWL reasoning, infer facts from quotes, import data-supplied schema, or certify the truth of the input.
- The joint synthetic fixture connects a loan, claim, obligation, scheduled cash flow, payment, financial position, valuation, stock measurement, accounting recognition and observed choice. It preserves separate identities. The Python union includes all eight module fixtures; the joint OWL fixture imports the six named fixture ontologies plus the aggregate, with agent and resource vocabulary present through the aggregate. Individual agent and resource formal controls remain in their original checks.
- New Python tests check lock drift, full registry coverage, record validation and non-mutation, cross-module retrieval, malformed cross-module targets, fake subclass injection, missing explicit role assignment and requirement reconciliation.
- New OWL checks test the aggregate's exact import closure, version, profile, consistency and named class satisfiability, and the joint fixture's profile, consistency, financial chain and selected positive/negative entailments. These are pending CI execution.

## Evidence and scope

The original core manifest remains a historical proposed specification: its planned statuses are not rewritten. The new unified report reconciles all 20 original requirements with their 40 child competency contracts, preserves parent-requirement references and marks each bounded requirement independently. The `core_integration` entry combines all named integration test cases, expected OWL controls and all requirement statuses. The command-line unified evidence gate fails if integrated bounded coverage is incomplete. It never certifies release. The recorded Phase 2.9a input evidence is identified separately in `integrated-baseline-evidence.json`; it is not evidence that the new aggregate has passed CI.

No new public redirects, immutable distribution closure, accounting/legal compliance, licence approval, or full semantic conservativity theorem are asserted. The remaining foundational release blockers and all scoped deferrals persist. Only after integrated CI and acceptance review should specialised domain modules depend on this aggregate as a development baseline.
