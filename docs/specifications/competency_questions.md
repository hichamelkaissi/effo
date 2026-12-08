# EFFO — Competency Questions and Expected Answers

| Field | Value |
| --- | --- |
| Document ID | EFFO-CQ-001 |
| Version | 0.2.0-draft |
| Status | Draft for review; tests not executed |
| Companion | [EFFO-ORS-001](requirements.md), version 0.2.0-draft |
| Repository path | `docs/specifications/competency_questions.md` |

## 1. Purpose

This document operationalises the requirements specification through competency questions and acceptance scenarios. It preserves CQ-01–CQ-69 and extends their expected behaviours into concrete, synthetic fixtures. Questions define required capabilities, not final class names, properties or ontology commitments. All entities, dates, models, rules and numerical values in fixtures are hypothetical unless expressly stated otherwise.

## 2. Test protocol

Each fixture is isolated unless a test explicitly requires multiple modules or records. The expected answer is evaluated against the fixture, not against an unrestricted world knowledge base. An empty query result is not a proof of falsity. Non-entailment is checked with a consistent ontology under the selected semantics. Explicit record validation operates on the declared data graph and entailment configuration. An out-of-scope or unknown context is not an error unless a specific shape requires it.

| Code | Test method |
| --- | --- |
| Q | SPARQL retrieval; compare expected bindings and exclusion cases |
| E | Logical entailment, satisfiability or consistency check |
| N | Non-entailment; confirm forbidden proposition is not logically entailed |
| V | Shape, profile, metadata or governance validation, with failing fixtures |
| C | External mathematical or dimensional computation |
| R | Round-trip, integration or regression test |

For Q tests, compare unordered result sets unless ordering is explicitly required. For N tests, absence of an asserted triple is insufficient: test entailment under the chosen profile. For C tests, record units, assumptions, tolerances and implementation. For R tests, use RDF graph isomorphism where applicable and compare semantic invariants for lossy projections. Date-only validity intervals in these fixtures are half-open [start,end). Timezone-aware instants are compared after normalisation; imprecise bounds yield indeterminate comparisons when the possible dates straddle the cutoff. These are proposed fixture contracts pending the revised temporal specification. Q tests use set comparison only when explicitly declared; use bag comparison for evidence multiplicity. Record the graph selection, entailment regime, consistency precondition and expected bindings separately for each executable case.

## 3. Competency questions

The first 20 identifiers follow the starter questions in the ORS. Subsequent identifiers extend coverage. Each row below is a prospective test specification; no results are claimed.

### CQ-01 — Who owes whom under a particular loan?

**Category:** Economic reality  
**Requirements:** SEM-02, SEM-06, FIN-01  , SEM-07
**Verification:** Q, N

- Fixture: Loan L creates obligation O; A is creditor, B debtor.
- Expected: O: debtor B, creditor A; L creates O.
- Negative case / prohibited behaviour: Reverse creditor and debtor or identify loan with obligation.
- Remediation acceptance case: The loan occurrence and an attributed proposition about it have distinct identifiers; retain participant roles independently of assertion stance.

### CQ-02 — What was a bank’s rating on a given date?

**Category:** Time  
**Requirements:** TMP-01, CTX-01, TMP-04  
**Verification:** Q

- Fixture: A has rating AAA during [2024-01-01, 2025-01-01), AA during [2025-01-01, 2026-01-01).
- Expected: On 2024-12-31: AAA; on 2025-01-01: AA.
- Negative case / prohibited behaviour: Return both as simultaneously applicable in the same rating context.

### CQ-03 — What rating information was publicly available at that date?

**Category:** Time  
**Requirements:** TMP-02  
**Verification:** Q, N

- Fixture: Rating AA valid from 2025-01-01 but published 2025-01-03; no earlier disclosure recorded.
- Expected: As of 2025-01-02, AA is not in the publicly available information set; actual rating may be AA.
- Negative case / prohibited behaviour: Use later publication in an earlier information set.

### CQ-04 — What value was originally reported and what was later revised?

**Category:** Time  
**Requirements:** TMP-03, TMP-02  
**Verification:** Q, N

- Fixture: 2024 GDP estimate 100 published 2025-02-01, revised to 102 on 2025-04-01 for same reference period.
- Expected: Original 100, revised 102, revision link and dates; as known in March: 100.
- Negative case / prohibited behaviour: Treat revision as real GDP growth from 100 to 102.

### CQ-05 — What assumptions does a particular option-pricing specification impose?

**Category:** Science  
**Requirements:** SCI-01, SCI-02  
**Verification:** Q, N

- Fixture: Model family M has specification S1 with constant volatility and S2 with stochastic volatility.
- Expected: S1 returns constant volatility; S2 returns stochastic volatility.
- Negative case / prohibited behaviour: Propagate S1 assumption to every member of M.

### CQ-06 — Which models relax constant volatility?

**Category:** Science  
**Requirements:** SCI-03  
**Verification:** Q, N

- Fixture: Specification S2 explicitly relaxes assumption A of S1; S3 merely cites S1.
- Expected: Return S2 and its relation to A.
- Negative case / prohibited behaviour: Return S3 based solely on citation.

### CQ-07 — Under which conditions do two model formulations coincide?

**Category:** Science  
**Requirements:** SCI-03, MOD-03  
**Verification:** Q, N

- Fixture: S2 reduces to S1 under parameter restriction theta=0.
- Expected: Return conditional equivalence and theta=0.
- Negative case / prohibited behaviour: Infer unconditional identity or owl:sameAs.

