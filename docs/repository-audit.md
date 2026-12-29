# Validation and research reproduction

The working edition is EFFO 1.2.1-dev. Use Python 3.12 with the repository’s validation requirements, and use Java 17 and Maven for the OWL checks. The independent audit records the [findings](validation/repository-audit/EFFO_audit_register.md) and [release decision](validation/final-independent-audit/RELEASE_READINESS.md).

## Local ontology imports

Load `effo-complete.ttl` for the import-free consolidated ontology. To use modules, configure the RDF or OWL client to use the XML catalogue `catalog-v001.xml` from the repository root and open `ontology/effo-general-consolidation.ttl`. The catalogue maps module identifiers and the available version identifiers to local files. Scoped exports have identifiers derived from their edition and selected module roots. The complete export uses the published standalone root identity with the active development version.

```sh
python -m scripts.inspect_ontology_modules --catalogue catalog-v001.xml
python -m scripts.effo_migrate schema effo-complete-export.ttl
python -m scripts.check_ontology_coherence --check --json
```

Load `mappings/optional-active-alignment.ttl` explicitly when its subclass or subproperty relationships are desired. The model-vocabulary and representation A2 overlays remain available with the historical editions that declare their source predicates.

## SHACL profiles

| Profile | Input edition | Shape choice | Evaluation view |
|---|---|---|---|
| Native | Active RDF data | Shape files that use active roles | The selected data graph with the active ontology hierarchy |
| Exact role | Active RDF data | One or more active or exact-role constraint files | The selected data graph with locally reconstructed exact-role edges and the active hierarchy |
| Historical | Original RDF data | Constraints retrieved from the pinned pre-consolidation Git tree | The selected data graph with the original ontology hierarchy |

All three profiles use Advanced SHACL Features. Shapes can be combined by listing more than one path. The default graph is selected unless `--graph` identifies a named graph. Validate each named graph in turn if the dataset’s partitions are independently meaningful.

A named graph must exist in the input. An explicitly empty named graph remains a valid object of validation. A misspelt or missing graph and an undefined or conflicting SPARQL target are configuration errors. They cannot be reported as successful conformance.

```sh
python -m scripts.shacl_profiles inventory
python -m scripts.shacl_profiles validate native assessments.ttl \
  constraints/provenance.ttl constraints/epistemology/question-xray.ttl \
  constraints/epistemology/faithfulness.ttl
python -m scripts.shacl_profiles validate exact-role authoring.trig \
  constraints/domains/accounting/accounting-ledger-reporting.ttl
python -m scripts.shacl_profiles validate historical original.ttl \
  constraints/domains/accounting/accounting-ledger-reporting.ttl \
  --legacy-tree /tmp/effo-legacy-validation
```

The inventory identifies files that require exact-role evaluation. The validator rejects retired assertions submitted as active data. A qualified relation needs one resource subject, one resource object and a valid relation designator in their graph. Use the registered `xsd:anyURI` identity for a historical role. A new labelled designator can describe a native role without a historical identity. Two conflicting uses of one designator IRI require correction. Domain and range checks remain in the relevant shapes and ontology.

Data migrated by an earlier tool can contain a broader assertion and a restoration-ledger entry without a live qualified record. Start from a verified original dataset and remigrate it, or have a reviewer author an exact role against the source. Exact-role validation will report missing mandatory relationships in these cases. `restore` deliberately reconstructs the recorded historical state. The migration parser preserves quoted typed literals and recognises numeric shorthand using the pinned RDFLib implementation.

## Integrated assessment

`scripts.assess_answer.assess_answer` accepts one reviewed graph, a question IRI, a context IRI, the exact question text, the exact proposed answer, and a host-owned `TrustedReviewer`. The application selects the graph and reviewer. Proposal text and proposed readings can originate with a model. Review records, the decision to approve a source assertion, reviewed wording and implicit inference links come from independently authorised review.

The reviewer receives a copy of the snapshot and a binding that includes a canonical graph digest, the question and context identifiers, and UTF-8 text digests. It returns that same binding, the Question X-ray review, the Answer X-ray readings and the complete span link list. Each reading supplies `qualification_meanings`, which pairs the exact wording approved by the reviewer with the scope, limitation, premise or question condition identified by the engines. A reviewer must validate the passage, the actual interpretation of the wording, temporal limits, provenance and any material implicit inference. The graph and hashes establish identity. Semantic review establishes whether the representations merit trust.

The pipeline runs Question X-ray, the gate, the faithfulness checks and Answer X-ray in the bound snapshot. The answer result retains the exact eligibility and reporting findings. With `revise=True`, independently supported spans can form a proposed revision. That new text receives a new binding and a fresh trusted review before any release decision. The lower-level CLI reports remain useful for research and diagnostics. Applications issuing autonomous responses use the integrated release decision.

