# Financial Networks Phase 2/3 CI repair (targeted)

**Purpose:** restore the strict CI gates without deleting tests, collapsing distinct ontology concepts, or changing the historical specialised and accounting ontologies.

## Origin and regression classification

- CI run 144 already failed before Phase 3: OWL 2 DL rejected `xsd:date` as an undeclared OWL 2 datatype in Phase 2; two import-closure/source-inspection assertions still assumed the pre-network layout.
- CI run 148 additionally failed: a new unimported topology ontology became a fourth OWL root, but the Java/Python inventories expected three roots and 58 documents; the SHACL exposure-bounds control incorrectly shared variables across SPARQL `UNION` branches and failed to reject 61 when the declared upper bound was 60.

## Exact correction

1. The Phase 2 canonical module is revised **from alpha.1 to alpha.2**. Change only the `fnSnapshotAsOf` OWL range to `rdfs:Literal` (the OWL 2 top datatype), retaining the strict `xsd:date` SHACL datatype check. The Phase 2 SHA-256 lock and integrity checker are updated in step with this explicit revision. No Phase 1 dependency or historical Phase 9 lock is changed.
2. Apply the same OWL-compatible range to Phase 3's `fnLayerAsOf`. Its SHACL shape continues to require `xsd:date`.
3. Treat the Phase 3 module as a **fourth opt-in OWL root** (not an assertional knowledge graph): the original historical 55-document root, standalone accounting 23-document root and Phase 2 network 13-document root retain their closures. Phase 3's extension root also has 13 documents; the total unique inventory is 59. Enforce OWL 2 DL profile, consistency and named-class satisfiability separately for each root.
4. Repair the exposure bounds SPARQL check using `OPTIONAL` bound variables and explicit `BOUND` conditions, with adversarial tests for upper/lower violations, reversed bounds and equality.
5. Correct the two stale pre-Phase 3 Python assertions without suppressing tests or reducing acceptance requirements.

## Upload exactly these nine repository files

`ontology/domains/financial-networks/financial-network-foundations.ttl`
`ontology/domains/financial-networks/financial-network-topology.ttl`
`constraints/domains/financial-networks/financial-network-topology.ttl`
`docs/validation/financial-networks-foundations-profile-lock.json`
`scripts/check_financial_network_foundations_profile.py`
`tests/test_specialised_reasoning_closure.py`
`tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java`
`tests/test_domain_financial_network_topology_phase3.py`
`docs/validation/financial-networks-phase3-ci-repair.md` (this document)

**No files should be deleted.** This is a versioned repair of the alpha Phase 2 module; the source-integrity manifest is not silently bypassed.

## Validate before claiming success

```
python -m pytest -q tests/test_specialised_reasoning_closure.py tests/test_domain_financial_network_foundations_phase2.py tests/test_domain_financial_network_topology_phase3.py
python -m scripts.check_financial_network_foundations_profile
python -m scripts.run_strict_validation
```

Use the normal GitHub Foundation validation workflow to confirm OWL/HermiT, Python/SHACL and unified evidence all pass. The builder validates anchors, pinned Git blobs, Turtle syntax and key SPARQL bounds locally. It cannot establish full CI completion by itself.