### CQ-08 — What is the intended use of a model and where has it actually been applied?

**Category:** Science  
**Requirements:** SCI-04  
**Verification:** Q, N

- Fixture: M intended for valuation; application X uses M on dataset D; proposed stress test Y has not been performed.
- Expected: Valuation is an intended use; X is documented; Y is proposed.
- Negative case / prohibited behaviour: Classify Y as completed or empirically validated.

### CQ-09 — Which assumptions are needed for a particular theorem?

**Category:** Science  
**Requirements:** SCI-02, SCI-05  
**Verification:** Q, N

- Fixture: Theorem T depends on A1 and A2; proof P establishes T; model also assumes A3.
- Expected: Return A1, A2 and P as recorded dependencies; A3 is not a recorded theorem dependency.
- Negative case / prohibited behaviour: Infer T unconditionally or infer all model assumptions are necessary.

### CQ-10 — Who introduced a model and where was it published?

**Category:** Science  
**Requirements:** SCI-07, PRV-02  
**Verification:** Q, N

- Fixture: P published 2001; authors A and B; contribution C attributes introduction of M to A; B has another contribution.
- Expected: Return P, 2001, both authors and recorded introduction attribution to A.
- Negative case / prohibited behaviour: Infer every coauthor originated every idea.

### CQ-11 — Do two expressions using the same symbol represent the same quantity?

**Category:** Mathematics  
**Requirements:** MAT-01, MAT-02  
**Verification:** Q, N

- Fixture: r in S1 denotes interest rate; r in S2 denotes return.
- Expected: Two distinct symbol bindings and meanings.
- Negative case / prohibited behaviour: Merge quantities based on typography.

### CQ-12 — Can a monetary amount be added directly to a probability?

**Category:** Mathematics  
**Requirements:** MAT-03, MAT-05  
**Verification:** V, C

- Fixture: Expression adds GBP 100 to probability 0.2.
- Expected: Invalid ordinary dimensional addition.
- Negative case / prohibited behaviour: Accept expression because both operands are numeric.

### CQ-13 — Which studies support or challenge a hypothesis?

**Category:** Evidence  
**Requirements:** SCI-08, PRV-03, EPI-03  
**Verification:** Q, N

- Fixture: H supported by finding F1 from P1; challenged by F2 from P2; methods differ.
- Expected: Return both findings, respective methods and sources.
- Negative case / prohibited behaviour: Assert H and its negation as accepted facts.

### CQ-14 — Does a correlation establish causation?

**Category:** Evidence  
**Requirements:** EPI-04  
**Verification:** N

- Fixture: X associated with Y; Y associated with Z; no causal evidence.
- Expected: Association only; no causal entailment.
- Negative case / prohibited behaviour: Infer X causes Y or Z.

### CQ-15 — Does an expired rule still apply today?

**Category:** Economic reality  
**Requirements:** CTX-03, FIN-05  
**Verification:** Q, N

- Fixture: Rule R valid [2024-01-01, 2025-01-01), query as of 2025-02-01 in its jurisdiction.
- Expected: R is historical, not effective on query date.
- Negative case / prohibited behaviour: Assert current applicability from existence of R.

### CQ-16 — Is the absence of a reported liability evidence that it equals zero?

**Category:** Foundations  
**Requirements:** SEM-05  
**Verification:** Q, N

- Fixture: Entity A has no recorded liability value; B explicitly reports zero.
- Expected: A unknown; B zero.
- Negative case / prohibited behaviour: Impute zero to A.

### CQ-17 — Can banking and accounting refer to the same obligation?

**Category:** Modularity  
**Requirements:** MOD-01, MOD-03  
**Verification:** Q, N

- Fixture: Both modules reference obligation O; accounting records asset and liability classifications from opposite perspectives.
- Expected: Same obligation IRI; distinct perspective-specific records.
- Negative case / prohibited behaviour: Merge asset and liability classifications.

### CQ-18 — Does a published assumption become an observed fact?

**Category:** Science  
**Requirements:** EPI-01, TMP-05  
**Verification:** Q, N

- Fixture: A is a model assumption stated in publication P dated 2001.
- Expected: A remains an assumption; 2001 is publication metadata.
- Negative case / prohibited behaviour: Infer A is observed or economically valid from 2001.

### CQ-19 — Can we trace an inferred assertion back to its premises?

**Category:** Evidence  
**Requirements:** PRV-04  
**Verification:** Q, N

- Fixture: Inference I derived assertion C from A and B using rule R.
- Expected: Retrieve A, B, R and derived status.
- Negative case / prohibited behaviour: Label C as directly reported by source.

### CQ-20 — Is an extracted relation part of the approved ontology?

**Category:** Modularity  
**Requirements:** MOD-05  
**Verification:** Q, N

- Fixture: Candidate predicate P proposed from passage; canonical predicate Q approved.
- Expected: P candidate; Q approved.
- Negative case / prohibited behaviour: Promote P automatically.

### CQ-21 — What kind of thing is each object?

**Category:** Foundations  
**Requirements:** SEM-01, SEM-02  
**Verification:** Q, N

- Fixture: Bank A, lender role R, loan L, report D are explicitly typed.
- Expected: Return four distinct categories and their links.
- Negative case / prohibited behaviour: Identify report with loan.

### CQ-22 — Are identical labels sufficient for identity?

**Category:** Foundations  
**Requirements:** SEM-03  
**Verification:** Q, N

