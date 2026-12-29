# Release readiness

**Recommendation.** Hold merge and release preparation pending runtime acceptance of this audit candidate and review of the remaining semantic coverage. The Foundation #124 result cited in the brief predates the changes in this archive. The hosted run and individual artefacts could not be retrieved for independent verification.

| Acceptance area | Status in this audit |
|---|---|
| Python source and configuration | 166 Python files compiled. Four workflow files and the XML catalogue parsed. Full and targeted pytest did not reach collection. |
| Active ontology integrity | Independent parsing, local import order and graph equivalence passed. The repository coherence entry point stopped at RDFLib import. |
| OWL 2 DL and HermiT | Java entry points were inspected for profile compliance, consistency and named-class satisfiability checks. Maven was unavailable locally. |
| Active, exact-role and historical SHACL | Main entry points and new controls are present. Missing pySHACL blocked runtime checks. Historical source materialisation independently failed on the absent commit objects. |
| Domain and target semantics | Static 180-file inventory passed. This includes 140 affected files, 1,246 retired roles and 30 custom targets. Meaningful original-versus-active semantic coverage of every file and associated constraint remains incomplete. |
| Migration and restoration | Added adversarial ledger and graph tests. Runtime round trips still require the pinned RDF stack. |
| Native reasoning and integration | Scope, question completeness, dependency fidelity, link enforcement and a synthetic release/revision path are present. All native execution attempts were blocked in this environment. |
| Historical and active scientific evaluation | Frozen identities and inputs verified. Decision comparisons and original literature engine execution remain pending. |
| Distribution | ZIP CRC, complete file manifest and local catalogue references verified. Remote endpoints and manually dispatched distribution evidence remain unverified. |

The pinned dependency installation returned no available RDFLib distribution in this environment. Git and PyPI endpoint requests were blocked, Maven was unavailable and no historical Git source was included in the input ZIP. The [runtime attempts](runtime-attempts.json) preserve the observed errors. Use a full checkout containing the documented Git objects and an environment with the pinned Python dependencies and Java/Maven. The synthetic example runs with `python -m scripts.demo_reviewed_release` and is included in Foundation validation.

## Hosted job and warning accounting

Foundation validation invokes Python/SHACL, historical and standalone OWL, the active and legacy isolated profile matrix, and literature checks. The old 1.1.0 and 1.2.0 publication jobs have narrowly specified historical push conditions. A pull request is not eligible for those jobs. The distribution evidence workflow is separately dispatched. A green validation status therefore cannot establish that any release or external distribution job ran.

The reported volume of approximately 52,000 warnings could not be attributed without the hosted log. Static inspection found continued use of RDFLib's deprecated `Dataset.default_context` in existing tests and older paths. The changed production migration and SHACL paths now use `default_graph`. The new Python job preserves the original warning output and also uploads a grouped inventory by category, message and source line. Review the output after a successful dependency installation and separate third-party deprecations from warnings caused by ontology fixtures or active code. No warning filtering was introduced.

## Remaining coverage

The domain inventory separately identifies path forms, constraints and target references. The exact-role controls for deletion and reference reconstruction, mixed assessment constraints and the new production FM9 case do not establish complete domain semantics. The existing references instrumented with synthetic properties test target selection. They do not prove that the original associated constraints identify the intended economic defects.

Before merge, obtain passing runtime reports for the changed code and the full suite, and account for untested affected domains using meaningful historical-versus-migrated controls. Verify active and frozen scientific results and explain material differences. Review any remaining cases where independent authorisation or reviewer judgement is part of the host system rather than the symbolic validator.
