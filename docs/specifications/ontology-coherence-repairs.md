# EFFO repository-wide ontology coherence repair

## Cross-domain assessment vocabulary

The current vocabulary records premise applicability with one predicate,
`premiseApplicabilityStatus`. Existing application classes retain their
model-specific SHACL checks. Solow, Ramsey and Diamond transfer assessments
use the same relations for the model proposition, evidence, warrant and
disposition. Their profiles still check which kind of model proposition is
being transferred. An empirical warrant must address the recorded bridge
premises and match the target proposition and evaluation context.

Transfer assessments and provisional novel-case mappings are now declared in
the optional epistemic evaluation extension. Specialist classes can carry
their own model, method, legal or empirical qualifications while sharing the
common vocabulary. A report, the propositions it contains, the evidence that
bears on them, and a conclusion warranted for a particular inquiry all remain
independently representable. These choices draw on Jennifer Nagel's discussion
of Gettier cases and testimony and Peter Godfrey-Smith's discussion of evidence,
explanatory inference and models.

The cross-domain assessment entries in
`registry/governance/ontology-consolidation-v1.json` record the approved
predicate replacements and former named domains and ranges. For data that
relied on an old predicate to infer a specialist type, make that type explicit
before changing the predicate. Use the target relation only where the original
predicate's role applies. For example, evidence used by an assessment and an
evidence item being appraised have different graph relations. Regulatory rule,
rule text, source version, jurisdiction and period remain independently
queryable.

The A2 paper pilot is bound to its original path-to-blob manifest. Later
ontology modules can extend `main` while the test still verifies each of the
original source blobs. The authored assessment and transfer examples exercise
the shared rule and its epistemic safeguards. Independently selected held-out
papers require a separate empirical evaluation.

This repair is limited to **confirmed** cross-module OWL/RDFS property-IRI collisions and preventative governance. It does not merge classes because their labels resemble one another, weaken existing class restrictions, or alter the core rights, mechanisms and financial risk vocabulary.

## Semantic repair

| Existing core property (unchanged) | Former conflicting use | Scoped replacement |
| --- | --- | --- |
| `e:mechanismContext` — `EconomicMechanismRecord` | market mechanism specification | `e:marketMechanismContext` |
| `e:riskOutcome` — `FinancialRiskEstimate` | general risk-situation specification | `e:riskSituationOutcome` |
| `e:riskHorizon` — `FinancialRiskEstimate` | general risk-situation specification | `e:riskSituationHorizon` |

RDF(S) interprets multiple domain declarations on one property as a conjunction, not as a choice. The original cross-module re-declarations therefore wrongly classified a market mechanism as an economic mechanism record, and an ordinary risk situation as a financial risk estimate. Distinct properties retain narrow, positive RDFS typing while preventing these false inferences. We intentionally introduce **no** `owl:equivalentProperty` or `rdfs:subPropertyOf` link across these pairs.

### Data migration

Only when the subject describes a `MarketMechanismSpecification`, change `e:mechanismContext` to `e:marketMechanismContext`. Retain `e:mechanismContext` for `EconomicMechanismRecord` and its specialisations, including `PricingMechanismRecord`.

Only when the subject describes a `RiskSituationSpecification`, change `e:riskOutcome` and `e:riskHorizon` to `e:riskSituationOutcome` and `e:riskSituationHorizon`. Retain the original IRIs for `FinancialRiskEstimate` data.

Do not apply a blind global find-and-replace: some market microstructure examples use *both* mechanism senses. Existing published data may require a controlled migration; the old IRIs cannot be made OWL-equivalent to the replacements without reviving the original error.

## Preventative validation

Run `python -m scripts.check_ontology_coherence --check --json` for full-repository duplicate OWL declarations, illegal object/datatype dual declaration and shared-label review. The corresponding pytest regressions verify positive domain/range typing and absence of accidental cross-domain type inference on the six explicitly repaired properties.

Shared labels and legitimate transitive import redundancy are **review findings**, not unconditional reasons to merge or delete concepts. Full compositional OWL 2 DL acceptance and external, unseen-paper scientific validation require additional independent evaluation.

The W3ID publication namespace is intentionally unchanged pending the coordinated EFFO release update.


## A1 structural audit expansion