- Fixture: Two legal entities named Alpha with different verified identifiers.
- Expected: Two distinct entities.
- Negative case / prohibited behaviour: Merge on label alone.

### CQ-23 — Can a canonical term be identified and understood?

**Category:** Foundations  
**Requirements:** SEM-03, QA-05  
**Verification:** V

- Fixture: Term T has stable IRI, label and definition; candidate U lacks definition.
- Expected: T passes annotation checks; U fails release check.
- Negative case / prohibited behaviour: Accept U as a released term.

### CQ-24 — What is the direction of a relationship?

**Category:** Foundations  
**Requirements:** SEM-04, SEM-06  
**Verification:** E, N

- Fixture: A lends to B under L; inverse borrower relation defined for this pattern.
- Expected: B borrows from A under L.
- Negative case / prohibited behaviour: Infer B lends to A.

### CQ-25 — Can a multi-party contract retain all roles?

**Category:** Foundations  
**Requirements:** SEM-06, FIN-01  
**Verification:** Q, N

- Fixture: Contract L has lender A, borrower B, guarantor C, currency GBP.
- Expected: Retrieve three participants with roles and GBP.
- Negative case / prohibited behaviour: Treat guarantor as borrower without evidence.

### CQ-26 — Is an unknown end date the same as an ongoing interval?

**Category:** Time  
**Requirements:** TMP-04, CTX-04  
**Verification:** Q, N

- Fixture: Record A has unknown end; B explicitly ongoing; C has year-only precision.
- Expected: Return three distinct temporal states/precision.
- Negative case / prohibited behaviour: Assign a fabricated date or assume A ongoing.
- Remediation acceptance case: Test finite endpoint equality, unknown versus unbounded versus ongoing end, UTC-equivalent instants and a partial month straddling a cutoff. Expected: correct boundary results and explicit indeterminate status where comparison is undecidable.

### CQ-27 — When was a historical observation recorded locally?

**Category:** Time  
**Requirements:** TMP-02  
**Verification:** Q

- Fixture: Observation references 2024-12-31, published 2025-02-01, ingested 2025-02-03.
- Expected: Return all three dates separately.
- Negative case / prohibited behaviour: Treat ingestion as public availability.

### CQ-28 — Can an atemporal theorem have a publication date without a validity interval?

**Category:** Time  
**Requirements:** TMP-05, CTX-04  
**Verification:** Q, V

- Fixture: T proved in publication P dated 2001; no economic validity interval applicable.
- Expected: Publication year 2001; validity not applicable.
- Negative case / prohibited behaviour: Require a validity start date for T.

### CQ-29 — Can model family, specification and application be distinguished?

**Category:** Science  
**Requirements:** SCI-01  
**Verification:** Q, N

- Fixture: Family M contains S1 and S2; application X uses S2.
- Expected: Return M, S1, S2, X as separate objects and links.
- Negative case / prohibited behaviour: Identify X with M.

### CQ-30 — Can the mathematical structure of a model be reconstructed?

**Category:** Science  
**Requirements:** SCI-02, MAT-01  
**Verification:** Q, N

- Fixture: S has assumptions A, equation E, variables x and y, parameter k and method U.
- Expected: Retrieve each with its relationship to S.
- Negative case / prohibited behaviour: Treat parameter k as an observed value.

### CQ-31 — Is a special case necessarily equivalent to its general model?

**Category:** Science  
**Requirements:** SCI-03, MOD-03  
**Verification:** Q, N

- Fixture: S1 is a special case of S2 under restriction R.
- Expected: Return direction and restriction.
- Negative case / prohibited behaviour: Infer unrestricted equivalence.

### CQ-32 — Can alternative formulations be related without merging them?

**Category:** Science  
**Requirements:** SCI-03  
**Verification:** Q, N

- Fixture: S1 and S2 are alternative formulations with different representations; equivalence not established.
- Expected: Return alternative-formulation link.
- Negative case / prohibited behaviour: Infer mathematical equivalence.

### CQ-33 — Can intended application and model limitations be retrieved together?

**Category:** Science  
**Requirements:** SCI-04, CTX-03  
**Verification:** Q, N

- Fixture: M intended for problem P under condition C; documented limitation L.
- Expected: Return P, C and L.
- Negative case / prohibited behaviour: Claim universal applicability.

### CQ-34 — Does a sufficient assumption imply necessity?

**Category:** Science  
**Requirements:** SCI-05  
**Verification:** Q, N

- Fixture: Theorem T established under sufficient condition C only.
- Expected: Return C as sufficient; necessity unknown.
- Negative case / prohibited behaviour: Infer C necessary.

### CQ-35 — Can positive and normative statements be separated?

**Category:** Science  
**Requirements:** SCI-06, EPI-01  
**Verification:** Q, N

- Fixture: Claim A describes measured employment; B recommends a policy conditional on welfare objective W.
- Expected: Return descriptive A and normative B with W.
- Negative case / prohibited behaviour: Treat B as empirical observation.

### CQ-36 — Does citing a paper establish endorsement or intellectual priority?

**Category:** Science  
**Requirements:** SCI-07  
**Verification:** Q, N

- Fixture: P2 cites P1 critically; neither priority nor derivation recorded.
- Expected: Return citation and critical context.
- Negative case / prohibited behaviour: Infer endorsement, derivation or priority.

### CQ-37 — What is the context of an empirical estimate?

**Category:** Science  
**Requirements:** SCI-08, EPI-02  
**Verification:** Q, N

