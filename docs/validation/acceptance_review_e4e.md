# E4e — Foundational acceptance review

Status: NO-GO for stable v0.1.0; draft scope and individual acceptance pending. No normative specifications or production axioms changed.

Basis: uploaded repository ZIP; SHA-256 and actual JUnit evidence in `acceptance-review-e4e.json` and `pytest-alpha10-e4e.xml`. Fresh 420 pass / 35 skip / 0 failures / 0 errors. Prior E3 370 pass / 66 OWL PASS entries is historical: 8 of 90 prior fingerprinted inputs changed; 4 added. All prior fingerprinted ontology and Java sources match, but current full execution is required.

## Requirement review (all 47 F)

Local counts are indirect question-linked passing cases, not independent requirement acceptance. Zero complete certifications are asserted. Actions are proposed closure work, not evidence of a new defect in every case.

| ID | Local linked passes | CQs | Group | Remaining acceptance action |
| --- | ---: | --- | --- | --- |
| CTX-01 | 8 | CQ-02, CQ-48, CQ-73, CQ-83 | B4 | Verify all seven atomic components on a complete linked assertion and explicit unsupported compound atomic projection, with original graph preserved. |
| CTX-02 | 30 | CQ-45, CQ-49, CQ-70 | B4 | Combine same atom/different scopes and shared qualified proposition/two independent sources with cardinality and identity controls. |
| CTX-03 | 17 | CQ-15, CQ-33, CQ-49, CQ-59, CQ-70, CQ-72, CQ-74 | B4 | Verify complete approved/provisional, hypothetical, contested and scoped records do not entail unconditional facts or negations; reuse formal controls where exact. |
| CTX-04 | 12 | CQ-26, CQ-28, CQ-50 | B4 | Review specified/unknown/not-applicable qualification checks for both temporal and atemporal record types and their linked shapes. |
| CTX-05 | 4 | CQ-73, CQ-83 | B4 | Verify declared grammar across each constructor, list integrity, cycles, arity and the distinct nested negation examples; reconcile ADR-06 legacy contentKind with Alpha10 meaning. |
| CTX-06 | 1 | CQ-72 | B4 | Join the explicit negation operand tree, denial, graph absence and logical non-entailment cases in a complete fixture, retaining consistent reasoner preconditions. |
| CTX-07 | 7 | CQ-48, CQ-80, CQ-83 | B4 | Review recovery boundary/property policy against all mandatory linked contexts; test complete positive and malformed boundary/assessment/lexical cases and declared graph-only limitations. |
| EPI-01 | 12 | CQ-18, CQ-35, CQ-47, CQ-71 | B3 | Review complete required role vocabulary and distinguish role, stance, structure and source status; test publication/role non-projection on the integrated fixture. |
| EPI-02 | 18 | CQ-37, CQ-46 | B3 | Verify extraction confidence, reliability, uncertainty and epistemic status with distinct targets/scales and no cross-scale aggregation. |
| EPI-03 | 2 | CQ-13, CQ-49 | B3 | Retain a complete conflicting attributed-claims fixture and verify consistency and non-projection in the same reasoning run. |
| MOD-01 | 1 | CQ-17 | B6 | Use two isolated synthetic domain extensions sharing one canonical foundation IRI without conflating domain classifications; actual banking/accounting modules remain L. |
| MOD-02 | 6 | CQ-60 | B6 | Verify locked local import graph and test representative synthetic bridge/import extension and rejected undeclared dependency. |
| MOD-04 | 1 | CQ-62, CQ-81 | B6 | Declare the finite baseline signature and expected changes, execute additive and changed-entailment comparisons; document migration decisions. |
| MOD-06 | 5 | CQ-63 | B6 | Review the SHOULD reuse assessment, actual external dependency inventory and compatibility evidence; document justified non-adoption where appropriate (do not add imports solely to meet a count). |
| PRV-01 | 10 | CQ-43, CQ-79 | B3 | Combine source version/locator approval negatives with candidate retrieval and full linked validation of approved claims. |
| PRV-02 | 2 | CQ-10, CQ-44 | B3 | Verify multiple contributor roles, source identifiers and publication/version metadata independently in one complete fixture. |
| PRV-03 | 19 | CQ-13, CQ-45 | B3 | Exercise two independently attributed supporting/challenging sources on one proposition and verify neither record nor disagreement is erased. |
| PRV-04 | 10 | CQ-19, CQ-79 | B3 | Exercise two extractions of one original act plus a derivation with identified inputs and versioned method; verify original attribution and separate activities. |
| PRV-05 | 22 | CQ-45, CQ-46, CQ-80 | B3 | Check two assessments of one assertion with distinct assessors, methods and conclusions separately from source metadata; recover both. |
| QA-01 | 0 | CQ-64 | B5 | Obtain current profile report with exact tool configuration; compare with E3 historical report. |
| QA-02 | 0 | CQ-65, CQ-66 | B5 | Obtain current HermiT consistency and named-class satisfiability report and negative controls. |
| QA-03 | 44 | CQ-67 | B5 | Execute complete current SHACL suite and review shape-target coverage for all mandatory linked record profiles, not just individual slices. |
| QA-04 | 4 | CQ-68, CQ-80 | B7 | Materialise scope-resolved executable contracts with fixture, expected bindings, regime and comparator; review positive/negative evidence, including mixed F children. |
| QA-05 | 1 | CQ-23 | B6 | Review released term annotation inventory and modelling rationale, including namespace resolution and approved ADRs. |
| QA-06 | 5 | CQ-62, CQ-69, CQ-81 | B6 | Prepare changelog and version/migration policy, verify immutable release identifiers and regression comparisons before tagging. |
| QA-07 | 5 | CQ-63 | B6 | Document exact external artefacts/tool versions, hashes, licences and import resolution; verify offline import closure and disclose incomplete tool dependency locks. |
| QA-08 | 4 | CQ-52, CQ-69 | B5 | Record exact environment and rerun complete suite; distinguish reasoning, graph validation and computation and verify evidence reproducibility. |
| QA-09 | 1 | CQ-68 | B7 | Approve scope/deferrals explicitly and adjudicate individual F requirements and child contracts against recorded evidence; do not set release_ready until resolved. |
| QA-10 | 46 | CQ-67, CQ-79 | B4 | Exercise integrated complete assertion validation across registry, resource/literal objects, mandatory contexts, provenance and independent assessments; verify invalid targets are rejected. |
| QA-11 | 5 | CQ-68, CQ-72, CQ-80 | B5 | Review consistent reasoner fixtures, absence vs non-entailment, set/bag/ordered comparison controls and actual evidence for each relevant regime. |
| RDF-01 | 16 | CQ-48, CQ-51, CQ-83 | B4 | Review supported RDF graph formats and lossless literal/list round-trip; run exact accepted profile cases on current snapshot. |
| RDF-02 | 44 | CQ-52, CQ-67 | B5 | Document and rerun separated current SHACL and OWL jobs, including explicit-data vs existential entailment controls. |
| RDF-04 | 45 | CQ-67, CQ-74 | B4 | Verify registry version/hash and all modes/directions/signatures with complete positive and negative fixtures and quoted-domain non-entailment. |
| SCI-01 | 5 | CQ-05, CQ-29, CQ-78 | B3 | Check distinct theory, model, family, two specifications and one application in an integrated identity/retrieval fixture. |
| SCI-02 | 33 | CQ-05, CQ-09, CQ-30, CQ-47, CQ-71, CQ-78 | B3 | Verify linked named components for each required scientific category (including proof as content), with contextual role retrieval and no truth projection; no theorem prover required. |
| SEM-01 | 1 | CQ-21 | B1 | Review the category identity/dependency and disjointness rationale against the actual signature; complete role/carrier/version counterexamples; retain permitted Event/Process overlap. |
| SEM-02 | 11 | CQ-01, CQ-21, CQ-71 | B1 | Add one integrated fixture with institution and role, proposition and two carriers, act and record; verify separate identity and no unintended equality. |
| SEM-03 | 3 | CQ-22, CQ-23, CQ-78 | B1 | Reconcile registry term annotations with ambiguity tests and verify public canonical IRI resolution; do not infer equality from labels. |
| SEM-04 | 1 | CQ-24, CQ-74 | B1 | Review declared property direction, domain/range and characteristics; extend the synthetic inverse controls to the declared relation occurrence profile. |
| SEM-05 | 1 | CQ-16 | B1 | Exercise missing value, explicit zero, explicit false and not-applicable as four distinct cases under the declared query and logical regimes. |
| SEM-06 | 2 | CQ-01, CQ-24, CQ-25 | B1 | Instantiate a synthetic multi-party relation with four independent role slots representing lender, borrower, obligation and currency; financial class semantics remain L. |
| SEM-07 | 1 | CQ-01 | B1 | Use the same multi-party fixture with an independently attributed proposition and assert the record/occurrence identity and participant preservation contracts. |
| TMP-01 | 2 | CQ-02 | B2 | Run a combined historical rating and event query with explicit validity instants/intervals and boundary expectations. |
| TMP-02 | 28 | CQ-03, CQ-04, CQ-27, CQ-75, CQ-76, CQ-77 | B2 | Run one integrated fixture for all six time axes and audience cutoffs; preserve possible/indeterminate results separately. |
| TMP-03 | 18 | CQ-04, CQ-44, CQ-77 | B2 | Join the E4a revision cases to a documented correction-vs-real-change fixture and verify original records and independent effective/recorded cutoffs. |
| TMP-04 | 20 | CQ-02, CQ-26, CQ-50, CQ-75 | B2 | Review ADR-04 comparison cases, including timezone, partial date, ongoing, unbounded and unknown endpoints; run combined boundary/shape controls. |
| TMP-05 | 2 | CQ-18, CQ-28 | B2 | Use an atemporal theorem with independently versioned and published source, validating its NotApplicable validity without copying publication date. |