For a release decision, account for every proposition linked from the question with exactly one reviewed role. The `inquiry` role marks what the question asks about. Assumptions and hypothetical conditions require qualification in the answer. A competing assessment of the same question and context requires resolution. Declare all material span links. EFFO checks whether a named model premise, a premise common to eligible warrants, a transfer origin or a documentary witness was expressed in another span and omitted from the link catalogue.

Model-generated graphs and text are proposals. Keep them in a staging dataset and apply an appropriate active validation profile before independent review. Only host code can supply the reviewed snapshot and configure the reviewer. Retrieve term definitions or module closures separately using the catalogue and `scripts.inspect_ontology_modules --select`. These retrieval results answer vocabulary questions. Gate and release reports carry the decision, source, qualifications and evidence for application use.

Run the synthetic example without a model or external API:

```sh
python -m scripts.demo_reviewed_release
```

The example uses an explicitly reviewed teaching fixture and the active SHACL and release APIs. It checks that a narrowly attributed claim is eligible, that an added causal claim is held, and that fresh review can release the independently supported sentence from a mixed answer. It contains no observations about a real economy.

Model uses require premise assessments scoped with `hasScopeContext` and a recorded `premiseApplicabilityStatus`. Modelled assumptions license conditional uses. A transfer traces directly supporting evidence, bridge evidence and other warrant evidence individually. A proposed reassessment awaiting approval is recorded separately from an accepted superseding review.

## Scientific replay

```sh
python -m scripts.replay_frozen_ipm --verify-only
python -m scripts.replay_frozen_ipm --output ipm-historical.json
python replication/standalone-paper/ipm_replay.py --output ipm-active.json
python -m scripts.replay_frozen_literature --verify-only
python -m scripts.replay_frozen_literature
python replication/standalone-paper/paper_check.py . --active --output markup-active.json
python replication/standalone-paper/risk_check.py . --active --output risk-active.json
```

The frozen IPM archive contains the original runner, 729 locked repository files and the replay inputs. The launcher checks the tarball and executable hashes and runs in a separate interpreter. The supplied ZIP’s outer hash differs from the archive hash recorded in the historical baseline. All 729 individual locked hashes and the six frozen input hashes matched. The original published baseline and expected outcomes retain their checksums.

The literature archive preserves the supplied 24-file package. Its executable drivers use EFFO commit `11f655e626c73945c25abb05e7f0d135ce195c77`. Pre-consolidation SHACL and the original competency suite use `110ea9ee9dc358f4f16d9a161ce4d3112885b522`. The selective consolidation comparison also uses `90a75453bac36271a2df6cde5af5dee53f17df1f`. The source ZIP contains no Git objects. In the full GitHub checkout the commands resolve these commits directly. When running outside a checkout, point to one that contains the Git objects:

```sh
git clone https://github.com/hichamelkaissi/effo.git effo-history
export EFFO_HISTORY_REPO="$PWD/effo-history"
```

Use the historical commit’s dependency file for the original literature suite and the current requirements for the active evaluation. The active comparisons explicitly test two expected permission changes. Older source assertions without independent approval are held for review and the original graphon premise records lack explicit premise-level scope. The active cases retain the supplied economic quantities, locators, examples and fixed historical expectations.

## Upload to GitHub

Extract the archive outside an existing full checkout. Verify its files with `sha256sum -c SHA256SUMS` from the extracted repository. In a clean checkout create a branch and copy the extracted working tree into it. Copy ordinary files and hidden workflow files, and keep the checkout’s `.git` directory. Remove any tracked Python bytecode left over from the original branch if it is absent from the archive.

```sh
git switch -c effo-audit-repair
git status --short
# Substitute the path to the extracted repository.
rsync -a --exclude='.git/' /path/to/extracted/effo-main/ ./
git ls-files -z -- ':(glob)**/__pycache__/**' ':(glob)**/*.pyc' | xargs -0r git rm --
git add -A
git diff --cached --stat
git commit -m "Repair EFFO validation and epistemic review"
git push -u origin effo-audit-repair
```

Open a pull request and require the Foundation validation workflow, including isolated OWL profiles and both literature modes. Review its JUnit, warning inventory, SHACL and replay artefacts before publishing a release. The archive includes the checks that ran in the audit environment and identifies the acceptance checks still to run. For an offline validation machine with a provided wheelhouse, use `python -m pip install --no-index --find-links /path/to/wheelhouse -r requirements-dev.txt` and point `EFFO_HISTORY_REPO` at a checkout with the documented commits.