- Fixture: Study S estimates effect 0.2 with interval [0.1,0.3], dataset D, method M and identification condition C.
- Expected: Return estimate, interval, D, M, C.
- Negative case / prohibited behaviour: Treat estimate as exact universal theorem.

### CQ-38 — Can different symbols denote the same quantity?

**Category:** Mathematics  
**Requirements:** MAT-01, MAT-02  
**Verification:** Q

- Fixture: x and y in distinct specifications explicitly bind to quantity Q.
- Expected: Return Q for both without merging symbol tokens.
- Negative case / prohibited behaviour: Infer different meanings merely from notation.

### CQ-39 — Can currencies and units be distinguished?

**Category:** Mathematics  
**Requirements:** MAT-03  
**Verification:** Q, C

- Fixture: 100 GBP and 100 USD; no conversion rate supplied.
- Expected: Separate amounts; conversion required for aggregation.
- Negative case / prohibited behaviour: Sum to 200 GBP.

### CQ-40 — Can types of mathematical expressions be distinguished?

**Category:** Mathematics  
**Requirements:** MAT-04  
**Verification:** Q

- Fixture: Fixtures contain an accounting identity, definition, model equation, inequality, optimisation problem and stochastic relation.
- Expected: Return each recorded expression type.
- Negative case / prohibited behaviour: Treat every equality as empirical law.

### CQ-41 — Can a scoped numerical constraint be checked?

**Category:** Mathematics  
**Requirements:** MAT-05  
**Verification:** V, C

- Fixture: Simplified probability model requires p in [0,1]; p=0.3 and p=1.2.
- Expected: 0.3 passes; 1.2 fails.
- Negative case / prohibited behaviour: Apply probability constraint to arbitrary interest rates.

### CQ-42 — Can a mathematical expression be exchanged without losing structure?

**Category:** Mathematics  
**Requirements:** MAT-06  , MAT-07
**Verification:** R

- Fixture: Expression x+y with locally scoped variable identifiers encoded using candidate mathematical format.
- Expected: Round trip preserves operator and bindings.
- Negative case / prohibited behaviour: Retain only a display string while claiming structural equivalence.
- Remediation acceptance case: For declared executable subset test typed operators, scoped proof, dimension mismatch and numerical tolerance; unsupported stochastic operators must be explicitly flagged, not approximated silently.

### CQ-43 — Where exactly did a claim originate?

**Category:** Evidence  
**Requirements:** PRV-01  
**Verification:** Q, V

- Fixture: Claim C extracted from document D, version 2, section 3, paragraph 4.
- Expected: Return source and locator.
- Negative case / prohibited behaviour: Invent page number absent from source.

### CQ-44 — Can multiple contributors and publication versions be tracked?

**Category:** Evidence  
**Requirements:** PRV-02, TMP-03  
**Verification:** Q

- Fixture: P v1 and v2 have recorded contributors and dates; v2 corrects v1.
- Expected: Return versions, respective contributor roles and dates.
- Negative case / prohibited behaviour: Overwrite v1 or attach v2 authorship to v1 without evidence.

### CQ-45 — Can evidence records refer to the same proposition?

**Category:** Evidence  
**Requirements:** PRV-03, CTX-02  , PRV-05
**Verification:** Q, R

- Fixture: Two independent source assertions A1 and A2 refer to proposition P.
- Expected: One P, two assertions and distinct evidence.
- Negative case / prohibited behaviour: Collapse sources into one assertion.
- Remediation acceptance case: Two assessments of the same assertion by distinct assessors retain their method, target and conclusion independently of source metadata.

### CQ-46 — Can uncertainty types be kept separate?

**Category:** Evidence  
**Requirements:** EPI-02  , PRV-05
**Verification:** Q, N

- Fixture: Extraction confidence 0.98; statistical confidence interval [0.1,0.3]; source reliability unknown.
- Expected: Return distinct values and unknown reliability.
- Negative case / prohibited behaviour: Interpret 0.98 as probability claim is true.
- Remediation acceptance case: Quantitative assessments carry assessor, method, target and scale; no aggregation of incomparable scales.

### CQ-47 — Can epistemic categories be queried?

**Category:** Evidence  
**Requirements:** EPI-01  , SCI-02
**Verification:** Q, N

- Fixture: Fixtures contain observation, definition, assumption, hypothesis, theorem, forecast, regulatory statement and counterfactual.
- Expected: Return distinct recorded categories.
- Negative case / prohibited behaviour: Treat forecast as realised observation.
- Remediation acceptance case: Represent assumption and hypothesis as contextual roles, not disjoint intrinsic content classes; distinguish stance from structural type.

### CQ-48 — Can all applicable contextual components be recovered?

**Category:** Context  
**Requirements:** CTX-01, RDF-01  , CTX-07
**Verification:** Q, R

- Fixture: Statement S has subject A, predicate P, object B, interval T, provenance D, condition K, status E.
- Expected: Recover all seven components and assertion identity.
- Negative case / prohibited behaviour: Discard context during retrieval.
- Remediation acceptance case: Recover the declared linked closure, including independent assessments, roles, source identity and exact RDF literal lexical form/datatype/language tag where applicable; a flat SELECT is insufficient.

### CQ-49 — Can two assertions have different contexts without contradiction?

**Category:** Context  
**Requirements:** CTX-02, CTX-03, EPI-03  
**Verification:** Q, N

