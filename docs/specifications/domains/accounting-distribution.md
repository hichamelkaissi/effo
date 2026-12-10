# EFFO accounting distribution: independent import entry point

**Status:** Development entry-point contract; not release certification.  
**Architecture baseline:** Architectural reconciliation Phase 1, accepted in GitHub Actions run `48466800854` (10 December 2026).  
**Change type:** Additive consumer-facing profile and independent scope tests; no historical ontology or SHACL modification.

## Stable entry point

| Property | Value |
| --- | --- |
| Local file | `ontology/profiles/effo-accounting.ttl` |
| Ontology IRI | `https://w3id.org/effo/ontology/profiles/effo-accounting` |
| Development version IRI | `https://w3id.org/effo/ontology/profiles/effo-accounting/0.1.0-alpha.1` |
| Direct import | `https://w3id.org/effo/ontology/domains/accounting-digital-interoperability` |
| Closure | 23 local ontology documents: eight accounting modules, nine core modules, five foundation/root modules and this entry point |
| Executable lock | `docs/validation/accounting-distribution-profile-lock.json` |
| Historical whole-system test profile | `ontology/profiles/effo-accounting-phase9-closure.ttl` (unchanged) |

A consumer may import the stable *ontology IRI* or load the `.ttl` file using a local mapping from each versioned ontology IRI to its repository file. An import IRI is not an HTTP guarantee: public `w3id.org` resolution and immutable distribution publication are outside the current development contract.

The entry profile is intentionally axiom-free, apart from metadata. It does not mint replacement accounting concepts, change SHACL constraints, reclassify source statements, or assert logical identity across accounting and macroeconomic frameworks. Its source-attribute, taxonomy and measurement concepts remain distinct from the actual financial situation being described.

## Two independent validation roots

1. **Standalone accounting distribution:** The latest substantive accounting module imports the preceding seven accounting modules and their foundation/core dependencies. This isolated scope excludes macroeconomics, microeconomics, game theory, the Epistemic Guardian, the cross-domain reasoning bridge, and historical release profiles.
2. **Historical whole-system acceptance:** `effo-accounting-phase9-closure` retains the prior 55-document specialised import chain. It is an integration and regression testing root, *not* the accounting-only consumer distribution.

Adding this file produces 56 OWL ontology documents and two intentional import heads, not one unified 56-document import closure. The specialised Java reasoning gate checks that the historical head still reaches exactly the original 55 documents and that the independent accounting head reaches exactly the expected 23. Each is checked against OWL 2 DL, consistency and named-class satisfiability. Existing `S0`–`S5` PASS identities are unchanged, so `docs/validation/owl-pass-contract.json` and its bounded unified-evidence semantics stay intact.

## Non-promotion and standards boundary

A reported debit/credit reconciliation, accounting identity, XBRL taxonomy mapping, standards applicability record, authority or source authentication may be structurally valid without establishing underlying economic truth. A government policy can be formally enacted but imprudent; bank or rating-agency declarations may be authentic but economically unreliable. None of these is converted to an unquestioned world fact by importing this profile. Existing provenance and assessment controls remain independent.

This package does not certify IFRS compliance, implement XBRL conformance, prove financial statement accuracy, establish public persistence, or authorise a release. Historical Phase 2–9 locks and SHA-256 values remain authoritative. New source-alignment decisions require their own reviewed OWL and SHACL evidence.

## Acceptance and subsequent work

Python tests check exact closure paths, ontology identity, profile hash, preservation of the historical Phase 9 profile, local import resolution, resistance to injected cross-domain imports and absence of new semantic-identity axioms. Java checks reason independently over both roots. Full strict Python/SHACL, OWL/HermiT and same-run unified-evidence CI must pass before this development milestone can be considered integrated.

Next, audit whether a narrower epistemic-guardian prerequisite can be offered without rewriting the current locked extension. Then design dependency-aware incremental development CI with full acceptance retained for release decisions.
