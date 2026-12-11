# EFFO Phase 10: consolidation and alpha candidate preparation

**Status:** development candidate, not a published release or release certification.

**Accepted baseline:** `a8d7efc360526f70a01a55071e0a362909e47892`.
Both [Foundation validation #160](https://github.com/hichamelkaissi/effo/actions/runs/48677486116)
and [Modular competency validation #1](https://github.com/hichamelkaissi/effo/actions/runs/48677486320)
completed successfully on that commit. The Phase 10 upload is a new commit and
requires its own evidence. Do not reuse the baseline runs as Phase 10 acceptance.

## Scope and design decisions

EFFO is an OWL ontology, not a populated financial knowledge graph, a numerical
solver, or an empirical truth certificate. The present development cycle
consolidates the existing foundations, core, specialised domains, and optional
consumer profiles. It does not certify coverage of every branch of economics
or every possible combination of modules.

- Keep domains separately maintained. An application chooses the modules it
  needs; legitimate declared prerequisites are resolved transitively.
- Keep model-specific assumptions and optional SHACL profiles separate from
  universal economic semantics. The research papers used during development
  illustrate combinations of disciplines, not mandatory ontology designs.
- Preserve all existing ontology IRIs, version IRIs, axioms, constraints,
  historical locks, formal checks and validation workflows. Phase 10 adds no
  OWL or SHACL source files and does not change their semantics.
- Identify each candidate by its exact Git commit and archive SHA-256. Do not
  invent a new global ontology version or retag an existing release. A public
  alpha version and tag require the maintainer's separate approval.

## Select and import a domain

Run from the repository root with the existing development dependencies:

```bash
python -m pip install -r requirements-dev.txt
python -m scripts.inspect_ontology_modules
```

The following are useful entry points, not mandatory imports for every user.
The full IRI prefix is `https://w3id.org/effo/ontology/`.

| Selection | IRI suffix |
|---|---|
| Foundation | `effo` |
| Integrated economic-financial core | `core/economic-financial-core` |
| Microeconomics (through welfare and social choice) | `domains/microeconomics-welfare-social-choice` |
| Game theory | `domains/game-theory` |
| Macroeconomic models | `domains/macroeconomic-models` |
| Accounting | `profiles/effo-accounting` |
| Financial networks | `profiles/effo-financial-networks` |
| Mechanical clearing | `domains/financial-network-clearing` |
| Strategic repayment | `domains/financial-network-strategic-repayment` |
| Contingent financial support | `domains/contingent-financial-support` |
| Epistemic evaluation extension | `epistemic-evaluation` |

Older economics modules have their own declared prerequisites. Independence
means no unrelated compulsory imports, not that every file is dependency-free.
Mechanical clearing and strategic repayment remain siblings, not a single
mandatory theory. The historical integrated profiles remain available, but
need not be imported for a particular application.

## Reproducible ontology-only candidates

After uploading Phase 10, use the exact accepted commit (substitute its full SHA
for `COMMIT`). Run the builder from a checkout containing the same committed
builder and import-planner bytes. Git and the existing RDFLib dependency are
required; the builder itself makes no network requests.

```bash
python -m scripts.build_alpha_candidate --commit COMMIT \
  --select https://w3id.org/effo/ontology/profiles/effo-financial-networks \
  --output effo-networks-candidate.zip
```

For a different problem, choose a different root or repeat `--select`:

```bash
python -m scripts.build_alpha_candidate --commit COMMIT \
  --select https://w3id.org/effo/ontology/profiles/effo-accounting \
  --select https://w3id.org/effo/ontology/domains/contingent-financial-support \
  --output effo-accounting-support-candidate.zip
```

The ZIP contains the selected OWL/Turtle files and their dependency closure,
unchanged from committed Git blobs, plus:

- `manifest.json`: source commit, selected roots, dependency-first load order,
  ontology and version IRIs, and SHA-256 digests of every payload file;
- `catalog-v001.xml`: local ontology/version IRI to relative-file mappings for
  XML-catalog-aware OWL tools;
- the original committed `LICENSE` and a short usage note.

The manifest does not hash itself; the builder prints the SHA-256 of the
complete archive. Fixed ZIP metadata, sorted entries and uncompressed storage
make the archive reproducible for the same commit and root selection. Existing
output files are never overwritten. Missing imports, cycles, duplicate ontology
IRIs, ambiguous selected version aliases and non-regular source files fail
rather than silently producing a partial candidate. The entire committed local
import graph is audited before selection. Dirty worktree ontology files and
untracked files do not enter the archive.

Extract the ZIP with paths preserved. Configure the XML catalog in a compatible
OWL editor or loader, and open the root path recorded in the manifest. The
catalog is a local mapping, not a promise that every tool honours XML catalogs
or that public `w3id.org` resolution is deployed. For other OWL loaders, use
manifest mappings and disable remote fallback. SHACL profiles, registries,
fixtures and test tooling remain separately available in the source repository
at the same commit. They are deliberately not automatically activated by an
ontology-only bundle. The builder performs packaging checks, not OWL reasoning.
It always reports `release_certified: false`.

For a complete source snapshot, use the exact reviewed commit (including its
licence, documentation, validation tools and optional constraints):

```bash
git archive --format=zip --prefix=effo/ -o effo-source-candidate.zip COMMIT
```

Use a fresh output filename. This source snapshot is distinct from the selected
ontology-only distribution. Review any repository export attributes before
publishing a source archive. Do not treat either archive as release approval.

## Acceptance and evidence consolidation

The existing Foundation unified-evidence format is preserved. It does not
include the separate modular workflow; the following release review binds the
results by the exact commit rather than altering historical evidence contracts.

| Gate | Required evidence |
|---|---|
| Source identity | Full candidate commit SHA; no subsequent source edits |
| Foundation validation | Successful `owl`, `python-shacl`, and `unified-evidence` jobs on that SHA |
| Modular competency validation | Successful `modular-owl` job on that SHA; all 12 reviewed selections executed |
| Candidate packaging | New Phase 10 regression tests pass in strict Python CI; build and inspect the chosen archive |
| Reproducibility | Rebuild with the same SHA and root set to a fresh path; compare complete archive SHA-256 |
| Scope and requirements | Review the existing unified audit's blockers and bounded coverage; record explicit maintainer decision |
| Publication | Maintainer approves scope, tag/version, licence, distribution and limitations before publishing |

Retrieve the original `owl-evidence`, `python-shacl-evidence`,
`unified-evidence` and `modular-competency-evidence` artifacts from the two
successful GitHub runs. Keep each run's URL, full head SHA and attempt number
alongside its downloaded artifacts. Check that both head SHAs match the
candidate commit. Record the archive digest and selected roots. Do not combine
logs from different commits or failed attempts. The following record can be
kept with the candidate (outside the ontology TBox):

```text
Candidate commit:
Selected roots:
Archive SHA-256:
Rebuilt archive SHA-256:
Foundation run URL / attempt:
Modular competency run URL / attempt:
Unified audit reviewed (including blockers):
Scope accepted by maintainer:
Publication decision / version / date:
```

A green CI run is bounded execution evidence, not certification. The existing
unified audit explicitly lists scope approval, requirement-level acceptance,
mixed-scope child contracts and complete G5-G10 acceptance review as blockers.
Phase 10 does not remove, bypass or mark those blockers resolved. Public
namespace deployment and stable release certification remain separate tasks.
A development alpha candidate may be reviewed with these limitations explicit;
publication and any stronger certification require an affirmative maintainer
decision. No automatic tagging or publishing is added.

If any gate fails, withhold the candidate from publication, diagnose the
specific failure and produce a new commit. Re-run both workflows on that new
commit and rebuild; never replace an already distributed artifact under the
same identity. Preserve previous source commits and evidence for rollback.

## Upload this Phase 10 patch

Wait for the accepted baseline above (already green at preparation time).
Confirm `main` still points to that commit before replacing README.md. Extract
this ZIP and upload the following repository-relative paths:

| Action | Path |
|---|---|
| Replace | `README.md` |
| Add | `scripts/build_alpha_candidate.py` |
| Add | `tests/test_alpha_candidate_phase10.py` |
| Add | `docs/releases/alpha-candidate.md` |

Suggested commit: `chore: prepare reproducible modular ontology alpha candidates`

No deletions, ontology edits, historical lock changes, dependency changes or
workflow changes are required. The README refresh corrects stale domain status
and points consumers to the existing module discovery and new packaging guide.
The previous README is retained in Git history. The older specialised-domain
catalogue remains a historical implementation record, not the current roadmap.

Local focused test command:

```bash
python -m pytest -q tests/test_alpha_candidate_phase10.py
```

Twelve synthetic Git-repository regression cases were exercised locally,
including committed-byte selection, deterministic ZIPs, import failures,
version collisions, CLI tool provenance and licence preservation. Two live
repository packaging cases require the full Git checkout and run in existing
strict CI. The local container could not clone GitHub (DNS unavailable) and
has no Maven or pySHACL; the full Phase 10 suite and live distribution builds
remain unverified until CI. No new release tag, GitHub release or actual
EFFO distribution has been published by the assistant.
