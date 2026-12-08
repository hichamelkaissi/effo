# EFFO — Consolidated Architectural Remediation and Verification

**ID:** EFFO-REM-001  
**Version:** 0.2.0-draft  
**Status:** Conditional implementation readiness; baseline approval pending  
**Scope:** Phase 0.8.7; internal desk review and static traceability checks, not ontology certification.

## 1. Input baseline and verdict

Reviewed the six revised Markdown specifications and competency_manifest.json against architectural_audit.md (0.1.0-draft). Original specifications were also inspected for identifier preservation. The requirement-traceability-analysis guidance informed the distinction between documented design, test plans and execution evidence. No external ontology compatibility, OWL reasoning, SHACL conformance or executable competency suite was run in this review. Previous illustrative parsing results are not release evidence.

**Verdict:** A bounded experimental implementation is justified. Normative implementation remains conditional on maintainer approval of the F profile and foundational commitments, and resolution of the specification ambiguities below. No audit finding is certified closed; all 22 have a proposed disposition. No public validated ontology release is authorised.

## 2. Static verification results

| Check | Result |
|---|---|
| ORS F/L partition versus JSON | Identical: F=47, L=22, disjoint |
| CQ headings versus JSON question IDs and requirement lists | 83 questions; no requirement-list differences |
| Requirement-to-CQ mapping | 69/69 mapped; no unmapped requirements |
| Reverse traceability matrices in CQ and SRA Appendix A | 69 rows each; no mapping or scope differences against JSON |
| Per-question F/L requirement partition | No differences against ORS partition |
| Question profile totals | F=46, F+L=13, L=24 |
| Test execution evidence | 83 NOT_RUN; 83 null execution-evidence fields |
| Standards register | 23 candidates; not 23 validated imports |

These checks establish structural agreement, not adequacy of individual tests. Requirement identifier preservation: all 59 original IDs occur in the revision; all 69 original CQ IDs and 18 original OC IDs retained. The original documents remain unchanged.

## 3. Issue-by-issue disposition

D = design-level correction documented, approval and evidence outstanding; P = partial correction with a material specification or operational gap; L = explicitly later-profile capability, not closed. Severity is preserved from AUD-001. Owners below are proposed roles, not assigned individuals. For all rows the implementation maintainer owns execution, the ontology maintainer owns semantic decisions, and release reviewer verifies evidence. All test execution coverage remains unverified or unexecuted.

| Finding | Severity | Disposition | Revised source and evidence | Closure condition |
|---|---|---|---|---|
| AUD-01 | P0 | D | ORS CTX-02; CKR §§2,2.2 distinguish atom, scope and assertion | Approve structural identity; CQ-49/70 scope and multi-source fixtures |
| AUD-02 | P0 | D | OC §§4–5; CKR §6 role assignment | CQ-71 same proposition, different role, no truth entailment |
| AUD-03 | P0 | D | CKR §2.1 finite typed Boolean AST and truth conditions | Reject malformed arity and cycles; CQ-73/83 nested round-trip; no quantification claim |
| AUD-04 | P0 | P | CKR §3 modes, direction, signature, version; example registry omits explicit signature fields | Define normative registry schema and validation graph; CQ-74 wrong mode, direction, relative IRI and non-entailment |
| AUD-05 | P0 | P | OC §§2–3,9 partial hierarchy and identity; CKR QualifiedContent naming needs explicit link to Proposition | Approve minimal signature, align names, check satisfiability and countermodels |
| AUD-06 | P0 | P | CKR §5 comparison and snapshot contract; date-only example shape is not full temporal profile | Approve precision semantics, executable comparator and cutoff tests CQ-02–04/26–28/75–77 |
| AUD-07 | P0 | D | CKR §§2–3,6; EGS ENG-05 disables automatic projection | Consistent conflicting assertions fixture; reasoner must not entail base fact or negation |
| AUD-08 | P0 | P | ORS §9; JSON; EGS §9 matching partitions | Maintainer approves scope and per-requirement deferrals; split mixed tests |
| AUD-09 | P1 | D | CKR §9 reference query versus allowlisted closure | Implement link registry and full recovery; CQ-48/80 preserves literals, graph and record IDs |
| AUD-10 | P1 | P | CKR §§8–10 complete examples and candidate shapes | Full linked-node and untyped target coverage; approval, timestamp, grammar and registry negative fixtures |
| AUD-11 | P1 | L | CKR §7 executable mathematics contract; MAT-01–07 allocated L | Select typed expression language and operator dictionary; binding, dimensional and solver tests |
| AUD-12 | P1 | L | OC §4; CKR §7 comparison scope and evidence | Model comparison profile with parameter mappings; relaxation versus omission and necessity tests |
| AUD-13 | P1 | D | CKR §6 source, act, extraction and approval distinction | Missing anchor fails approval; independent extraction records and source version preserved |
| AUD-14 | P1 | D | CKR §6 typed assessment target, scale and method | Distinct uncertainty/score targets; no unjustified aggregation |
| AUD-15 | P1 | P | SRA §5.2 comparative desk review, OC-01 provisional choice | Approve minimal independent foundation; actual compatibility tests for any adopted import |
| AUD-16 | P1 | P | SRA §5.1, S17–23 comparison candidates | Verify exact artefacts, mappings and licences before reuse; no novelty claim |
| AUD-17 | P1 | P | EGS §§3,5,7–8 namespace, imports, licence and pinned tool policies | Namespace control, offline reproducibility, actual manifest and profile reports |
| AUD-18 | P1 | P | CQ §6, EGS §8.1 executable contract; JSON planning only | Resolve comparator wording; executable child test records, deliberate failures and raw reports |
| AUD-19 | P1 | D | EGS §7.1 bounded semantic regression | Baseline/candidate entailment comparisons, reviewed changes; no conservative-extension proof claim |
| AUD-20 | P2 | L | ORS FIN-01–05, EGS §9 domain boundary | Domain-specific lifecycle, accounting, regulatory and measurement adversarial fixtures |
| AUD-21 | P2 | L | OC-15, EGS §9 later causal profile | Intervention, confounding, identification and counterfactual semantics and tests |
| AUD-22 | P2 | L | RDF-03, CKR §12, EGS §9 adapter deferred | Reversible supported Neo4j projection and explicitly unsupported cases |