- Fixture: P asserted by source D1 under scenario K1 and D2 under K2 with different statuses.
- Expected: Preserve both assertion IDs and contexts.
- Negative case / prohibited behaviour: Merge contexts or assert P globally.
- Remediation acceptance case: K1 and K2 are truth-relevant scopes and therefore yield distinct qualified propositions over the same atom. Two sources for K1 retain independent assertion records referring to the same qualified proposition.

### CQ-50 — Can unknown and not applicable be distinguished?

**Category:** Context  
**Requirements:** CTX-04, TMP-04  
**Verification:** Q, V

- Fixture: Temporal claim with unknown time; theorem with time not applicable; observed claim with explicit time.
- Expected: Return each state separately.
- Negative case / prohibited behaviour: Reject atemporal theorem for missing validity date.

### CQ-51 — Can the graph be represented using standard RDF?

**Category:** Context  
**Requirements:** RDF-01  
**Verification:** R

- Fixture: Fixture contains qualified assertion, literal, resource, multiple sources and dates.
- Expected: RDF parse and graph-isomorphic round trip preserves all semantics represented in triples.
- Negative case / prohibited behaviour: Require a nonstandard fourth RDF triple position.

### CQ-52 — Can validation and logical reasoning produce different outcomes?

**Category:** Context  
**Requirements:** RDF-02, QA-08  
**Verification:** E, V

- Fixture: Class requires some value in OWL; explicit record lacks value and shape requires one.
- Expected: OWL fixture may be consistent; explicit-data validation fails.
- Negative case / prohibited behaviour: Equate missing explicit field with logical contradiction.

### CQ-53 — Can database projection preserve meaning?

**Category:** Context  
**Requirements:** RDF-03  
**Verification:** R

- Fixture: RDF fixture projected to property graph and back using documented mapping.
- Expected: Preserve identifiers, assertion context, literal datatypes and provenance.
- Negative case / prohibited behaviour: Lose qualifiers or silently promote qualified claims.

### CQ-54 — Can ownership, exchange and settlement be distinguished?

**Category:** Economic reality  
**Requirements:** FIN-01  
**Verification:** Q, N

- Fixture: A owns asset X; transaction T transfers X to B; payment P settles obligation O.
- Expected: Return parties, asset, event and settlement separately.
- Negative case / prohibited behaviour: Identify transfer of asset with settlement of every obligation.

### CQ-55 — Can stocks and flows be separated?

**Category:** Economic reality  
**Requirements:** FIN-02  
**Verification:** Q, C

- Fixture: Assets 100 at year end; revenue 20 over year; both GBP; group scope.
- Expected: Return stock instant and flow period with scope.
- Negative case / prohibited behaviour: Add as same-period stock without justified transformation.

### CQ-56 — Can financial reporting scopes be distinguished?

**Category:** Economic reality  
**Requirements:** FIN-02  
**Verification:** Q, N

- Fixture: Group assets 100, solo entity assets 60 for same date and currency.
- Expected: Return scope-specific values.
- Negative case / prohibited behaviour: Treat as conflicting or sum them automatically.

### CQ-57 — Can risk be distinguished from realised loss?

**Category:** Economic reality  
**Requirements:** FIN-03  
**Verification:** Q, N

- Fixture: Exposure 100, vulnerability V, risk assessment R, realised loss 0.
- Expected: Return separate concepts and values.
- Negative case / prohibited behaviour: Infer absence of risk from zero realised loss.

### CQ-58 — Can conditional monetary transmission be represented?

**Category:** Economic reality  
**Requirements:** FIN-04, EPI-04  
**Verification:** Q, N

- Fixture: Rate increase may raise funding cost under repricing condition C; evidence D.
- Expected: Return directed qualified mechanism with C and D.
- Negative case / prohibited behaviour: Infer universal causal chain.

### CQ-59 — Which regulatory rule applies to a given institution?

**Category:** Economic reality  
**Requirements:** FIN-05, CTX-03  
**Verification:** Q, V

- Fixture: R applies in jurisdiction J to bank class B during interval T, exception X; fixtures include eligible bank, exempt bank, foreign bank.
- Expected: Only eligible non-exempt bank in T passes applicability test.
- Negative case / prohibited behaviour: Apply R to exempt or foreign bank.

### CQ-60 — Can module dependencies be inspected?

**Category:** Modularity  
**Requirements:** MOD-02  
**Verification:** R, V

- Fixture: Banking imports core; bridge imports banking and accounting; versions pinned.
- Expected: Return dependency graph and versions.
- Negative case / prohibited behaviour: Hide undeclared dependency.

### CQ-61 — Can closely related terms remain distinct?

**Category:** Modularity  
**Requirements:** MOD-03  
**Verification:** Q, N

- Fixture: Liquidity and solvency mapped as related but not equivalent.
- Expected: Return related mapping, no identity entailment.
- Negative case / prohibited behaviour: Infer equivalence from similarity.

### CQ-62 — Can a new module be added safely?

**Category:** Modularity  
**Requirements:** MOD-04, QA-06  
**Verification:** R, E

- Fixture: Add test domain importing core without modifying unrelated module.
- Expected: Existing regression tests pass; documented new dependency.
- Negative case / prohibited behaviour: Silently change prior meanings.

### CQ-63 — Are external standards reused responsibly?

**Category:** Modularity  
**Requirements:** MOD-06, QA-07  
**Verification:** V

- Fixture: Candidate import has version, licence, mapping and review record.
- Expected: Inventory complete; incompatible or unreviewed import blocked from release.
- Negative case / prohibited behaviour: Assume MIT overrides imported licence.

