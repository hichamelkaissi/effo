# Alpha 11 acceptance reconciliation (Phase 1.3c)

Status: review evidence, not release authorisation. The three supplied CI archives were extracted and the unified report recomputed using `scripts.unified_evidence.combine`; exact equality and 122 input hashes were verified. 586 Python/SHACL passes, 78 OWL PASS entries; no failure, error or skip. No new execution claimed.

All 35 historical file-level references were classified: 30 have selected exact bounded execution links; 5 remain supporting pointers. None was a missing test selector. The original audit is unchanged. Of 249 passing regressions without direct CQ links, 1 have explicit requirement-review links in this supplementary matrix. The remainder remain regression evidence, not fabricated CQ coverage.

## Requirement dispositions

| ID | Technical disposition | Remaining action or rationale |
|---|---|---|
| SEM-01 | partial_pending_review | Approve the category identity/dependency and disjointness rationale; passing fixtures do not establish conceptual adequacy. |
| SEM-02 | partial_pending_review | Review carrier/content/act identity criteria and whether all original category distinctions are captured. |
| SEM-03 | partial_pending_review | Verify public canonical identifiers and review labels/definitions; Alpha 11 annotations are now tested. |
| SEM-04 | partial_pending_review | Complete property-wide semantic signature and characteristic review; synthetic inverse control is not a general finance predicate. |
| SEM-05 | partial_pending_review | Review four-state retrieval and open-world controls against missing-data policy; no missing fact implied. |
| SEM-06 | partial_pending_review | Review bounded five-role loan fixture; do not require later-stage contractual semantics. |
| SEM-07 | partial_pending_review | Review occurrence/claim distinction and formal non-collapse evidence; fixture does not certify every possible occurrence. |
| TMP-01 | partial_pending_review | Review event and attributed rating fixture coverage of instants and intervals. |
| TMP-02 | partial_pending_review | Review all six independent axes and audience-cutoff policy; source completeness is not inferred. |
| TMP-03 | partial_pending_review | Accept or revise explicit correction-family selection policy; recorded supersession cutoff tested. |
| TMP-04 | partial_pending_review | Review documented comparison policy, including partial dates, unknown/ongoing versus unbounded; prior SHACL skips now passed. |
| TMP-05 | partial_pending_review | Atemporal identity proxy is not a full theorem/publication fixture; verify the original theorem case. |
| SCI-01 | partial_pending_review | Review model-family, specification and application identity fixture; no unique-name assumption. |
| SCI-02 | partial_pending_review | Full variable, proof, equation and method dependency coverage not established. |
| PRV-01 | partial_pending_review | Review mandatory anchors and candidate/approved distinction; locator authentication is not claimed. |
| PRV-02 | partial_pending_review | Confirm multiple authors and version-specific contributor links against original criterion. |
| PRV-03 | partial_pending_review | Review independent conflicting source assessments; substantive truth adjudication not required. |
| PRV-04 | partial_pending_review | Review original attribution and independent extraction identity; recorded derivation lineage is not proof verification. |
| PRV-05 | partial_pending_review | Review distinct assessor, method and conclusion fixture; no trust calculus required. |
| EPI-01 | partial_pending_review | Review all applicable scientific uses, not merely a subset of roles; formal non-endorsement controls now passed. |
| EPI-02 | partial_pending_review | Confirm distinct target/assessor/method/scale coverage and non-aggregation; scalar fixtures alone do not establish every uncertainty representation. |
| EPI-03 | partial_pending_review | Review the consistent competing attributed claims fixture; formal controls now passed. |
| CTX-01 | partial_pending_review | Review complete applicable seven-component atomic view and explicit unsupported compound conversion. |
| CTX-02 | partial_pending_review | Review two scopes and independent sources; no global identity or scope-equivalence inference. |
| CTX-03 | partial_pending_review | Formal quoted positive and negative non-entailment now executed; review conjunction of competing claim records against original criterion. |
| CTX-04 | partial_pending_review | Confirm shape target coverage for atemporal and temporal statement types; general applicability reasoning not claimed. |
| CTX-05 | partial_pending_review | Review complete bounded grammar, invalid arity/cycles and ordered structural distinction. |
| CTX-06 | partial_pending_review | Review four record/query/non-entailment states against original criterion; formal controls now executed. |
| CTX-07 | partial_pending_review | Review bounded closure completeness, literal lexical form and independent assessments; no external expansion. |
| RDF-01 | partial_pending_review | Confirm supported graph round-trip of complete qualified record; arbitrary datasets not claimed. |
| RDF-02 | recommend_accept_tested_criterion | Independent Python/SHACL and HermiT reports present, including matching existential versus explicit cardinality controls. |
| RDF-04 | partial_pending_review | Review registry negative controls and quoted signature non-entailment; no external registry resolution. |
| MOD-01 | partial_pending_review | Review shared canonical IRI fixture; real domain modules remain later-stage. |
| MOD-02 | partial_pending_review | Review bridge import closure, pinned versions and undeclared import negative case. |
| MOD-04 | partial_pending_review | Review declared finite signature and migration decision when changed entailments detected; no general conservativity claim. |
| MOD-06 | partial_pending_review | Complete standards reuse decision and compatibility/licence review; no forced external imports. |
| QA-01 | recommend_accept_tested_criterion | OWL 2 DL production profile and out-of-profile rejection executed; configuration and versions recorded. |
| QA-02 | recommend_accept_tested_criterion | Production consistency and named-class satisfiability, plus deliberately inconsistent and unsatisfiable fixtures executed. |
| QA-03 | partial_pending_review | Review SHACL/Python targets and coverage of all applicable deliberate violations; 45 previous skips now passed. |
| QA-04 | partial_pending_review | Review all applicable manifest IDs and positive/negative cases; 13 child contracts remain bounded. |
| QA-05 | partial_pending_review | Review 109 controlled definitions and ownership plus canonical IRI resolution; annotation tests now passed. |
| QA-06 | partial_pending_review | Verify immutable version publication and migration documentation. |
| QA-07 | partial_pending_review | Complete transitive dependency/licence inventory and offline distribution verification. |
| QA-08 | partial_pending_review | Repeat in prescribed environment now evidenced; review remaining transitive reproducibility obligations. |
| QA-09 | partial_pending_review | Review individual mandatory requirement acceptance; indirect linked passes alone are insufficient. |
| QA-10 | partial_pending_review | Review integrated resource/literal assertion tests and target completeness against all mandatory contextual fields. |
| QA-11 | partial_pending_review | Review entailment regimes, consistency preconditions and duplicate query rows; all formal controls now passed. |