## Mixed-scope children (26 planned)

No child is individually certified. Parent-level passing evidence remains indirect. F actions retain original obligations; L actions are draft deferrals, not waivers.

| Child | Requirements | Proposed acceptance action |
| --- | --- | --- |
| CQ-01-F-01 | SEM-02, SEM-06, SEM-07 | Synthetic multi-party occurrence with named role assignments, obligation/currency participants and independent attributed claim; validate direction and separation. |
| CQ-01-L-01 | FIN-01 | Financial loan creates obligation; debtor/creditor and financial semantics. |
| CQ-09-F-01 | SCI-02 | Retrieve context-specific necessary/sufficient role assignments and linked proof content without inferring truth. |
| CQ-09-L-01 | SCI-05 | Full derivation and mathematical framework; necessity/sufficiency semantics. |
| CQ-10-F-01 | PRV-02 | Retrieve source versions, contributor roles, dates and identifiers without equating coauthorship with model introduction. |
| CQ-10-L-01 | SCI-07 | Intellectual contribution/priority and supported model introduction. |
| CQ-13-F-01 | EPI-03, PRV-03 | Retrieve separate supporting/challenging attributed assessments of one proposition; no fact projection. |
| CQ-13-L-01 | SCI-08 | Full empirical study, method, uncertainty and identification links. |
| CQ-15-F-01 | CTX-03 | Verify historical validity cutoff and no unconditional present-applicability inference. |
| CQ-15-L-01 | FIN-05 | Jurisdiction, scope and exceptions for a regulatory rule. |
| CQ-17-F-01 | MOD-01 | Two synthetic extensions reuse one canonical resource IRI and preserve separate roles. |
| CQ-17-L-01 | MOD-03 | Actual banking/accounting concepts and justified equivalence mappings. |
| CQ-25-F-01 | SEM-06 | Retrieve all distinct participants/roles from synthetic multi-party occurrence without collapsing identities. |
| CQ-25-L-01 | FIN-01 | Actual financial contract semantics and domain fixtures. |
| CQ-30-F-01 | SCI-02 | Recover linked typed information content components in a model specification, including equations, variables, parameters and method links. |
| CQ-30-L-01 | MAT-01 | Full mathematical structure and semantic expression reconstruction. |
| CQ-33-F-01 | CTX-03 | Retrieve explicit applicability qualifications, specification/application and contextual limitation roles without projecting success. |
| CQ-33-L-01 | SCI-04 | Intended use versus demonstrated application and applicability reasoning. |
| CQ-35-F-01 | EPI-01 | Keep recorded role, stance and qualification distinct; preserve conditional recommendation without projecting observed fact. |
| CQ-35-L-01 | SCI-06 | Complete descriptive/positive/normative/methodological content semantics. |
| CQ-37-F-01 | EPI-02 | Retrieve separate assessment targets, assessors, methods and scales for estimate uncertainty; no automatic aggregation. |
| CQ-37-L-01 | SCI-08 | Full empirical estimate, identification and statistical interval semantics. |
| CQ-59-F-01 | CTX-03 | Retrieve temporal and explicit applicability qualification; unknown eligibility is not false or true. |
| CQ-59-L-01 | FIN-05 | Institution-specific jurisdiction, authority, eligibility and exceptions. |
| CQ-78-F-01 | SCI-01, SCI-02, SEM-03 | Preserve distinct named specifications and contextual assumptions despite same label; no inferred equality. |
| CQ-78-L-01 | SCI-03 | Supported conditional equivalence or alternative formulation comparison. |