### CQ-64 — Does the ontology conform to the selected logical profile?

**Category:** Quality  
**Requirements:** QA-01  
**Verification:** V

- Fixture: One valid fixture and one construct outside selected profile.
- Expected: Profile checker accepts valid, flags out-of-profile construct.
- Negative case / prohibited behaviour: Claim profile compliance from syntax alone.

### CQ-65 — Can an unintended unsatisfiable class be detected?

**Category:** Quality  
**Requirements:** QA-02  
**Verification:** E

- Fixture: Class C is subclass of two explicitly disjoint classes; no C instance.
- Expected: Reasoner flags C unsatisfiable even if ontology consistent.
- Negative case / prohibited behaviour: Equate consistency with all named classes satisfiable.

### CQ-66 — Can a genuine logical inconsistency be detected?

**Category:** Quality  
**Requirements:** QA-02  
**Verification:** E

- Fixture: Same individual explicitly belongs to two disjoint classes.
- Expected: Reasoner reports inconsistency.
- Negative case / prohibited behaviour: Release inconsistent fixture as valid.

### CQ-67 — Can record constraints reject deliberately invalid data?

**Category:** Quality  
**Requirements:** QA-03, RDF-02  , QA-10, RDF-04
**Verification:** V

- Fixture: Required single explicit value; valid record has one, invalid records have none or two.
- Expected: Valid passes; both invalid fail.
- Negative case / prohibited behaviour: Pass invalid records because OWL remains consistent.
- Remediation acceptance case: Validate complete resource and literal assertion records; reject missing mandatory links, unknown designators, relative denotation IRI, wrong argument mode and invalid targeted records. Verify target coverage as well as violation reports.

### CQ-68 — Can every mandatory requirement be traced to a test?

**Category:** Quality  
**Requirements:** QA-04  , QA-09, QA-11
**Verification:** V

- Fixture: Requirements registry and CQ mappings; remove mapping for a mandatory requirement.
- Expected: Complete registry passes; missing mapping flagged.
- Negative case / prohibited behaviour: Claim coverage with unmapped MUST.
- Remediation acceptance case: Manifest must classify every requirement and CQ by release scope; an in-scope mandatory requirement with no applicable test contract fails. Distinguish planned mapping from executed evidence.

### CQ-69 — Can semantic changes be reproduced and audited?

**Category:** Quality  
**Requirements:** QA-06, QA-08  
**Verification:** R, V

- Fixture: Release v1 and v2 with deprecated term, migration and test environment.
- Expected: Retrieve version, migration, changelog; repeat recorded test outcome.
- Negative case / prohibited behaviour: Silently reuse changed identifier with incompatible meaning.

### CQ-70 — Same atom, different truth-relevant scope?

**Category:** Context  
**Requirements:** CTX-02, CTX-03  
**Verification:** Q, N

- Fixture: Atom A in scopes K1 and K2; records R1 and R2 reference K1; R3 references K2.
- Expected: Two qualified propositions, three assertion records; R1/R2 share content.
- Negative case / prohibited behaviour: Merge distinct scope or infer unconditional A.

### CQ-71 — One proposition used in distinct scientific roles?

**Category:** Science  
**Requirements:** SCI-02, EPI-01, SEM-02  
**Verification:** Q, N

- Fixture: P adopted by model M and tested by investigation I.
- Expected: One proposition with two role records, each linked to its context.
- Negative case / prohibited behaviour: Infer truth or intrinsic disjointness of roles.

### CQ-72 — Explicit negation versus denial and absence?

**Category:** Context  
**Requirements:** CTX-06, CTX-03, QA-11  
**Verification:** Q, N

- Fixture: Record affirmation of NOT(P), denial of P, unrelated missing query, and consistent graph not entailing P.
- Expected: Distinguish all four; reasoner entails neither P nor NOT(P) solely from quoted records.
- Negative case / prohibited behaviour: Treat denial or empty query as a negative fact.

### CQ-73 — Nested logical conditions?

**Category:** Context  
**Requirements:** CTX-05, CTX-01  
**Verification:** V, R, N

- Fixture: NOT(AND(P,Q)) and AND(NOT(P),Q); valid OR(P,Q), implication(P,Q); malformed unary AND and cyclic expression.
- Expected: Distinct trees round-trip; valid operator arities pass; malformed and cyclic expressions fail.
- Negative case / prohibited behaviour: Flatten scope or automatically evaluate quoted expressions.

### CQ-74 — Quoted domain and predicate designators?

**Category:** Context  
**Requirements:** RDF-04, CTX-03, SEM-04  
**Verification:** V, N

- Fixture: Registered object, data and class-membership modes; quoted object relation with domain D; malformed direction, unknown designator, relative IRI and literal in object mode.
- Expected: Registry validates correct modes and rejects malformed records; quotation does not entail D(subject).
- Negative case / prohibited behaviour: Infer typing or base relation from quotation.

### CQ-75 — Audience-specific availability?

**Category:** Time  
**Requirements:** TMP-02, TMP-04  
**Verification:** Q

- Fixture: Report available to regulator on Jan 2 and public on Jan 5; cutoff Jan 3.
- Expected: Regulator query includes report; public query excludes it; unknown audience availability is flagged unknown.
- Negative case / prohibited behaviour: Equate publication or private access with public availability.

### CQ-76 — Reference period versus observation event?

**Category:** Time  
**Requirements:** TMP-02  
**Verification:** Q

