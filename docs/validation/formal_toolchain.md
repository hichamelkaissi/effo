# Phase 1.2b: formal validation toolchain (candidate)

Additive package for Alpha 9. No ontology axioms or original specifications are changed.

## Execution

GitHub Actions workflow: `.github/workflows/foundation-validation.yml`. Runs on push, pull request and manual dispatch. Two independent jobs run Python/SHACL tests and OWL profile/reasoner checks. Permissions are read-only. Evidence is uploaded per job, including on failure when output exists. Do not treat a green run as complete release certification.

Local commands from the repository root (Python 3.12, Java 17, Maven):

```
python -m pip install -r requirements-dev.txt
python scripts/run_strict_validation.py
mvn -B -ntp -f tools/owl-validation/pom.xml compile exec:java -Dexec.args="$(pwd)"
```

The strict Python runner rejects missing required packages, any failing test, any skipped or expected-failure test and an empty test report. It records environment versions and JUnit XML. Existing pytest SHACL tests exercise their specified positive/negative slices, not every possible integrated shape combination.

The Java runner loads the root ontology using local IRI mappings for its five expected modules, rejects missing closure members, checks OWL 2 DL, tests consistency and named class satisfiability, and runs initial G6 positive and negative entailment checks. The synthetic quoted-content case is an isolated in-memory ABox; no production files are changed. It is not a full acceptance contract for contested assertions, scientific roles or causal reasoning. All G6 cases remain subject to the competency-question phase.

## Dependencies and evidence

HermiT Maven build 1.4.5.519 (includes OWLAPI dependency): https://central.sonatype.com/artifact/net.sourceforge.owlapi/org.semanticweb.hermit/1.4.5.519 . GitHub Actions use major-version tags; full commit-SHA pinning, transitive dependency locks, runner-image locking, dependency vulnerability review and independent toolchain reproduction remain pending for G9. HermiT is an older dependency; review its dependency tree before release. No third-party binaries are redistributed.

Local environment: Python regression baseline previously 148 passed, 16 skipped; pySHACL and Maven unavailable. YAML, XML and Python source parsed locally. Strict dependency failure path exercised. Java compilation, OWL reasoning, actual SHACL execution and hosted Actions execution have not been verified in this environment. A failing hosted job is a diagnostic result, not permission to disable the check. No release gate is promoted by this package alone.

## GitHub upload

Upload all visible folders into the repository root. Windows may hide `.github`; enable View > Show > Hidden items or create the workflow directly in GitHub using Add file > Create new file and the exact path `.github/workflows/foundation-validation.yml`. Confirm that exact path exists after committing. Open Actions > Foundation validation and inspect both jobs. Download the evidence artifacts and share the results for remediation.