The existing coherence command now inventories all six OWL entity kinds, language-aware
labels, direct and named-superproperty-inherited domain/range signatures, named hierarchy
cycles, ontology/version identifiers and local import-closure declaration diagnostics.
It preserves class/individual punning and does not treat missing constraints, shared
labels or hierarchy cycles as automatic errors. Multiple ranges/domains are conjunctions,
not alternatives. Anonymous signature expressions are reported using structural RDF
graph digests, not transient blank-node IDs.

Closure diagnostics cover selected unambiguous RDF axiom positions for EFFO vocabulary;
they are enforced by the structural gate after baseline triage, not a substitute for
OWLAPI profile validation. Global ownership and incompatible entity types are EFFO governance gates;
unresolved local imports also fail the command. No new ontology axioms, mappings,
namespace redirects or closed-world assumptions are introduced. This preserves the
ability to represent unfamiliar phenomena and cross-disciplinary reuse.

References: W3C OWL 2 Structural Specification, section 5.8.1
(https://www.w3.org/TR/owl2-syntax/#Typing_Constraints_of_OWL_2_DL);
BCBS 239 implementation report
(https://www.bis.org/publications/implementation-principles-effective-risk-data-aggregation-and-risk-reporting-bcbs-239-principles)
for lineage, data quality and emerging-risk reporting context, not universal OWL axioms.


## A1.3 — confirmed dependency repairs

The diagnostic run for commit 0d740bf reported 239 ontology documents, 7,362
declared entities, zero unresolved import targets, and seven missing declarations
within two individual import closures. AFI7 now explicitly imports AFI3 (life
contingencies) alongside AFI6; the epistemic evaluation extension imports context,
which transitively imports epistemology. No vocabulary is redeclared, renamed,
or made equivalent. The bounded declaration diagnostics now fail strict validation.
The existing independent OWL and architecture checks remain necessary.

The 51 inherited signature findings and 38 label groups are not blanket errors.
Their interpretation requires hierarchy and semantic review. No label or alignment
changes are made in this dependency-only repair. The W3ID publication update
remains deferred.


## A1.3 correction — preserve historical byte locks

The direct modification of epistemic-evaluation alpha.2 broke historical accounting,
economic-model and Guardian profile locks. Restore its original bytes and all existing
locks unchanged. New applications needing standalone epistemic evaluation should load
the domain-neutral import-only profile effo-epistemic-evaluation-context, which imports
both the historical extension and context. The three historical standalone declaration
findings remain visible in historical_closure_exceptions; they are not claimed repaired
inside the historical file itself. The exemption is limited to the exact original
SHA-256, exact three class IRIs and verified availability in the new profile closure.
Other bounded declaration findings remain strict errors. AFI7's exact import-set test
now requires both actual dependencies. No historical hashes are regenerated.


## A1.4 — inherited signatures and lexical ambiguity

The audit classifies inherited signatures separately in actual local import closures,
using named subclass reachability and explicit named disjointness (including
AllDisjointClasses). It records the entry points and minimal named types, and
distinguishes subsumed signatures, unresolved intersections and explicit
disjointness witnesses. A union-of-files candidate that does not occur in any
individual entry-point closure is reported separately. This is a bounded diagnostic,
not a complete reasoner or a guarantee of property non-emptiness. No automatic
axiom deletion follows from the report. Lexical groups are classified by entity
kind, with definitions and property signatures for later semantic review.
Historical labels remain untouched; application-level disambiguation can use
entity kind, IRI, definition and signature. No new ontology axioms or workflows.


## A2.2 — global semantic pattern discovery

Every declared object property is indexed, including properties with absent
signatures. Candidate groups span distinct repository areas and use exact
nonempty domain/range signatures, one- and two-token lexical suffixes, shared
suffix plus range, and existing named superproperty reachability. The latter
uses the union of repository axioms solely for discovery, not scoped entailment.
The full JSON inventory retains definitions, owners, signatures and candidate
members; the CI log shows counts and the first 25 groups per index.
Identical signatures never imply equivalent relations. Lexical clues never
establish subsumption. Candidates must undergo semantic and import-closure
review before alignment, and actual events must remain distinct from
representations, hypotheses, and regulatory assessments. No OWL or historical
lock changes occur in this stage.


## A2.3b — first reviewed representation alignments

Seven one-way subproperty alignments reuse representationProposition and
representationSource across industrial organisation and international finance.
The A2 mapping and its registry extend the existing optional alignment approach
without editing the historical, byte-locked mapping or governance registry.
Consumers explicitly load the mapping with the appropriate source and target
ontology closures; it is not automatically imported. Five proposition-reference
and two source-attribution mappings preserve the specialist predicates and
do not imply truth, proof, identity, execution or evidential independence.
industrialHypothesisAssessmentClaim and industrialHypothesisAssessmentSource are deliberately excluded: their
domain is an EvidenceAssessment subclass, and EvidenceAssessment is not
established as a subclass of InformationContent. Matching ranges alone cannot
justify importing the representation domain. Tests verify exact mapping
membership, signatures, subclass paths, positive RDFS inference and no
reverse specialisation or premise/conclusion exchange in a finite synthetic KG.


## A2.3c — role-preserving context, model and evidence discovery

The existing A2 registry additionally records eighteen reviewed query predicates
(ten context, four model, four evidence). These are not new OWL axioms:
a SPARQL VALUES projection retrieves the original record, predicate, value
and explicitly reviewed role. Context of origin, target applicability and
evaluation setting remain distinguishable; the model of a composition is
not automatically the model of each step. Evidence cited or challenged is
not necessarily supporting evidence. This avoids both new generic predicates
whose meanings are underspecified and unintended domain classification.
Existing hasEvidence and relationScopeContext are not universal replacements:
the former concerns EvidenceAssessment, the latter an identified relation.
The exact-range and unseen synthetic query regressions exercise this distinction.
Relevant external guidance: Basel Committee BCBS 239 implementation report
(https://www.bis.org/publications/implementation-principles-effective-risk-data-aggregation-and-risk-reporting-bcbs-239-principles)
on traceability and adaptable reporting; NIST AI RMF 1.0
(https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10)
on flexible cross-sector risk management. These motivate competency questions,
not universal logical commitments.


## A3.1 — named epistemic boundary screen

The A2 paper benchmark remains byte-frozen; its dependencies are not edited.
Eleven source-neutral positive/negative boundary fixtures exercise assertion,
representation, source attribution, authentication, warrant, disposition,
revision, evidence, scientific result and model specification. The screen
loads the complete local ontology union and materialises a bounded positive
fragment over fresh ABox identifiers: named subclass/subproperty and
equivalence, inverse, domain/range, named chains, symmetric and transitive
properties. A synthetic mutation proves detection of indirect equivalence
and chain leakage. The global union is intentionally a conservative screen,
not a substitute for checking actual import closures; any finding requires
closure-specific review. Anonymous class expressions, identity reasoning,
existentials and full OWL non-entailment are outside this screen.
No blanket disjointness between InformationContent and Occurrence is added:
lack of an axiom is not evidence of a defect. Likewise an evidential
disposition is not automatically an agent's psychological belief, and a
recorded revision does not change objective truth. These are competency
boundaries, not an attempt to settle a theory of knowledge.
A2.4d (external regulatory/non-financial extension) remains deferred by
project decision; A3 proceeds on the existing branch.


## A3.2 — authentication and evidential provenance audit parity

The G3 read-only audit previously checked for a source and scope identifier
but did not reconcile either with the assertion's proposition and provenance.
The existing Guardian SHACL contract already requires this reconciliation.
The audit now detects mismatched or missing scope content, source-version
identity, and ambiguous assertion provenance. This is a record-contract
failure, not a determination that the reported proposition is false.
Supported warrants with evidence lacking identified source-version
provenance now generate a manual-review warning, retaining compatibility
with historical and incomplete records. The warning is not a substitute
for the stronger current-adoption SHACL contract. No evidence count,
authentication status or provenance completeness promotes a claim to
knowledge or changes an epistemic disposition.
Eight regression cases exercise scope mutations, ambiguous provenance and
non-mutating warning behaviour. No ontology or frozen A2 files are edited.


## A3.3 — competing explanations and intended-use adequacy

The general scientific-model, model-application, evidence-assessment and RR3
vocabulary already separates formal derivation, empirical review, model
comparison and proposed cross-context transfer. The regression exercises
two distinct specifications with the same candidate outcome but different
adopted assumptions. A source-context assessment does not support the target
specification automatically, and a proposed transfer premise does not
activate the target application. Explicit target adoption produces its own
separately scoped result. Alternative explanations remain discoverable.
Three synthetic settings (bank liquidity, ecological resilience and an
unclassified system) deliberately reuse the same structure; these are
domain-neutral competency fixtures, not empirical studies or independent
cross-domain validation.

Regulatory motivation: PRA SS1/23, current version published and effective
23 April 2026, principles 3 and 4 (development, intended use, validation):
https://www.bankofengland.co.uk/prudential-regulation/publication/2023/may/model-risk-management-principles-for-banks-ss
Federal Reserve, Supervisory Guidance on Model Risk Management, sections
on outcomes analysis and ongoing monitoring:
https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm
These motivate separation of conceptual soundness, performance and use;
the fixture is not a regulatory compliance assessment. No ontology, locked
dependency, new model family or universal adequacy criterion is introduced.


## A3.4 — revision identity and defeasibility

The G3 diagnostic previously rejected self-revision and changed propositions
but did not detect changed inquiry contexts, unchanged disposition statuses,
or multi-record revision cycles. Existing Guardian SHACL constraints already
encode these record-level boundaries. The diagnostic now reconciles them,
without requiring a unique successor or forbidding reinstatement of a former
status in a fresh disposition record. Seven regression cases cover context
and status mismatches, cycles of length two and three, reinstatement,
branching histories, and the distinction between epistemic reconsideration
and explicit premise withdrawal/restoration in a model application.
The last case reuses G2's existing fixture constructor and G1 inference
engine with an unclassified synthetic scenario. It does not implement
automatic defeasible truth maintenance; recorded revisions alone do not
alter adopted model premises. G3 remains a partial diagnostic, not a
replacement for the stronger current-adoption SHACL contract. No locked
ontology, rule engine or A2 dependency is modified.


## A3.5 — cross-module epistemic boundary acceptance

Six specialised domains supply real declared proposition-bearing predicates
for the same fresh-instance competency: a proposed premise or candidate
claim shares its proposition identifier with a supporting assessment and
a nominated conditional rule, but is not an adopted application premise.
The test requires no result until explicit adoption, then exactly the
expected model-local result. Each fixture is evaluated in its resolved
local import closure plus the explicitly selected conditional-reasoning
closure, and again in the conservative global ontology union. The optional
A2 bridge is separately checked against the global named fragment: seven
generic links may be derived without assertion, adoption, denotation,
identity or occurrence promotion. The checks are synthetic and bounded;
they neither constitute complete OWL non-entailment proofs nor measure
autonomous unseen-paper extraction. No ontology or frozen dependency is
modified. A2.4d remains deferred. Final acceptance
requires successful same-head CI, including Foundation unified evidence.


## A4.1 — guarded cross-paper conditional composition

Reuse the frozen A2 manifest's climate_resilience and debt_bargaining
formal abstractions in a new RR4 direct-warrant composition. Two separate
paper-derived steps feed a third evaluator-authored joint-assessment
candidate, contingent on an explicit hypothetical joint-applicability
assumption. The synthesis source is distinct from both publication
sources. The supported warrant statuses are synthetic test inputs, not
independent scientific assessments. The benchmark does not assert that
both mechanisms operate simultaneously in any actual economy, and the
joint conclusion is a candidate for assessment rather than a new
scientific discovery. Six variants cover the positive route, missing
bridge assumption, missing explicit dependency, withdrawn warrant,
different context and competing explanation. Qualified KG export must
retain the synthesis attribution and named dependency without world
assertions, adopted premises or scientific-result promotion.
No ontology, frozen manifest or existing reasoning engine changes.


## A4.2 — heterogeneous structural generalisation

A4.1's missing-dependency mutation incorrectly required the exported graph
to contain the deliberately deleted edge. The regression now requires
exact preservation of that edge's presence or absence. No composition
engine change is needed for this failure.

The G5 regression adds a three-conjunct heterogeneous relational pattern:
two differently named directed predicates connected by a shared variable,
plus an independent condition on the intermediate node. Opaque target
predicates are mapped only by separately reviewed, adopted local alignments.
A decoy condition on a different node is insufficient. Five cases exercise
the exact positive witness set, incorrect join, missing mapping evidence,
foreign application fact and reversed edge. These are synthetic structural
competency tests, not autonomous analogy discovery or semantic alignment
induction. No ontology or frozen benchmark dependencies are modified.


## A4.3 — multi-source KG record identity

RR5 previously audited individual named graphs without comparing the
explicitly single-valued identifying fields of records repeated across
same-role partitions. Two locally complete partitions could therefore
reuse one record IRI with different proposition, referent, review status,
or step conclusion and both pass. A bounded cross-partition diagnostic
now flags incompatible values for explicitly typed records as requiring
review, retaining both graph identities and the record identifier.
Distinct records can share propositions/referents and disagree; replicated
identical records and multiple provenance links remain permissible.
This is a dataset integration contract, not a global OWL cardinality or
identity axiom. Six regression cases cover four conflict types, distinct
source records with disagreement, and snapshot-local revision. No source
graph is merged or mutated, and no ontology or frozen A2 dependency is
modified. This audit does not resolve real-world entity identity or
certify external claims.


## Consolidated ontology redundancy audit (A4 suspended)

The repository-wide redundancy inventory is emitted by Foundation CI as
ontology-redundancy.json. Every declared class, object property, datatype
property and named individual is inventoried; exact same-kind labels and
definitions, named signatures, repeated named logical triples, explicit
identity links, mutually reachable named hierarchies and independently
redundant hierarchy edges in each declaring document's local import
closure are reported. Candidate similarity is not a deletion criterion.
The scan preserves published ontology bytes and the A2 frozen dependency
contract. Existing OWL consistency/satisfiability and strict regression
checks remain mandatory. The report is not a complete OWL semantic
minimisation certificate: anonymous restriction equivalence, reasoner-only
equivalence, alternate profiles and human conceptual adjudication remain
outside this bounded scan. No KG development is added. Review actual
findings before interpreting successful CI as absence of semantic redundancy.

## Ontology consolidation v1 — active vocabulary correction

Remove the two directly redundant InformationContent superclass axioms from the
uncertainty ontology; the intermediate ProbabilityMeasureSpecification and
ExpectedUtilitySpecification paths retain the same entailments. IEF5 now reuses
IEF4's assessment-context relation instead of declaring a second property with
the identical domain, range and scope role. The old IRI is retired from the
active TBox and the migration registry records the canonical replacement.
The active query projection now has 17 canonical roles instead of 18 legacy
predicate rows. The archived A2 registry preserves the historical experiment.
Historical ontology bytes are retained separately; live validation must check
exactly the authorised migration rather than silently change a frozen digest.

## Versioned source consolidation (PR #15)

The active ontology now retires `ief5AssessmentContext` in favour of `internationalMechanismDescriptionAssessmentContext` and `afi3ExperienceContext` in favour of `insuranceExperienceAccountContext`. Two entailed direct subclass axioms in the uncertainty module are removed, preserving their entailments through intermediate superclasses. Distinct relations retain their IRIs and domain/range semantics; ambiguous labels and duplicate definitions are clarified rather than deleted. All 36 edited ontology modules have new version IRIs, and exact pre-consolidation files are archived under `docs/validation/archive/ontology-consolidation-v1/`. Historical byte locks are checked against those exact bytes only when the live file matches its explicit migration pin. The active ontology must independently satisfy the duplicate-label, duplicate-definition, named-hierarchy and retirement regression gates. Matching signatures alone do not justify merging semantically distinct predicates. Historical A2 evaluation artefacts are retained; the live projection uses the canonical context predicate.

### Canonical IEF relation reuse (consolidation step 2)

Six specialised relations that carry only a named subproperty axiom and annotations
are retired in favour of imported, already declared relations:
`iefProductionComparisonItem` -> `iefComparisonItem`;
`ief3SnapshotReferenceInstant` -> `iefPositionReferenceTime`;
`ief4AssessmentAssumption` and `ief5AssessmentPremise` -> `iefMechanismPremise`;
`ief4AssessmentModel` -> `iefModel`;
`ief5AssessmentResult` -> `iefMechanismConclusion`.
The subject's class and actual model/assessment context continue to supply the
specialisation. Premise versus conclusion, reference versus counterpart area,
and flow origin versus destination remain distinct. This is an explicit
vocabulary migration, not a claim that the old unrestricted OWL property
extensions were logically equivalent. Old releases remain reproducible from
their exact pinned bytes. Affected fixtures and the snapshot time review path
use the canonical predicates; obsolete declaration-count assertions are replaced
with exact registry agreement or actual canonical-vocabulary competency checks.

### Core utility representation reuse (consolidation step 3)

Retire `UtilityRepresentationDescription` in favour of the imported
`UtilityRepresentation`. Reuse `utilityModel`, `utilityPreference` and
`utilityFunction` rather than the three micro-theory-specific duplicates.
The core already distinguishes a mathematical preference representation from
an observed choice or the preference relation itself. The micro-theory claim
is a separately attributed proposition, not proof of a representation theorem.
Consequently its review shape targets the claim-bearing subject, while the
canonical core shape validates the model, preference relation and mathematical
mapping. A generic representation does not require a claim. The historic
module is retained and its live successor versioned; source fixtures and
bounded validation tests have been migrated.

### Semantic canonical naming — first migration

The IEF1 ontology no longer embeds the workstream code `ief` in its 21
canonical property IRIs. The versioned register distinguishes pure renaming
from semantic consolidation and records direct canonical replacements.
The migration preserves every non-label/non-version axiom under the
bijective IRI substitution, including the optional RR1 representational
alignment and the scope of external-relation descriptions. For instance,
`iefFlowOrigin` becomes `describedFlowOrigin` rather than a predicate
asserting actual transfer; `iefMechanismPremise` becomes
`externalMechanismPremise` rather than an adopted application premise.
The semantic qualifiers reflect existing domains, not module numbering.
No new generic class or property is minted in addition to the replacements.
The archived historical vocabulary retains the original release bytes.
Later consolidation may replace narrowly scoped relations with genuine
foundational relations where competency and entailment evidence warrant it.
Module file names and workflow codes are provenance/organisation and are
not canonical entity names; they are unchanged.

### Repository-wide semantic identifier migration

The active ontology was checked across 240 modules. All 3601
remaining identifiers matching the explicit workstream/stage-code policy were
migrated using their actual declared or inherited domain and relation role.
Two repeated game-signal model/proposition relations were consolidated into
existing game-theory vocabulary; their old information-structures declarations
and now-reflexive optional subproperty axioms were removed. All other changes
are one-to-one identifier substitutions. Exact RDF comparison excludes only
labels, comments and version IRIs, and accounts for those two explicit merges.
The canonical names do not introduce broader OWL domains or unearned epistemic
commitments. Ordinary semantic words, eponyms and established terminology are
not development codes. Historical releases and mapping evidence are retained.
This is a naming migration, not exhaustive conceptual redundancy adjudication.

### Canonical class consolidation and standalone epistemic closure

The behavioural and competition-policy declarations of regulatory applicability
assessment describe the same kind of information content. The existing canonical
`RegulatoryApplicabilityAssessment` and its six distinct relations are owned by
the rights-and-obligations core, already in both specialist import closures.
The duplicate `RegulatoryRuleApplicabilityAssessment` and its duplicate claim
predicate are retired. Legal text, institutional rule, general context,
jurisdiction and validity are not conflated, and the attributed claim is not a
legal verdict, legal occurrence or finding of compliance. Exact RDF axiom
isomorphism after the two identifier substitutions verifies preservation of the
remaining logical axioms across the three modules.

All eleven previously unlabelled active classes now carry meaningful labels.
The epistemic-evaluation module directly imports its context dependency and
no longer needs the historical standalone-closure exception for EvidenceItem,
ModelSpecification or SourceVersion. Old exact module bytes are retained for
historical evidence, including the negative controls for the prior exception.
The live class-completeness regression requires every EFFO class to have a
nonempty label and definition. The OWL evidence contract separately tracks the
four statistical version identifiers already reported by the passing reasoner.

Shared named signatures are candidate evidence, not equivalence. Distinct
subjects of assessment, event versus information content and different
conditional roles are not merged solely because their superclass matches.