- Fixture: 2024 GDP observation collected Feb 2025, published Mar 2025, recorded Apr 2025.
- Expected: Four distinct axes retrieved with their values.
- Negative case / prohibited behaviour: Use publication date as reference period.

### CQ-77 — Revision recorded after cutoff?

**Category:** Time  
**Requirements:** TMP-03, TMP-02  
**Verification:** Q

- Fixture: Original value 100 recorded Feb 1; correction 102 effective Mar 1 recorded Apr 1. Query knowledge-base as of Mar 15.
- Expected: 100 at March recording cutoff; 102 at April 2 for applicable effective date; both records retained.
- Negative case / prohibited behaviour: Backdate knowledge-base availability to effective supersession.

### CQ-78 — Same model name, incompatible specifications?

**Category:** Science  
**Requirements:** SCI-01, SCI-02, SCI-03, SEM-03  
**Verification:** Q, N

- Fixture: S1 and S2 share label; S1 assumes P, S2 omits P; no relaxation evidence.
- Expected: Distinct specification IDs; no automatic assumption inheritance or relaxation.
- Negative case / prohibited behaviour: Infer equivalence or relaxation from name or omission.

### CQ-79 — Mandatory source anchor missing?

**Category:** Provenance  
**Requirements:** PRV-01, PRV-04, QA-10  
**Verification:** V, Q

- Fixture: Candidate extraction with unknown source version and location; otherwise equivalent approved record with identifiable anchor.
- Expected: Candidate representable; incomplete approved record fails; complete record passes applicable shape.
- Negative case / prohibited behaviour: Promote unknown mandatory provenance to approval.

### CQ-80 — Identical projected rows from different evidence?

**Category:** Quality  
**Requirements:** QA-04, QA-11, PRV-05, CTX-07  
**Verification:** Q, R

- Fixture: Two independently identified evidence assessments project same conclusion and source label.
- Expected: Bag comparison returns two rows before DISTINCT; identity-aware query returns both assessment IDs.
- Negative case / prohibited behaviour: Silently collapse records using set comparison.

### CQ-81 — Extension alters baseline entailment?

**Category:** Quality  
**Requirements:** MOD-04, QA-06  
**Verification:** E, N, R

- Fixture: Baseline consistent and does not entail C(a); extension entails C(a) via new axiom.
- Expected: Regression detects changed entailment on bounded signature and requires migration decision.
- Negative case / prohibited behaviour: Claim conservative extension from import acyclicity or finite tests.

### CQ-82 — Capture-avoiding bound variable renaming?

**Category:** Mathematics  
**Requirements:** MAT-01, MAT-02, MAT-06, MAT-07  
**Verification:** C, R

- Fixture: Rename bound x to fresh z in integral with free y; try renaming to y.
- Expected: Fresh renaming preserves binding and semantics; capture-inducing renaming rejected or safely freshened.
- Negative case / prohibited behaviour: Identify variables by glyph alone.

### CQ-83 — Compound content through atomic interface?

**Category:** Context  
**Requirements:** CTX-01, CTX-05, CTX-07, RDF-01  
**Verification:** R, V

- Fixture: Qualified implication with nested conjunction exported through atomic interface.
- Expected: Return structured content or explicit unsupported conversion; preserve original expression graph.
- Negative case / prohibited behaviour: Fabricate atomic triple or discard conditions.

## 4. Requirement traceability matrix

