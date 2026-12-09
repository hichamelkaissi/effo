# Phase 1.3d — distribution review (Alpha 11)

Disposition: local manifest verified; public resolution and resolved tool licensing pending. No release authorisation.

## Evidence

On 9 December 2026, the reconstructed Alpha 11 snapshot at `alpha11work` was checked against `docs/specifications/foundation-distribution-alpha11.json`: all five module SHA-256 values and all ten additional file fingerprints matched. The MIT licence is present. The manifest records no external ontology imports. Direct validation tool pins are rdflib 7.5.0, pytest 8.3.5, pyshacl 0.30.1 and HermiT 1.4.5.519. These are not a complete resolved dependency or licence inventory. The release policy still describes the historical Alpha 10 baseline; do not mistake it for the current inventory.

Public retrieval of https://github.com/perma-id/w3id.org/pull/7454, https://github.com/hichamelkaissi/effo and https://w3id.org/effo/ontology/effo failed in the available web interface. A local curl HEAD attempt failed DNS resolution. These are access limitations, not evidence that the registration was rejected or that the endpoint is absent.

## Public versioning

All five ontology identifiers are unversioned, with distinct version IRIs ending in `/0.1.0-alpha.11`. The import chain uses unversioned ontology IRIs. A redirect to a raw file on main is mutable. A redirect to an exact reviewed Git commit is byte-pinned, but does not by itself pin the imported modules. For an immutable distribution use the existing local dependency lock and resolver, or a future version with version-specific imports and corresponding formal revalidation. Do not edit the already validated Alpha 11 bytes under the same version IRI. Term-level resolution also remains pending; a module-level redirect does not resolve the individual term IRIs.

After confirming W3ID registration, propose explicit rules for each published version to exact Git commit paths. Verify actual returned bytes against the dependency lock. Do not redirect a version wildcard to main or declare publication before maintainer approval.

## Evidence collection

Upload this package at repository root. In Actions select Distribution evidence and Run workflow on main. The separate manual workflow does not modify the existing foundation validation workflow. Download both public-resolution-evidence and distribution-dependency-evidence, even if a job fails. Public checks test the five canonical and five version URLs against the local Alpha 11 bytes. A mismatch or unavailable endpoint fails that job but retains its report. This is a current-byte check, not proof of future immutability. The dependency job records pip installation metadata, resolved package metadata, freeze output, Maven version and dependency tree/resolve output. These reports are inputs to a subsequent licence review, not a complete SBOM, plugin hash lock or offline reproducibility certification. No automated release approval is provided.

Local verification of the new checker: three simulated HTTP cases (matching bytes, different bytes, unavailable endpoint) passed. Workflow YAML parsed locally; actual GitHub Actions execution and Maven plugin resolution are unverified. No production modules, existing tests or foundation workflow changed. No remote repository or redirect edits made.
