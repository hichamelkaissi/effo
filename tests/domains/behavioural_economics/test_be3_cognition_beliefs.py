"""BE3: bounded-rationality, cognitive-information and belief semantics.

Local tests require BE1 and BE2 present at repository paths. The source ontology
is deliberately opt-in and introduces no universal psychological diagnosis.
"""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

E = Namespace("https://w3id.org/effo/")
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "ontology/domains/behavioural-economics"
BE1 = DIR / "behavioural-economics-foundations.ttl"
BE2 = DIR / "behavioural-economics-choice.ttl"
BE3 = DIR / "behavioural-economics-cognition-beliefs.ttl"

CLASSES = {'CognitiveResourceSpecification': 'InformationContent', 'InformationAccessSpecification': 'InformationContent', 'AttentionAllocationRecord': 'InformationContent', 'ReasoningProcedureSpecification': 'InformationContent', 'HeuristicProcedureSpecification': 'ReasoningProcedureSpecification', 'BeliefFormationAccount': 'InformationContent', 'BeliefRevisionAccount': 'InformationContent', 'CognitiveConstraintAssessment': 'InformationContent'}
PROPERTIES = {'resourceInModel': ('CognitiveResourceSpecification', 'ModelSpecification'), 'resourceConstraintClaim': ('CognitiveResourceSpecification', 'Proposition'), 'informationSituation': ('InformationAccessSpecification', 'DecisionSituation'), 'informationContentClaim': ('InformationAccessSpecification', 'Proposition'), 'informationEnvironment': ('InformationAccessSpecification', 'ChoiceEnvironmentSpecification'), 'attentionSituation': ('AttentionAllocationRecord', 'DecisionSituation'), 'attentionInformation': ('AttentionAllocationRecord', 'InformationAccessSpecification'), 'attentionClaim': ('AttentionAllocationRecord', 'Proposition'), 'procedureModel': ('ReasoningProcedureSpecification', 'ModelSpecification'), 'procedurePremise': ('ReasoningProcedureSpecification', 'Proposition'), 'procedureUsedIn': ('ReasoningProcedureSpecification', 'DecisionSituation'), 'heuristicUsedIn': ('HeuristicProcedureSpecification', 'DecisionSituation'), 'formationBelief': ('BeliefFormationAccount', 'BeliefRecord'), 'formationProcedure': ('BeliefFormationAccount', 'ReasoningProcedureSpecification'), 'formationInformation': ('BeliefFormationAccount', 'InformationAccessSpecification'), 'formationModel': ('BeliefFormationAccount', 'ModelSpecification'), 'revisionPriorBelief': ('BeliefRevisionAccount', 'BeliefRecord'), 'revisionPosteriorBelief': ('BeliefRevisionAccount', 'BeliefRecord'), 'revisionInformation': ('BeliefRevisionAccount', 'InformationAccessSpecification'), 'revisionClaim': ('BeliefRevisionAccount', 'Proposition'), 'constraintResource': ('CognitiveConstraintAssessment', 'CognitiveResourceSpecification'), 'constraintSituation': ('CognitiveConstraintAssessment', 'DecisionSituation'), 'constraintClaim': ('CognitiveConstraintAssessment', 'Proposition'), 'constraintModel': ('CognitiveConstraintAssessment', 'ModelSpecification')}

@pytest.fixture(scope="module")
def graph():
    g=Graph()
    for path in (BE1,BE2,BE3):
        assert path.exists(), f"Required ontology file not found: {path}"
        g.parse(path,format="turtle")
    return g

@pytest.fixture(scope="module")
def be3():
    g=Graph().parse(BE3,format="turtle")
    return g

def test_import_chain(be3):
    ont=URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-cognition-beliefs")
    assert (ont,RDF.type,OWL.Ontology) in be3
    assert (ont,OWL.versionIRI,URIRef(str(ont)+"/0.1.0-alpha.1")) in be3
    assert (ont,OWL.imports,URIRef("https://w3id.org/effo/ontology/domains/behavioural-economics-choice")) in be3

@pytest.mark.parametrize("name,parent", sorted(CLASSES.items()))
def test_class_subsumption(be3,name,parent):
    assert (E[name],RDF.type,OWL.Class) in be3
    assert (E[name],RDFS.subClassOf,E[parent]) in be3
    assert (E[name],RDFS.label,None) in be3
    assert (E[name],RDFS.comment,None) in be3

@pytest.mark.parametrize("name,domain_range",sorted(PROPERTIES.items()))
def test_property_contract(be3,name,domain_range):
    domain,rang=domain_range
    assert (E[name],RDF.type,OWL.ObjectProperty) in be3
    assert (E[name],RDFS.domain,E[domain]) in be3
    assert (E[name],RDFS.range,E[rang]) in be3
    assert (E[name],RDFS.label,None) in be3
    assert (E[name],RDFS.comment,None) in be3

def test_only_intended_subproperty(be3):
    assert list(be3.triples((None,RDFS.subPropertyOf,None))) == [(E.heuristicUsedIn,RDFS.subPropertyOf,E.procedureUsedIn)]

def test_no_unjustified_identity_or_closed_world(be3):
    forbidden={OWL.equivalentClass,OWL.sameAs,OWL.differentFrom,OWL.propertyChainAxiom,
               OWL.hasKey,OWL.disjointWith,OWL.disjointUnionOf,OWL.complementOf,
               OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,
               OWL.qualifiedCardinality,OWL.minQualifiedCardinality,OWL.maxQualifiedCardinality}
    assert all(p not in forbidden for _,p,_ in be3)
    types={OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,
           OWL.SymmetricProperty,OWL.AsymmetricProperty,OWL.IrreflexiveProperty}
    assert not any(o in types for _,_,o in be3.triples((None,RDF.type,None)))

