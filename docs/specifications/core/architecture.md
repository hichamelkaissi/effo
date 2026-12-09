# Shared core architecture and integration contract

Draft 0.1.0; Alpha 11 remains the development baseline. No production ontology imports are modified. The stable foundational release remains blocked independently of core design.

## Ownership and dependencies

Use `ontology/core/` for reusable concepts and `ontology/domains/<domain>/` for specialist extensions. The proposed core root `economic-financial-core.ttl` imports the core modules; it imports the existing foundations through local pinned resolution. The foundation root must not import the core. Keep canonical term IRIs under the existing EFFO namespace; reserve names only after checking the complete registry and term identity criteria. Module and version IRIs are proposals until the resolver, lock and W3ID plan are reconciled. Do not alter the Alpha 11 bytes or reuse its version identifier for changed modules.

| Module filename stem | Core dependencies | Ownership |
|---|---|---|
| agents | None | CORE-01, CORE-02, CORE-03, CORE-04 |
| resources | None | CORE-05 |
| rights-obligations | agents, resources | CORE-06, CORE-07, CORE-20 |
| value-money | agents, resources | CORE-09, CORE-10 |
| activities | agents, resources, rights-obligations, value-money | CORE-08, CORE-17 |
| financial-instruments | rights-obligations, value-money, activities | CORE-11, CORE-16 |
| measurement | agents, resources, value-money, activities, financial-instruments | CORE-12, CORE-13, CORE-19 |
| decisions | agents, resources, value-money, activities, measurement | CORE-14, CORE-15, CORE-18 |

Each module imports the necessary foundation closure; the core root is the aggregate. The table is an initial acyclic dependency proposal, not implemented imports. A cross-module predicate belongs to the module that can import both endpoints without a cycle; otherwise introduce an explicit bridge. No duplicate canonical terms in domain modules. Avoid unrestricted OWL domain/range axioms for predicates used in quoted content. Do not impose universal closed-world completeness on reality.

## Foundation reuse

| Existing Alpha 11 term | Intended reuse |
|---|---|
| Entity, PersistentEntity, Occurrence, Event, Process | Actual bearers and economic activities; not a covering partition |
| RoleType, RoleAssignment, RelationOccurrence | Contextual creditor, debtor, producer, buyer and other roles |
| InformationContent, InformationArtefact | Contract terms and document carriers; not the rights themselves |
| Proposition, AssertionRecord, ScientificRoleAssignment | Model assumptions and attributed economic claims |
| TemporalContext, ApplicabilityContext, ProvenanceRecord | Validity, scope and source evidence |
| QuantityKind, QuantityUnit, QuantityValue, QuantityDimension | Numerical representation with additional economic measurement qualifiers |
| MathematicalFunction, OptimisationProblem, StatisticalEstimate | Formal representations and model outputs, not actual behaviour |

## Integration gates

Before adding production core classes: confirm identity criteria and category placement, collision-free IRIs, version policy and proposed hierarchy; add a separately versioned core dependency lock and registry extension rather than weakening the five-module foundational tests. Each new module needs positive and adversarial fixtures, OWL 2 DL/profile and satisfiability checks over its import closure, explicit record validation, non-entailment checks, traceability and unchanged foundational regression. Core terms cannot automatically project assertions about reality. Keep quoted predicates registered with direction and signatures. No automatic release or external import.

## Scope boundaries

The 20 requirements are proposed refinements, not replacements for the original 69 requirements. The source ledger distinguishes directly inspected material and reading targets. Detailed legal/accounting compliance, national accounts definitions, money creation, regulatory rule engines, continuous-time asset pricing and model solvers are not certified by this package. EOC-19 and EOC-20 are interface commitments; obtain primary standards before implementing normative semantics. Do not infer legal enforceability or accounting recognition from an economic model. Preserve all later-stage child contracts and unresolved foundation obligations.

Next: Phase 2.2a agents and institutions, with a focused category/identity design and executable acceptance fixtures. Start only after reviewing this draft; development adoption does not authorise stable release.

## Phase 2.10a implementation update

The proposed aggregate entry point is now implemented as a local development candidate. See [integrated core](integrated-core.md) and `integrated-dependency-lock-alpha1.json` for the actual import edges, pinned closure and acceptance gates. The earlier dependency table remains the historical proposal; actual direct edges may be a smaller transitive-equivalent set. No stable release or public resolution is implied.
