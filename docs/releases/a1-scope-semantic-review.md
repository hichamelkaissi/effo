# EFFO A1 — Scope and semantic acceptance review

**Evidence baseline:** `f9edcde06709c838c7e3b2436014d479c2837ed3` (Foundation #161 and Modular competency #2). **Current review-docs commit:** `1bf542190920b730497e09551d79a9cacabb35ca`. **Disposition:** recommendation only; no release or maintainer approval.

## Proposed scope decision

Retain the existing 47 F / 22 L requirement partition and 46 F / 13 mixed / 24 L parent questions for the first bounded foundational alpha. The 22 L capabilities are not abandoned; many already have partial implementations. Existing economic core and specialised modules may be distributed separately as experimental alpha modules, with their own tested scope and import dependencies, not as certified satisfaction of every L requirement. This does not require compulsory integration, new model-specific classes or tighter general constraints. Preserve all original MUST/SHOULD conditions, historical locks and existing release flags.

## Evidence review

The four original CI archive digests and embedded report/collection/Python-audit/OWL-report hashes were checked again. All 2,529 Python cases and 206 formal pass entries are accounted for. The original question ledger remains partial. Review recommendations are not certification. B = bounded fixture acceptance recommended; R = targeted contract review; P = release/governance evidence required. All F rows remain formally unaccepted.

Counts: **14 B**, **26 R**, **7 P**; **22 L** retain proposed deferral.

### New direct traceability finding: CTX-06

The source `tests/test_remediation_d5b.py::test_four_record_cases` constructs affirmed and denied atomic content, an affirmed explicit negation, and an unrelated absent result. It checks exact retrieved records and no projected positive/negative facts. The Java `EpistemicBoundaries.java` D5b control separately checks consistent competing records, positive entailments of record links, and non-entailment of the quoted fact, its negation and denial-to-negated-content conversion. Both sources were inspected at the evidence commit; the Python XML and OWL pass report contain the exact successful cases. This is a traceability omission, not a reason to introduce another ontology concept. The supplemental mappings are recorded in the ledger, including reverse links, without editing the original acceptance machinery.

### Foundational requirements — individual review

| Requirement | Review | Evidence assessment | Close condition |
|---|---|---|---|
| SEM-01 | R | Category and overlap controls passed; the definition/identity/dependency criteria and rationale for disjointness still need maintainer semantic review. | Review OC and ADR category commitments against the declared foundation signature; record any unjustified disjointness, without adding categories by default. |
| SEM-02 | B | B1 role, carrier, act and record separation has direct positive and negative formal evidence. | Accept only the tested identity distinctions after maintainer review; retain the full original category scope. |
| SEM-03 | P | Same-label identity probes and registry checks passed. Local annotation coverage does not establish public IRI resolution or all-domain annotations. | Verify term ownership and labels/definitions for selected distribution; complete A2 namespace and A3 version manifest. |
| SEM-04 | R | B1 property signature and direction controls support the declared role relationships, not every released property. | Review declared signature and logical characteristics for selected foundation; verify each exceptional characteristic is documented. |
| SEM-05 | B | B1 explicitly distinguishes missing, zero, false and not-applicable; formal controls test absence of both positive and negative entailment. | Approve bounded open-world fixture evidence; do not generalise to arbitrary downstream consumers. |
| SEM-06 | R | B1 role retrieval and core agreement/claim/duty and payment chain support multi-party representation. | Check the original loan fixture includes currency and exact participant roles together; add only missing fixture assertions if required. |
| SEM-07 | B | B1 formal occurrence/attributed-claim separation and role direction support the tested loan-description distinction. | Review the fixture boundary; keep actual creation of an obligation in FIN-01 rather than implying it from a report. |
| TMP-01 | R | Rating boundary and core validity/period tests pass; the original criterion also calls for an event fixture. | Inspect instant and interval event cases against the declared temporal policy; record coverage or add a focused case. |
| TMP-02 | R | Audience and recording cutoff tests pass; the six time axes must be demonstrated independently, not inferred from publication. | Build a six-axis coverage table using existing temporal fixtures, then add only missing comparisons. |
| TMP-03 | B | CQ-77 before/after recording and revision-value controls directly exercise historical snapshot preservation. | Accept bounded cutoff evidence; separately retain effective supersession and real-world change distinctions. |
| TMP-04 | R | Unknown, unbounded, ongoing and imprecise cases exist; year precision, timezone and all endpoint combinations require exact reconciliation. | Check the documented comparator and executed endpoint cases; verify indeterminate outputs and offset comparisons. |
| TMP-05 | R | Atemporal publication retrieval and role controls pass; source publication must not imply economic validity. | Inspect theorem fixture and provenance linkage; check formal non-entailment of validity dates if not already covered. |
| SCI-01 | R | Specification retrieval and D3 same-label non-identity passed; application identity is only partially mapped. | Trace theory, family, specification and application identities in the existing scientific fixture; verify separate application target. |
| SCI-02 | R | Contextual role and result-condition controls pass; core model links provide additional evidence. | Verify one proposition has assumption and hypothesis roles in distinct contexts without truth promotion; keep proof and executable mathematics in L. |
| PRV-01 | R | Candidate/approved anchor controls and invalid linked records passed. | Reconcile mandatory source version/locator approval checks in both procedural and SHACL profiles; keep unknown candidates representable. |
| PRV-02 | R | Source version and contribution-not-coauthorship tests pass. | Check multiple authors, contributor roles, publication date, version and identifier together; leave scholarly priority/lineage in SCI-07. |
| PRV-03 | B | Conflicting source retrieval and scoped records pass; D5b separately supports preservation of competing assertions. | Accept tested preservation of disagreements, not the truth of either source. |
| PRV-04 | R | Provenance retrieval and malformed derivation controls pass. | Verify two independent extraction activities preserve the original act and input/method links for derived claims. |
| PRV-05 | R | Independent assessment and typed provenance controls pass; many linked QA tests are indirect. | Identify direct fixture evidence for distinct assessor, method, target and conclusion on the same assertion; do not count audit plumbing as semantic evidence. |
| EPI-01 | R | CQ-35 formal non-endorsement and contextual roles pass. | Reconcile all stated roles with explicit source and stance tests; do not force richer normative classification into F. |
| EPI-02 | R | Separate assessments and estimate context pass; core exposure/risk/uncertainty evidence supplements them. | Check four assessment kinds, target, assessor, method, scale and no cross-scale aggregation; full empirical identification remains L. |
| EPI-03 | B | CQ-13/49 and D5b consistent competing quoted records with positive and negative non-entailment support the criterion. | Accept the bounded competing-claims fixture; no adjudication or claim verification implied. |
| CTX-01 | R | Atomic export, compound rejection and nested expression recovery pass. | Trace all seven applicable components, compound structure and explicit unsupported conversion against the recovery contract. |
| CTX-02 | R | Scoped records and independent assessments pass; scope identity is not merely atom equality. | Review exact same-atom/different-scope and same-proposition/two-source fixtures and identity controls together. |
| CTX-03 | B | D5b source and formal report show neither positive nor negative world fact follows from competing records; core controls extend non-projection. | Accept bounded no-projection evidence; keep any future projection profile explicitly separate and reviewed. |
| CTX-04 | R | Qualification-state and temporal controls pass. | Reconcile SHACL and procedural handling of unknown/not-applicable/specified states for temporal and atemporal records; no blanket mandatory slots. |
| CTX-05 | R | Nested recovery, arity and cycle controls pass. | Verify all five grammar forms and the NOT(P AND Q) versus (NOT P) AND Q distinction in the actual fixture; do not add general solver semantics. |
| CTX-06 | B | Previously unmapped D5b test_four_record_cases and formal controls directly distinguish denial, negation, absent results and logical non-entailment. | Accept bounded evidence after maintainer review; reconcile exact supplemental links in a later governed manifest update. |
| CTX-07 | R | Linked and compound recovery, lexical round-trip and assessment retrieval pass. | Review complete applicable closure, role labels, identity deduplication and lexical preservation together; document unsupported named-graph interchange. |
| RDF-01 | B | Standard RDF parse and lexical Turtle/N-Triples round-trip cases pass for declared subset. | Accept tested RDF interchange; do not claim general dataset or arbitrary syntax round-trip. |
| RDF-02 | B | CQ-52 existential entailment versus explicit record constraints and B7 validation show separate regimes. | Accept bounded separation of OWL reasoning and explicit validation; retain documented regime boundaries. |
| RDF-04 | R | Registry guards, quoted-role non-projection and resource/literal checks pass. | Review versioned designator inventory, immutable denotation and direction, and each negative registry control for selected release. |
| MOD-01 | R | Synthetic shared identity plus real core and modular selections pass. | Inspect selected modules for actual canonical concept reuse where meanings coincide; closure consistency alone does not prove absence of duplication. |
| MOD-02 | B | Local import inventory and twelve independent or optional combined closures passed; versioned profiles are explicit. | Accept tested import/dependency contract; retain review of each semantic bridge, not compulsory cross-domain integration. |
| MOD-04 | B | CQ-62 and CQ-81 formal baseline regression probes pass; current modular checks supplement them. | Accept bounded sampled regression evidence, not proof of conservative extension over every signature. |
| MOD-06 | P | No unreviewed external ontology imports in tested scope; reuse remains a SHOULD subject to review. | Record rationale for independent vocabulary and deferred external mappings; review licences and compatibility before any adoption. |
| QA-01 | B | G2 and CQ-64 formal positive/negative profile checks passed; modular selections also pass OWL 2 DL. | Accept profile checks for reviewed commit and declared closures; rerun on release candidate. |
| QA-02 | B | G3 and CQ-65/66 consistency and unsatisfiable-class detection pass; all 12 selections coherent. | Accept logical consistency evidence for reviewed commit, not economic correctness; rerun on selected release. |
| QA-03 | R | Strict Python/SHACL suite passes with deliberate invalid records. | Inventory required shape targets against selected scope; verify both positive and negative cases for each mandatory profile. |
| QA-04 | R | Manifest classification and collection controls pass; some source contracts are planning-only or partial. | Resolve missing executable contract fields and link exact direct cases; preserve indirect evidence separately. |
| QA-05 | P | Registry ownership and annotation checks pass for bounded inventories. | Verify labels, definitions and stable identifiers across the actual selected release and document modelling choices. |
| QA-06 | P | Version guard and sampled regression controls pass. | Record immutable release version inventory, changelog, migration/deprecation policy and previous-version replay as applicable. |
| QA-07 | P | Local dependency lock and no-unreviewed-import checks pass; full tool dependency inventory and offline build are not evidenced. | A3: resolve dependency versions, hashes and licences; stage and verify offline import closure/build. |
| QA-08 | P | Strict execution and regime distinction are evidenced; Phase 10 packaging tests passed. | A3: repeat selected release build and tests with recorded toolchain, staged dependencies and no network; compare hashes. |
| QA-09 | P | All 69 requirements and 83 questions classified; original F scope still proposed and linked evidence partial. | Obtain explicit scope decision and reconcile each in-scope requirement before release authorisation. |
| QA-10 | R | B7 malformed approved assertions and linked-record tests pass. | Review full mandatory record target coverage, resource/literal modes and unknown candidate versus approval boundary. |
| QA-11 | R | D5b adds direct formal non-entailment with consistency; linked recovery tests pass. | Verify declared regimes and exact bag/ordered multiplicity controls, not set-only comparisons, across applicable logical contracts. |

## Mixed-scope child review

All 13 F children have passed their bounded executable contracts; none is certified complete. The 13 L children retain their original deferral. The original residual text remains in the JSON ledger. The following is a proposed separation of foundational review from later capability, not a waiver.

| Child | Foundational evidence | Later boundary | Remaining F review |
|---|---|---|---|
| CQ-01-F-01 | Role and attributed occurrence distinction is supported by B1; core agreement and integrated chain are relevant supplementary evidence. | FIN-01 actual loan creates obligation and domain-wide semantics remain L. | Check exact lender/borrower/currency and occurrence identity; no new financial model needed. |
| CQ-09-F-01 | Result-specific conditions passed; preserve model-local dependency and non-truth semantics. | SCI-05 proof and derivation calculus remain L. | Check formal non-entailment of unconditional result; use existing science tests first. |
| CQ-10-F-01 | Source date and contribution-not-coauthorship test passed. | SCI-07 full contribution history and priority remain L. | Review PRV-02 source/version/contributor coverage and no automatic introduction attribution. |
| CQ-13-F-01 | Competing attributed claims are supported by D5b; distinct source assessments remain relevant. | SCI-08 study methods, estimates and identification remain L. | Check two distinct source/method assessments where F requires it; no empirical estimator needed. |
| CQ-15-F-01 | Temporal exclusion test and ECQ-039/040 legal scope controls support non-projection. | FIN-05 full jurisdiction-specific rule applicability remains L. | Link existing formal no-cross-jurisdiction and signed-document non-entailment; verify temporal fixture. |
| CQ-17-F-01 | Shared canonical IRI and modular closures passed; core/domain reuse is now implemented in part. | MOD-03 reviewed external semantic mappings remain L. | Review actual shared vocabulary and optional import scope, not merely consistency. |
| CQ-25-F-01 | Five-role fixture and ECQ-013 agreement/claim/duty controls support multi-party records. | FIN-01 full domain contract semantics remain L. | Check exact role direction and role non-entailment; preserve all participants. |
| CQ-30-F-01 | Model-local expression and symbol linkage passed. | MAT-01 full expression binding/operator reconstruction remains L. | Review SCI-02 context-relative roles and links without requiring symbolic solver. |
| CQ-33-F-01 | Application and limitation record passed. | SCI-04 demonstrated application/conditions remain L. | Check CTX-03 non-entailment of universal applicability from model description. |
| CQ-35-F-01 | CQ-35 formal non-endorsement and observation/recommendation separation passed. | SCI-06 full scientific/welfare classification remains L. | Review EPI-01 role/stance and provenance of classification in bounded fixture. |
| CQ-37-F-01 | Estimate context and separate assessments passed; risk/uncertainty core evidence supplements them. | SCI-08 identification and empirical inference remain L. | Review EPI-02 target, scale, method, assessor and non-aggregation; no new econometric theory. |
| CQ-59-F-01 | Temporal exclusion plus ECQ-039/040 jurisdiction/exception record and non-projection support F. | FIN-05 eligibility, exceptions and jurisdiction calculus remain L. | Verify scoped applicability and no automatic enforcement; retain unknown exceptions. |
| CQ-78-F-01 | D3 formal distinct specification identity and same-label role isolation passed. | SCI-03 conditional equivalence and model comparison remain L. | Review SEM-03/SCI-01/02 identity and assumption roles; no unconditional equivalence. |

## Later-capability reconciliation

| Requirement | Original linked passing cases | Core contract links | Disposition |
|---|---:|---:|---|
| SCI-03 | 4 | 2 | Retain proposed L scope; review separately |
| SCI-04 | 1 | 0 | Retain proposed L scope; review separately |
| SCI-05 | 2 | 0 | Retain proposed L scope; review separately |
| SCI-06 | 5 | 0 | Retain proposed L scope; review separately |
| SCI-07 | 1 | 0 | Retain proposed L scope; review separately |
| SCI-08 | 2 | 0 | Retain proposed L scope; review separately |
| MAT-01 | 20 | 2 | Retain proposed L scope; review separately |
| MAT-02 | 0 | 0 | Retain proposed L scope; review separately |
| MAT-03 | 1 | 6 | Retain proposed L scope; review separately |
| MAT-04 | 5 | 0 | Retain proposed L scope; review separately |
| MAT-05 | 5 | 0 | Retain proposed L scope; review separately |
| MAT-06 | 7 | 0 | Retain proposed L scope; review separately |
| MAT-07 | 7 | 0 | Retain proposed L scope; review separately |
| EPI-04 | 0 | 0 | Retain proposed L scope; review separately |
| RDF-03 | 0 | 0 | Retain proposed L scope; review separately |
| FIN-01 | 11 | 22 | Retain proposed L scope; review separately |
| FIN-02 | 0 | 14 | Retain proposed L scope; review separately |
| FIN-03 | 0 | 2 | Retain proposed L scope; review separately |
| FIN-04 | 0 | 2 | Retain proposed L scope; review separately |
| FIN-05 | 2 | 2 | Retain proposed L scope; review separately |
| MOD-03 | 2 | 2 | Retain proposed L scope; review separately |
| MOD-05 | 0 | 0 | Retain proposed L scope; review separately |

Counts are not acceptance scores. The original 2,192 Python cases not linked to the original question ledger include domain and engineering regressions; they are not necessarily orphan tests or failed requirements. The JSON preserves them and provides reverse links for original and supplemental evidence. Only D5b and selected core source were newly inspected; other recommendations rely on recorded bounded contracts and verified execution identities, not independent full test-source inspection. No new tests were executed.

## Decisions required from the maintainer

1. Approve or amend the existing F/L partition for a bounded foundational alpha; keep all original obligations and deferral rationales.
2. Decide whether existing optional domain modules may be distributed as explicitly experimental alpha resources, independently selectable and without a general coverage claim.
3. Review the bounded fixture recommendations and residuals; approval of scope does not certify requirements or approve every draft ADR. Record explicit decisions in a new commit-bound approval record after reviewing the original specifications.
4. Keep release authorisation withheld until remaining acceptance evidence, namespace completion and distribution verification are resolved.

## Installation

Add the two files in this ZIP under `docs/releases/`. No replacements, no deletion, no changes to ontology, constraints, README, existing ledgers, CI or locks. Suggested commit: `docs: reconcile foundational scope and semantic acceptance evidence`. Verify both workflows. A2 is namespace completion; A3 is distribution and final publication review. A1 semantic acceptance remains open until the maintainer decides and the remaining criteria are reconciled.

Sources: original `docs/specifications/requirements.md`, `scope_decisions.json`, `mixed-child-contracts.json`, `architecture_decisions.md`, `ontological_commitments.md`, `contextual_representation.md`, `engineering_governance.md`; exact CI artifacts from [Foundation #161](https://github.com/hichamelkaissi/effo/actions/runs/48679389613) and [Modular competency #2](https://github.com/hichamelkaissi/effo/actions/runs/48679389655). See ledger for blob IDs, exact case IDs and archive hashes.