## Competency-question review (59 F/F+L)

Original ledger residuals reproduced verbatim in JSON. Prior E3 formal evidence remains historical even where ledger wording says pending. No question-level completion promoted.

| Question | Profile | Local passes | Remaining per ledger |
| --- | --- | ---: | --- |
| CQ-01 | F+L | 1 | Synthetic role identifiers and independent stance only; financial creation relation, loan semantics and formal non-entailment outstanding. |
| CQ-02 | F | 2 | Full original contract and all required verification methods remain to be assessed. |
| CQ-03 | F | 5 | Public availability independent of publication; synthetic source, not rating-specific. |
| CQ-04 | F | 15 | Local snapshot and revision values; publication-specific availability and economic observation identity still outstanding. E4a adds graph-wide correction validation, iterative ancestry, merge and cutoff controls; full original contract review remains pending. |
| CQ-05 | F | 3 | Full original contract and all required verification methods remain to be assessed. E4b strengthens the bounded record profile; original full acceptance remains pending. |
| CQ-09 | F+L | 2 | Result-specific recorded necessary conditions; proof artefact and formal non-entailment outstanding. E4b strengthens the bounded record profile; original full acceptance remains pending. |
| CQ-10 | F+L | 1 | Publication date and separate attribution/coauthorship; other contribution and formal non-entailment outstanding. |
| CQ-13 | F+L | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-15 | F+L | 1 | Temporal exclusion only; regulatory jurisdiction and formal non-projection outstanding. |
| CQ-16 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-17 | F+L | 1 | Shared IRI and distinct contextual role records only; real domain modules, accounting semantics and formal non-entailment outstanding. |
| CQ-18 | F | 1 | Explicit role and date retrieval; complete provenance fixture and formal non-entailment outstanding. |
| CQ-19 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-21 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-22 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-23 | F | 1 | Nonblank annotation checks; shared release validator and canonical IRI resolution outstanding. |
| CQ-24 | F | 0 | Synthetic inverse property, not actual loan pattern; CI execution pending. |
| CQ-25 | F+L | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-26 | F | 9 | Unknown, unbounded, ongoing observation and imprecise cutoff tested; explicit year granularity and full retrieval outstanding. |
| CQ-27 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-28 | F | 1 | Independent publication and validity axes on synthetic retrieval slice; complete theorem and provenance validation outstanding. |
| CQ-29 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-30 | F+L | 19 | Linked mathematical expression and symbol; full equation/parameter/method reconstruction outstanding. E4b strengthens the bounded record profile; original full acceptance remains pending. |
| CQ-33 | F+L | 1 | Application specification and limitation role; intended problem, conditions and formal non-entailment outstanding. |
| CQ-35 | F+L | 1 | Bounded curated content kinds and conditional objective references implemented. Full objective semantics, provenance of classification, complete epistemic roles and formal CI evidence remain open. SCI-06 remains later scope. D2 adds bounded graph recovery; named graph membership, full applicability conditions, boundary class evidence and full profile validation remain outstanding. |
| CQ-37 | F+L | 1 | Point estimate, dataset, method and target; interval and identification assumptions outstanding. |
| CQ-43 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-44 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-45 | F | 18 | Full original contract and all required verification methods remain to be assessed. |
| CQ-46 | F | 17 | Typed targets and missing numeric reliability; confidence interval, explicit unknown state and cross-scale aggregation policy outstanding. |
| CQ-47 | F | 1 | Assumption/hypothesis roles on shared proposition; observation, theorem, forecast, regulation, counterfactual and complete stance checks outstanding. |
| CQ-48 | F | 2 | Full original contract and all required verification methods remain to be assessed. D2 adds bounded graph recovery; named graph membership, full applicability conditions, boundary class evidence and full profile validation remain outstanding. |
| CQ-49 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-50 | F | 2 | Full original contract and all required verification methods remain to be assessed. D2 adds bounded graph recovery; named graph membership, full applicability conditions, boundary class evidence and full profile validation remain outstanding. |
| CQ-51 | F | 11 | Verified Turtle export via N-Triples subset for five adversarial lexical forms; general Turtle ingestion, dataset round-trip and integration with future exporters outstanding. D2 adds bounded graph recovery; named graph membership, full applicability conditions, boundary class evidence and full profile validation remain outstanding. |
| CQ-52 | F | 0 | Matched existential/explicit-cardinality synthetic controls; both CI jobs pending. |
| CQ-59 | F+L | 1 | Temporal component only; jurisdiction, eligibility and exception semantics outstanding. |
| CQ-60 | F | 6 | Foundational dependency graph only; pinned import declarations and domain modules outstanding. |
| CQ-62 | F | 1 | Synthetic additive extension only; sampled semantic check pending CI, not conservative-extension proof. |
| CQ-63 | F | 5 | Local-only import guard; candidate standards inventory, licence review, mapping tests and approved external imports outstanding. |
| CQ-64 | F | 0 | Positive and negative profile controls pending CI. |
| CQ-65 | F | 0 | Unsatisfiable named class control pending CI. |
| CQ-66 | F | 0 | Inconsistent ABox control pending CI. |
| CQ-67 | F | 44 | Generic explicit cardinality and focus-node report only; complete assertion validation outstanding; CI pending. |
| CQ-68 | F | 1 | Scope and mapping integrity only; applicable test-level requirement mapping and executed evidence audit outstanding. |
| CQ-69 | F | 4 | Same-version byte change guard; persistent version inventory, changelog, deprecation, migration and replay of released environments outstanding. |
| CQ-70 | F | 11 | Full original contract and all required verification methods remain to be assessed. E4b strengthens the bounded record profile; original full acceptance remains pending. |
| CQ-71 | F | 9 | Full original contract and all required verification methods remain to be assessed. E4b strengthens the bounded record profile; original full acceptance remains pending. |
| CQ-72 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-73 | F | 1 | Distinct nested expressions, valid operators, malformed arity and cycle; formal non-entailment outstanding. |
| CQ-74 | F | 1 | Object-mode guards and explicit non-materialisation; data/membership modes covered by existing regression tests; formal non-entailment outstanding. |
| CQ-75 | F | 7 | Full original contract and all required verification methods remain to be assessed. |
| CQ-76 | F | 1 | Full original contract and all required verification methods remain to be assessed. |
| CQ-77 | F | 16 | Full original contract and all required verification methods remain to be assessed. E4a adds graph-wide correction validation, iterative ancestry, merge and cutoff controls; full original contract review remains pending. |
| CQ-78 | F+L | 1 | Explicit graph identity and role isolation; formal non-entailment outstanding. |
| CQ-79 | F | 9 | Python validation of candidate versus approved missing anchors; shape-level equivalent and retrieval contract outstanding. |
| CQ-80 | F | 3 | Full original contract and all required verification methods remain to be assessed. D2 adds bounded graph recovery; named graph membership, full applicability conditions, boundary class evidence and full profile validation remain outstanding. |
| CQ-81 | F | 0 | Bounded changed-entailment detection pending CI; migration governance not enforced. |
| CQ-83 | F | 3 | Ground explicit graph atomic interface guard and independent full graph export; complete contextual recovery, approved-record validation and broader expression profiles outstanding. D2 adds bounded graph recovery; named graph membership, full applicability conditions, boundary class evidence and full profile validation remain outstanding. |