| Requirement | Competency tests | Profile |
| --- | --- | --- |
| SEM-01 | CQ-21 | F |
| SEM-02 | CQ-01, CQ-21, CQ-71 | F |
| SEM-03 | CQ-22, CQ-23, CQ-78 | F |
| SEM-04 | CQ-24, CQ-74 | F |
| SEM-05 | CQ-16 | F |
| SEM-06 | CQ-01, CQ-24, CQ-25 | F |
| SEM-07 | CQ-01 | F |
| TMP-01 | CQ-02 | F |
| TMP-02 | CQ-03, CQ-04, CQ-27, CQ-75, CQ-76, CQ-77 | F |
| TMP-03 | CQ-04, CQ-44, CQ-77 | F |
| TMP-04 | CQ-02, CQ-26, CQ-50, CQ-75 | F |
| TMP-05 | CQ-18, CQ-28 | F |
| SCI-01 | CQ-05, CQ-29, CQ-78 | F |
| SCI-02 | CQ-05, CQ-09, CQ-30, CQ-47, CQ-71, CQ-78 | F |
| SCI-03 | CQ-06, CQ-07, CQ-31, CQ-32, CQ-78 | L |
| SCI-04 | CQ-08, CQ-33 | L |
| SCI-05 | CQ-09, CQ-34 | L |
| SCI-06 | CQ-35 | L |
| SCI-07 | CQ-10, CQ-36 | L |
| SCI-08 | CQ-13, CQ-37 | L |
| MAT-01 | CQ-11, CQ-30, CQ-38, CQ-82 | L |
| MAT-02 | CQ-11, CQ-38, CQ-82 | L |
| MAT-03 | CQ-12, CQ-39 | L |
| MAT-04 | CQ-40 | L |
| MAT-05 | CQ-12, CQ-41 | L |
| MAT-06 | CQ-42, CQ-82 | L |
| MAT-07 | CQ-42, CQ-82 | L |
| PRV-01 | CQ-43, CQ-79 | F |
| PRV-02 | CQ-10, CQ-44 | F |
| PRV-03 | CQ-13, CQ-45 | F |
| PRV-04 | CQ-19, CQ-79 | F |
| PRV-05 | CQ-45, CQ-46, CQ-80 | F |
| EPI-01 | CQ-18, CQ-35, CQ-47, CQ-71 | F |
| EPI-02 | CQ-37, CQ-46 | F |
| EPI-03 | CQ-13, CQ-49 | F |
| EPI-04 | CQ-14, CQ-58 | L |
| CTX-01 | CQ-02, CQ-48, CQ-73, CQ-83 | F |
| CTX-02 | CQ-45, CQ-49, CQ-70 | F |
| CTX-03 | CQ-15, CQ-33, CQ-49, CQ-59, CQ-70, CQ-72, CQ-74 | F |
| CTX-04 | CQ-26, CQ-28, CQ-50 | F |
| CTX-05 | CQ-73, CQ-83 | F |
| CTX-06 | CQ-72 | F |
| CTX-07 | CQ-48, CQ-80, CQ-83 | F |
| RDF-01 | CQ-48, CQ-51, CQ-83 | F |
| RDF-02 | CQ-52, CQ-67 | F |
| RDF-03 | CQ-53 | L |
| RDF-04 | CQ-67, CQ-74 | F |
| FIN-01 | CQ-01, CQ-25, CQ-54 | L |
| FIN-02 | CQ-55, CQ-56 | L |
| FIN-03 | CQ-57 | L |
| FIN-04 | CQ-58 | L |
| FIN-05 | CQ-15, CQ-59 | L |
| MOD-01 | CQ-17 | F |
| MOD-02 | CQ-60 | F |
| MOD-03 | CQ-07, CQ-17, CQ-31, CQ-61 | L |
| MOD-04 | CQ-62, CQ-81 | F |
| MOD-05 | CQ-20 | L |
| MOD-06 | CQ-63 | F |
| QA-01 | CQ-64 | F |
| QA-02 | CQ-65, CQ-66 | F |
| QA-03 | CQ-67 | F |
| QA-04 | CQ-68, CQ-80 | F |
| QA-05 | CQ-23 | F |
| QA-06 | CQ-62, CQ-69, CQ-81 | F |
| QA-07 | CQ-63 | F |
| QA-08 | CQ-52, CQ-69 | F |
| QA-09 | CQ-68 | F |
| QA-10 | CQ-67, CQ-79 | F |
| QA-11 | CQ-68, CQ-72, CQ-80 | F |

Mapping coverage: 69/69 requirements, 83/83 questions. This is syntactic traceability only. No tests have been implemented or passed.

## 5. Proposed release scope

F = foundational; L = later capability; F+L = split test contract: execute the foundational assertions separately and defer only the later assertions. All L components are deferred because their ORS capability profile is outside the bounded foundational release. A mixed question must not be deferred wholesale. The classification below is derived from ORS 0.2.0-draft, not approved.

| Profile | Questions |
| --- | --- |
| F | CQ-02, CQ-03, CQ-04, CQ-05, CQ-16, CQ-18, CQ-19, CQ-21, CQ-22, CQ-23, CQ-24, CQ-26, CQ-27, CQ-28, CQ-29, CQ-43, CQ-44, CQ-45, CQ-46, CQ-47, CQ-48, CQ-49, CQ-50, CQ-51, CQ-52, CQ-60, CQ-62, CQ-63, CQ-64, CQ-65, CQ-66, CQ-67, CQ-68, CQ-69, CQ-70, CQ-71, CQ-72, CQ-73, CQ-74, CQ-75, CQ-76, CQ-77, CQ-79, CQ-80, CQ-81, CQ-83 |
| F+L | CQ-01, CQ-09, CQ-10, CQ-13, CQ-15, CQ-17, CQ-25, CQ-30, CQ-33, CQ-35, CQ-37, CQ-59, CQ-78 |
| L | CQ-06, CQ-07, CQ-08, CQ-11, CQ-12, CQ-14, CQ-20, CQ-31, CQ-32, CQ-34, CQ-36, CQ-38, CQ-39, CQ-40, CQ-41, CQ-42, CQ-53, CQ-54, CQ-55, CQ-56, CQ-57, CQ-58, CQ-61, CQ-82 |

## 6. Executable test contract

Each case requires fixture path and hash, ontology/import versions, graph selection, entailment regime, consistency precondition, method, expected bindings or violations, set/bag comparison where relevant, negative case, requirement-level profile and execution evidence. The companion `competency_manifest.json` is a planning manifest; unresolved executable fields are null and status is NOT_RUN. Split mixed cases into independently verifiable F and L assertions before release. For non-entailment use a consistent reasoner input and an explicit target axiom; graph absence is not a substitute. For validation assert expected focus node, path and constraint component where applicable. For mathematical tests record supported operator profile and tolerances. For round-trip tests compare graph isomorphism and lexical identity where required.

## 7. Acceptance gates

- Review questions and fixtures for domain correctness and approve release scope.
- Select standards and formal commitments before finalising executable queries and shapes.
- Every in-scope MUST requirement has an executable acceptance test or documented review criterion.
- All in-scope positive and negative tests pass in a pinned, reproducible environment.
- No unintended unsatisfiable named classes or detected logical inconsistency in release ontology.
- Record deferred tests and known limitations; do not report unexecuted tests as passed.

## 8. Open decisions and next step

The revised contextual grammar, predicate registry, temporal comparison rules and category axioms must be reconciled in the remaining remediation documents. Test fixtures, executable queries and reasoning/validation runs remain pending. AUD-08 requires approval of scope and test contracts; mapping alone does not close it.