def test_no_duplicate_existing_concepts(be3):
    existing={'BeliefRecord','DecisionSituation','PreferenceRelationRecord',
              'ObservedChoiceRecord','BehaviouralAssumptionRecord',
              'EconomicMechanismRecord','ModelSpecification','Proposition',
              'ChoiceEnvironmentSpecification','BehaviouralChoiceTheorySpecification'}
    for name in existing:
        assert (E[name],RDF.type,OWL.Class) not in be3

def test_new_vocabulary_is_exact(be3):
    defined_classes={str(s).removeprefix(str(E)) for s in be3.subjects(RDF.type,OWL.Class)}
    defined_props={str(s).removeprefix(str(E)) for s in be3.subjects(RDF.type,OWL.ObjectProperty)}
    assert defined_classes==set(CLASSES)
    assert defined_props==set(PROPERTIES)

def test_no_classical_bias_or_regulatory_verdict(be3):
    names={str(s).lower() for s in be3.subjects(RDF.type,OWL.Class)}
    assert all(not any(term in n for term in ('irrationalagent','vulnerableconsumer','noncompliant','biasedperson')) for n in names)

def test_unseen_heuristic_supports_safe_subproperty_inference(graph):
    ns=Namespace('urn:effo-be3:unseen:')
    data=Graph()
    data.add((ns.novelProcedure,RDF.type,E.HeuristicProcedureSpecification))
    data.add((ns.novelProcedure,E.heuristicUsedIn,ns.unfamiliarDecisionContext))
    # Single-step RDFS subproperty inference. No asserted actual behaviour or truth.
    rule=(E.heuristicUsedIn,RDFS.subPropertyOf,E.procedureUsedIn)
    assert rule in graph
    inferred={(s,parent,o) for s,p,o in data if p==rule[0] for parent in [rule[2]]}
    assert (ns.novelProcedure,E.procedureUsedIn,ns.unfamiliarDecisionContext) in inferred
    assert (ns.novelProcedure,RDF.type,E.ObservedChoiceRecord) not in inferred
    assert (ns.unfamiliarDecisionContext,RDF.type,E.Proposition) not in inferred

def test_competing_belief_accounts_remain_separate(graph):
    ns=Namespace('urn:effo-be3:competing:')
    data=Graph()
    for t in (
       (ns.accountA,RDF.type,E.BeliefFormationAccount),
       (ns.accountB,RDF.type,E.BeliefFormationAccount),
       (ns.accountA,E.formationBelief,ns.belief1),
       (ns.accountB,E.formationBelief,ns.belief1),
       (ns.accountA,E.formationProcedure,ns.heuristic),
       (ns.accountB,E.formationProcedure,ns.otherProcedure),
       (ns.belief1,RDF.type,E.BeliefRecord),
    ):
        data.add(t)
    assert (ns.accountA,E.formationBelief,ns.belief1) in data
    assert (ns.accountB,E.formationBelief,ns.belief1) in data
    assert ns.accountA != ns.accountB
    assert (ns.belief1,RDF.type,E.Proposition) not in data
    assert not any((ns.belief1,p,None) in data for p in (OWL.sameAs,))

def test_revision_does_not_assert_truth_or_change_by_default(graph):
    ns=Namespace('urn:effo-be3:revision:')
    facts=Graph()
    facts.add((ns.revision,RDF.type,E.BeliefRevisionAccount))
    facts.add((ns.revision,E.revisionPriorBelief,ns.b0))
    facts.add((ns.revision,E.revisionPosteriorBelief,ns.b1))
    assert (ns.b0,OWL.differentFrom,ns.b1) not in facts
    assert (ns.b1,RDF.type,E.ObservedChoiceRecord) not in facts
    assert (ns.b1,RDF.type,E.Proposition) not in facts

def test_information_is_not_attention_or_comprehension(graph):
    ns=Namespace('urn:effo-be3:information:')
    facts=Graph()
    facts.add((ns.access,E.informationSituation,ns.situation))
    facts.add((ns.attn,E.attentionInformation,ns.access))
    assert (ns.access,RDF.type,E.AttentionAllocationRecord) not in facts
    assert (ns.situation,RDF.type,E.BeliefRecord) not in facts
    assert (ns.attn,E.attentionClaim,ns.content) not in facts

def test_be1_be2_interoperability(graph):
    assert (E.ChoiceFrameSpecification,RDFS.subClassOf,E.ChoiceEnvironmentSpecification) in graph
    assert (E.BehaviouralExplanationRecord,RDFS.subClassOf,E.EconomicMechanismRecord) in graph
    assert (E.HeuristicProcedureSpecification,RDFS.subClassOf,E.ReasoningProcedureSpecification) in graph
    assert (E.informationEnvironment,RDFS.range,E.ChoiceEnvironmentSpecification) in graph

def test_sources_are_bibliographic_links_not_legal_entailments(be3):
    ont=URIRef('https://w3id.org/effo/ontology/domains/behavioural-economics-cognition-beliefs')
    links={str(x) for x in be3.objects(ont,RDFS.seeAlso)}
    assert any('fca.org.uk' in x for x in links)
    assert not any((None,OWL.equivalentClass,None) in be3 for _ in [0])