## 4. Remaining cross-document decisions

These are additional observations from the consolidated review, not silently applied amendments. Resolve in an approved architecture decision record (ADR) before implementing the affected normative components.

| ID | Evidence | Proposed resolution | Priority / verification |
|---|---|---|---|
| RT-01 | CQ §2 first defaults to unordered sets; later requires explicit set declaration; EGS §8.1 requires comparator | Require explicit comparator for every query; use bags when multiplicity matters, no implicit default | P0 test-contract decision; duplicate-row fixture |
| RT-02 | OC §2/§9 uses Proposition; CKR §§2,8–10 uses QualifiedContent | Approve single canonical class Proposition or explicit mapping of QualifiedContent to it; do not introduce two indistinguishable types | P0 category decision; vocabulary and satisfiability check |
| RT-03 | CKR §3 registry requires declared argument constraints, but example and DesignatorShape omit them | Define explicit signature fields and unrestricted marker; require pinned declaration source and semantic-direction validation; examples must satisfy normative schema | P0 registry decision; wrong-type and missing-signature negatives |
| RT-04 | CKR §5 supports offset-aware instants; §10 shape restricts recordedAt to xsd:date and explicitly labels itself an exact-date subprofile | Preserve illustrative shape as such; define normative F temporal record alternatives and granularity comparison. Reconcile CQ §2 imprecise cutoff wording with CKR PossibleInside versus Indeterminate | P0 temporal design and P1 full shapes; boundary/timezone tests |
| RT-05 | OC §3 mentions blank-node scope in atomic identity; CKR AtomicShape requires IRIs for resource arguments | Choose IRI-only canonical F atoms, with documented source blank-node mapping or explicit rejection; RDF lists may use blank nodes. Do not promise arbitrary RDF round-trip in F | P0 identity decision; rejected/normalised blank-node fixture |
| RT-06 | CKR §9 example query requires contentKind but §10 shape does not require it | Derive structural kind from validated constructor or require and validate consistency of contentKind; test missing and contradictory kinds | P1 retrieval/shape alignment |
| RT-07 | JSON deferral_reason is generic for deferred questions; EGS §9 requires requirement-specific rationale and intended capability | Add explicit per-L-requirement deferral records, approve F scope, split all 13 mixed questions | P0 scope decision; manifest validation |
| RT-08 | ORS §10 and CQ §8 retain earlier open-decision/next-revision wording after later documents were revised | Record approved decisions and supersession in ADR index; update stale wording only after approval | P1 documentation check |

## 5. Implementation readiness and evidence plan

1. Approve the bounded F scope and decide RT-01 through RT-05 and RT-07. Record category signature, canonical vocabulary, predicate schema and temporal policy. Until then, restrict work to disposable prototypes or draft implementations.
2. Build a local experimental RDF/OWL slice: entity/category hierarchy, relationship and role records, atomic and compound expression records, proposition/assertion distinction, temporal/contextual records, provenance, scientific roles, evidence and predicate registry. Use example.org namespace for fixtures only; no permanent namespace claim.
3. Pin parser, SHACL engine and OWL profile/reasoner tools. Keep ontology axioms, instance fixtures and shapes separate. Create import resolver and evidence directory. No external imports until compatibility and licensing are reviewed.
4. Split mixed CQs into stable child tests and add fixtures, exact expected results and executable commands. Test syntax, profile, consistency, class satisfiability, SHACL positive/negative, entailment/non-entailment, temporal comparator and scoped recovery independently. Link each run to fixture hash, commit and environment.
5. Close findings only against their actual evidence. Release only after applicable G1–G10 gates pass and deferred capabilities are disclosed. Internal review is not external expert validation.

## 6. Baseline fingerprint

SHA-256 values below identify the reviewed drafts, not approved release artefacts. No source file was altered in this review.

- `2e7002aa76a3d42c05621464132242515284e2434a2dfb4ebdbf2c578ea9c66a` — `requirements.md`
- `1a9051955878b0f892c187cde1f576893547eb41433d0ccd9385d32ab488f924` — `competency_questions.md`
- `df621aa579639b7efd36656c79c39813e384a49f18b9cdaa1d15bb5392fa9db0` — `competency_manifest.json`
- `4c46ba57b1c99f326c70e8ac82d285d590d24821cd30577ac2b51bbebad331f4` — `standards_reuse.md`
- `855869afb06dc67583063549687f3834eb26aa1b173ee03865fc05c868290e24` — `ontological_commitments.md`
- `5322a2e76d42f31402e78dd7648a075c7d7d567563c43fe14201cb10864719b2` — `contextual_representation.md`
- `a59f8a81114b49c39ae0344a0ccbb25caa8b10c3aaeae5fb6afe238c584e5263` — `engineering_governance.md`
- `e41b5511b79927e424e8b74a3a09dd58718f031117659a0c9725f0761e88a2f6` — `../architectural_audit.md`
