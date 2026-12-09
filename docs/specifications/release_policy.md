# Foundational distribution and versioning policy — proposed

Status: pending maintainer approval. This supplement operationalises the existing engineering and governance specification; it does not alter the original scope or authorise a release.

## Version and identity

The current five production ontology artefacts are byte-pinned at `0.1.0-alpha.10`. Their ontology IRIs are unversioned; their version IRIs include the release identifier. A changed ontology artefact must receive a new version IRI. Never reuse a published version or replace an immutable release's bytes. The development branch is mutable and is not an immutable release distribution. Validation-only changes can retain ontology versions but must identify their Git commit and changes in the changelog.

Follow the SemVer-inspired policy in ENG §7: incompatible public semantic changes require explicit migration; compatible extensions and corrections require semantic regression review. Pre-1.0 does not waive compatibility disclosure. Do not automate release approval from conventional commit labels. Preserve stable term IRIs when meanings are unchanged. For incompatible term replacement, use a new IRI, documented deprecation and migration instructions; replacement is not equivalence. Retain historical definitions and artefacts.

## Local and public resolution

`docs/validation/dependency-lock-alpha10.json` records five local modules and exact versions, paths, SHA-256 values and resolved imports. The root import chain is effo -> context -> epistemology -> relation -> entity. The local resolver rejects undeclared imports, cycles and changed bytes. No external ontology import is currently authorised. The synthetic B6 bridge is a test fixture only, not a production module.

The canonical namespace is provisionally `https://w3id.org/effo/`. The earlier redirect request is https://github.com/perma-id/w3id.org/pull/7454. The public root, module, term and immutable version IRI resolution are not verified in this review. A main-branch raw-file redirect does not provide immutable version resolution. Before publication, the maintainer must confirm namespace control and establish version-specific redirects to immutable reviewed artefacts; record actual HTTP results and byte hashes. No public redirect changes are made by this package.

## Licensing and dependency inventory

`foundation-distribution-draft.json` records original EFFO MIT licensing, exact local ontology artefact hashes, direct Python and Maven pins and the current explicit absence of external ontology imports. RDF/OWL/SHACL/SPARQL language use is distinct from importing ontology distributions. Candidate PROV-O, OWL-Time, QUDT, SKOS, OpenMath, FIBO, BFO and DOLCE reuse remains subject to the existing standards assessment. Non-adoption at this stage avoids unreviewed semantic and licence commitments. No actual upstream compatibility or redistribution approval is asserted.

Third-party validation tools retain their respective licences. The complete resolved dependency tree, tool licence review, transitive hashes and network-disabled release build have not yet been established. Direct pins and Maven Central restrictions alone do not meet that stronger acceptance condition.

## Migration from earlier development increments

No production axioms change in B6. Existing canonical identifiers remain unchanged. The tightened record validators in D/E/B increments may reject previously admitted incomplete records: add the missing explicit types, contexts, evidence, registry signatures or role fields after checking source evidence. Do not fabricate missing values or convert unknown information into zero, false or a default role. Repair invalid lexical forms only with source-grounded evidence; preserve originals and revision lineage. For historical imports, retain the original snapshot and identify the applicable validator version. No automatic migration or new facts are implied.

The separate `registry/controlled-individuals-draft.json` provides proposed definitions for the identified controlled individuals. It is not a normative registry or an amendment to ontology annotations. Review these definitions before incorporating them into a newly versioned ontology; retain the Alpha 10 bytes. Do not conflate the explicit OWL NamedIndividual declaration with all typed individuals.

## Release preparation checklist

- Approve scope, category/identity criteria, namespace, applicable ADRs and all required acceptance contracts.
- Resolve the annotation gap and verify a complete term ownership inventory.
- Stage immutable candidate modules, constraints, registries, licence and changelog; pin all dependencies and record exact tool versions and hashes.
- Execute syntax, profile, reasoner, SHACL, competency, interoperability and regression checks; review all applicable gates against the candidate commit.
- Confirm public resolution and hash equality for the candidate's version IRIs and documented term resolution policy.
- Record explicit maintainer approval before tagging. Publish a manifest with commit, version, hashes, evidence, licences and limitations. Never label partial evidence a full acceptance result.

Current disposition: blocked. No tag, release, external write, change of licence or approval is performed by this document.