## Ten gates

| Gate | Status | Remaining action |
| --- | --- | --- |
| G1 | LOCAL_PARTIAL | Local parser/dependency tests passed; refresh full closure/ownership report. |
| G2 | HISTORICAL_PASS_CURRENT_PENDING | E3 passed; obtain E4d formal report. |
| G3 | HISTORICAL_PASS_CURRENT_PENDING | E3 passed; obtain E4d formal report. |
| G4 | HISTORICAL_PASS_CURRENT_PENDING | 35 local skips; obtain strict current CI, review target coverage. |
| G5 | PARTIAL | Approve and execute 13 F child contracts; review original 46 F contracts and individual requirements. |
| G6 | PARTIAL | Refresh formal report and finish integrated identity/quoted-content controls. |
| G7 | PARTIAL | F temporal contracts remain; advanced mathematical requirements L; document bounded optional implemented profiles. |
| G8 | PARTIAL | Complete declared graph recovery and RDF exchange acceptance; Neo4j is L. |
| G9 | PARTIAL | Current complete reports, exact dependency/licence evidence, offline closure and environment record. |
| G10 | PARTIAL | Approve scope/ADRs, reconcile docs, version and changelog, namespace and licence review. |

## Closure work sequence

B1 category/role and multi-party identity; B2 integrated temporal cases; B3 scientific/provenance/epistemic records; B4 contextual grammar/recovery/registry; B5 fresh strict CI and formal evidence; B6 modularity, standards, namespace and release documentation; B7 scope approval and requirement-level acceptance. Run B5 on the current snapshot now and again after changes. Batch labels organise acceptance actions, not new scope requirements.

The 22 L requirements retain the existing deferral rationale and capability profile in the JSON. This report does not approve them. No stable release should be tagged on the basis of this review alone.

## Maintainer decision pending

Review ADR-01–08 and scope_decisions.json. Approve or amend the foundational boundary and the explicit L deferrals; record dated approval in a subsequent decision record. Approval of scope is not approval of implementation or release.

## Limitations

This is a requirement-by-requirement traceability and residual-action review based on original acceptance text, existing ledger, source/configuration spot checks and fresh local execution. It is not a complete semantic re-review of every test body or external dependency, and it does not independently authenticate prior CI. Local Maven/PySHACL are unavailable. No new implementation code or tests are introduced. Original requirements, child status NOT_RUN and release safeguard are unchanged.
