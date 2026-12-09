# Contributing to EFFO

EFFO is an independently maintained, experimental ontology. Contributions should preserve the original requirements and the separation between canonical OWL axioms, explicit-record constraints, fixtures and procedural validators.

1. Describe the problem, relevant requirement or competency question, and proposed semantic change. Discuss changes to identity, truth projection, scope, signatures and external mappings before implementation.
2. Use the existing canonical IRI when the meaning coincides. Do not create an equivalent-looking duplicate or assert identity from labels. New terms require definitions, ownership, examples and appropriate negative controls.
3. Keep foundations independent of domain modules. Declare imports and bridge dependencies explicitly. New external dependencies need exact artefact versions, hashes, licensing and compatibility review.
4. Use synthetic fixtures; do not submit copyrighted source passages, confidential data, credentials or personal records. MIT covers original EFFO contributions, not third-party material.
5. Run the applicable Python and formal checks described in `docs/validation/formal_toolchain.md`. Report skips, failures and tool versions. Preserve original records and do not weaken acceptance tests to achieve a pass.
6. Submit a focused pull request with linked requirements, rationale, test evidence and migration implications. Maintainer approval is required for release decisions; a green workflow is not release authorisation.

See `docs/specifications/engineering_governance.md` and `docs/specifications/release_policy.md` for the proposed governance rules. Use British English in documentation, retaining canonical identifiers and source terminology.
