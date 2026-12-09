# Phase 1.2e.3: unified execution evidence and dependency hardening

Status: implementation locally tested; new GitHub Actions execution pending. Production ontology remains alpha.10.

## Evidence contracts

The `unified-evidence` CI job depends on both existing jobs succeeding. It downloads their named artefacts from the same workflow run, recalculates the Python audit from the checked-out source and JUnit XML, and requires exact equality with the uploaded audit. The audit now fingerprints `owl-pass-contract.json` as well as the existing source inventory. The OWL report must contain exactly the 66 distinct PASS entries inventoried from successful run 20, one Maven BUILD SUCCESS marker, and no recognised FAIL, ERROR or BUILD FAILURE marker. Explicit control-to-question mappings supplement the JUnit links; QA-01 and QA-02 also receive direct formal-control links. All coverage remains partial; no requirement is certified and release readiness is false. File-level references remain unverified as individual execution evidence.

The PASS inventory is a versioned text-level interface; review it against the Java source and actual test semantics before changing it. Exact string matching can reject harmless changes in reasoner formatting; this is intentional fail-closed behaviour pending stable structured Java identifiers. The workflow provides same-run artefact provenance, not cryptographic attestation of Java execution or proof that a manually supplied log is genuine. A replay is not a new execution.

## Dependency hardening

The settings file mirrors Maven repositories to HTTPS Maven Central; `-C` requests strict checksum checking. The Maven plugin remains explicitly versioned at 3.5.0. Preserve Python and Maven caching, Java 17, Python 3.12, the existing pinned POM dependencies, and upload-artifact v6. Include settings.xml in the Maven cache key. Use download-artifact v8 for same-run artefacts. No alternate repository or checksum bypass is configured. Central-only availability and cold-cache execution still require verification; Maven dependencies are not yet a fully hash-locked transitive dependency set.

## Actual verification

- Local full Python suite: 335 passed, 35 skipped, 627 warnings (3.38 seconds). Six new executed regression tests cover bad OWL reports, combined mapping and stale audit rejection. PySHACL and Maven are not installed locally.
- Original run 20 OWL report: 66 distinct expected PASS entries and BUILD SUCCESS accepted by the new parser.
- Original run 20 Python audit rejected when checked against changed implementation fingerprints, as expected.
- Offline replay using original run 20 JUnit and OWL output with a freshly calculated trace mapping: 364 passing JUnit cases, zero skipped/failures/errors, 47/47 foundational requirements and 59/59 foundational/mixed questions with some execution evidence; release readiness false. This is a mapping test only, not fresh CI evidence.
- Workflow YAML and Maven settings XML parsed locally. No new formal reasoning execution was performed.

## Remaining gates

Review complete competency/requirement acceptance, mixed-scope child contracts, scientific and mathematical residual conditions, standards interoperability and immutable release/version resolution; obtain formal specification approval and complete documentation/licensing review. Verify the next CI run, including the third job, and inspect its unified-audit.json before proceeding. A successful run is necessary but insufficient for a stable release.
