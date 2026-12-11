# AP5 — Dynamic pricing and intertemporal relationships

Status: development increment; formal acceptance depends on CI. Baseline: `2dce80b1a959b5cb82355cd99d4afd6dd48a971b` (AP4).

## Scope and reuse

The optional `asset-pricing-intertemporal` ontology introduces one class and five object properties. Its only direct import is the foundational `ontology/effo` aggregation. It does not import AP2–AP4, statistics, accounting, networks, microeconomics or other specialist domains. It may be selected alongside any of them. No existing ontology or constraint document changes.

`IntertemporalRelationSpecification` is information content, disjoint from an occurrence. It describes a relationship involving temporal arguments, not an event or a theorem proved true. The five optional, repeatable relationships are:

| Property | Range | Intended role |
|---|---|---|
| `intertemporalSubject` | `Entity` | Resource, variable, payoff, process or other subject |
| `intertemporalOrigin` | `Entity` | Reference temporal argument |
| `intertemporalTarget` | `Entity` | Target temporal argument |
| `intertemporalRepresentation` | `InformationContent` | Scoped mathematical symbol, expression record or descriptive formulation |
| `intertemporalInformationBasis` | `Entity` | Explicitly considered information set, source, context or availability record |

The temporal argument ranges are deliberately broad: a calendar `TemporalContext`, mathematical time index, stopping-time object or application-specific temporal representation must not be forced into the same class. Origin and target identify roles, not a strict order, duration, unique pair or causal direction. Multiple arguments can be represented; when a relationship needs paired arguments, use separate specifications or the existing structured mathematical representation rather than interpreting a Cartesian product as a set of valid pairs. No property is functional, transitive, mandatory or closed. The optional SHACL profile checks only supplied object links and the distinction from occurrences. It does not validate chronological order, formula correctness or empirical validity.

Reuse `specificationComponent` to locate a relationship in a `ModelSpecification`; `symbolScope`, `denotesMathObject`, `mathContext`, `mathRoot` and related mathematical vocabulary for its representation; `referencePeriod`, `observationTime`, `publicationTime`, `recordingTime`, `hasAvailability`, `audience` and `availabilityTime` for distinct real-world temporal dimensions. Do not replace these with a single timestamp. Use scientific roles, propositions, assertion records, provenance and evidence assessments for premises and conclusions. The same relationship may be considered by multiple models; use separate model-scoped records when their interpretations differ.

AP2's `payoffRepresentation` and AP4's `pricingRepresentation` can refer to this information content. AP3's `returnRepresentation` can also refer to it. Such links are optional and do not make the modules import each other. No extra financial or temporal vocabulary is required to describe a non-financial transition.

## Epistemic boundaries

The permanent guidance from Nagel, *Knowledge: A Very Short Introduction* (2014), especially the discussion of Gettier cases, reliability and testimony, and Godfrey-Smith, *Theory and Reality*, 2nd ed., especially the treatment of falsification and underdetermination, motivates separation of model premises, attributed assertions, evidence, and truth. This is a design choice, not an adoption of a single theory of knowledge.

A model's information set is not proof that an agent actually knew its contents. Publication is not availability to a given audience. Availability is not knowledge, reliability, or truth. Inclusion of a source in a retrospective specification does not prove that the source was available at the reference time. Absence of an availability record is not evidence of unavailability. A conditional expectation, predicted trajectory or payoff description is not a realised event. No automatic promotion of a proposition to fact is introduced.

## Theory neutrality and references

Duffie, *Dynamic Asset Pricing Theory*, provisional manuscript (5 October 1999), sections 2A and 6B–6C, illustrates modelled information sets, numeraire changes and admissibility conditions. Campbell, *Financial Decisions and Markets: A Course in Asset Pricing*, Part II and chapter 9, illustrates intertemporal risk, varying investment opportunities and conditional portfolio results. Cochrane, *Asset Pricing*, revised edition, provides discount-factor and multiperiod pricing context. These are conceptual references; their particular assumptions are not universal ontology axioms.

For example, a conditional relation of the form `p_t = E_t[m_(t+1) X_(t+1)]` may be represented with scoped mathematical symbols, a model specification and a separately recorded premise set. Neither the existence nor positivity of a discount factor, nor stationarity, martingale behaviour, completeness, exponential discounting, nested information sets, or a particular probability measure follows from AP5. Discrete, continuous, irregular, event-indexed and symbolic time descriptions can coexist. No new numerical engine or pricing algorithm is supplied.

## Competency and validation scope

The synthetic tests exercise (1) multi-target symbolic pricing relationships, (2) a retrospective source with publication before the reference date but recorded availability to one audience afterwards, and a second source with unknown availability, and (3) an application-local engineering transition with incomplete horizon and a competing specification. The explicit date comparison is a bounded SPARQL query over recorded exact instants, not an OWL theorem or an automatic diagnosis of look-ahead bias. General look-ahead detection needs audience-specific evidence, temporal validation and an application policy. Missing dates, ambiguous bounds and different temporal domains require the existing temporal tools or further assessment.

Formal controls check the independent six-document import closure, OWL 2 DL profile, consistency, named-class satisfiability, positive typing, non-entailments, incomplete descriptions, extension by a novel subclass, and optional union with AP2–AP4 and statistical inference. They do not establish mathematical validity of arbitrary models or generalisation to arbitrary unseen research. The prior 250 formal evidence labels remain intact; eight new labels are appended. Historical adapters are archived byte-for-byte; no release locks are altered. All synthetic instance data remain in tests, not in the ontology.