## Reference reconciliation

| CQ | Source file | Disposition | Exact cases |
|---|---|---|---|
| CQ-05 | SemanticBoundaries.java | bounded_execution_link | 2 |
| CQ-09 | SemanticBoundaries.java | bounded_execution_link | 2 |
| CQ-13 | SemanticBoundaries.java | bounded_execution_link | 4 |
| CQ-14 | SemanticBoundaries.java | bounded_execution_link | 4 |
| CQ-18 | SemanticBoundaries.java | supporting_pointer_only | 0 |
| CQ-21 | test_remediation_d5b.py | supporting_pointer_only | 0 |
| CQ-21 | EpistemicBoundaries.java | bounded_execution_link | 2 |
| CQ-22 | test_remediation_d5b.py | bounded_execution_link | 1 |
| CQ-22 | EpistemicBoundaries.java | bounded_execution_link | 2 |
| CQ-24 | CompetencyChecks.java | bounded_execution_link | 2 |
| CQ-31 | SemanticBoundaries.java | supporting_pointer_only | 0 |
| CQ-32 | SemanticBoundaries.java | bounded_execution_link | 2 |
| CQ-34 | SemanticBoundaries.java | bounded_execution_link | 2 |
| CQ-35 | test_remediation_d1.py | bounded_execution_link | 18 |
| CQ-51 | test_remediation_d4.py | bounded_execution_link | 7 |
| CQ-52 | test_competency_batch4.py | bounded_execution_link | 3 |
| CQ-52 | CompetencyChecks.java | bounded_execution_link | 3 |
| CQ-58 | SemanticBoundaries.java | supporting_pointer_only | 0 |
| CQ-60 | test_competency_batch4.py | bounded_execution_link | 3 |
| CQ-60 | test_remediation_d4.py | bounded_execution_link | 5 |
| CQ-62 | test_competency_batch4.py | bounded_execution_link | 1 |
| CQ-62 | CompetencyChecks.java | bounded_execution_link | 2 |
| CQ-63 | test_remediation_d4.py | bounded_execution_link | 5 |
| CQ-64 | CompetencyChecks.java | bounded_execution_link | 2 |
| CQ-65 | CompetencyChecks.java | bounded_execution_link | 3 |
| CQ-66 | CompetencyChecks.java | bounded_execution_link | 1 |
| CQ-67 | test_competency_batch4.py | bounded_execution_link | 3 |
| CQ-69 | test_remediation_d4.py | bounded_execution_link | 2 |
| CQ-72 | test_remediation_d5b.py | bounded_execution_link | 1 |
| CQ-72 | EpistemicBoundaries.java | bounded_execution_link | 8 |
| CQ-72 | SemanticBoundaries.java | supporting_pointer_only | 0 |
| CQ-73 | test_remediation_d5b.py | bounded_execution_link | 3 |
| CQ-73 | EpistemicBoundaries.java | bounded_execution_link | 2 |
| CQ-78 | SemanticBoundaries.java | bounded_execution_link | 3 |
| CQ-81 | CompetencyChecks.java | bounded_execution_link | 4 |

## Decision

Recommend technical acceptance of QA-01, QA-02 and RDF-02 for the tested original criteria, subject to maintainer review. The other 44 remain partial; this is not a finding of 44 implementation defects. All 47 remain uncertified. The 22 later-stage requirements and all 26 child contracts retain their original classifications. No external write or tag. Public namespace, immutable version resolution, complete dependency/licence inventory and maintainer approval remain outstanding. No production, test or workflow changes. Raw reports are retained alongside this review.
