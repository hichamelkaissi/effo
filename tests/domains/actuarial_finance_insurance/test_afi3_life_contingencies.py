"""AFI3 local RDF/OWL structural competency and epistemic boundary tests."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
URI=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-life-contingencies')
TTL=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-life-contingencies.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi3-life-contingencies.shacl.ttl'

def graph():return Graph().parse(TTL,format='turtle')

def ancestors(g,subject):
    seen=set();stack=[subject]
    while stack:
        node=stack.pop()
        if node in seen:continue
        seen.add(node);stack.extend(g.objects(node,RDFS.subClassOf))
    return seen

def test_afi3_metadata_imports_existing_foundations_only():
    g=graph()
    assert (URI,RDF.type,OWL.Ontology) in g
    assert (URI,OWL.versionIRI,migrated_version(ROOT, str(URI)+'/0.1.0-alpha.2')) in g
    assert set(g.objects(URI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-foundations')}
    assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-foundations.ttl').exists()

def test_afi3_register_matches_exact_new_vocabulary():
    g=graph();r=json.loads(REG.read_text());phase=r['phase_history']['AFI3']
    for owltype,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
        got=sorted(str(s)[len(str(E)):] for s in g.subjects(RDF.type,owltype) if str(s).startswith(str(E)))
        assert got==phase[key]
    for earlier in ['AFI1','AFI2']:
        for key in ['classes','object_properties','datatype_properties']:
            assert set(phase[key]).isdisjoint(r['phase_history'][earlier][key])
    assert set(r['new_classes'])==set().union(*(set(p['classes']) for p in r['phase_history'].values()))
    assert set(r['new_object_properties'])==set().union(*(set(p['object_properties']) for p in r['phase_history'].values()))

def test_labels_definitions_and_property_domains_are_explicit():
    g=graph();m=json.loads(REG.read_text())['phase_history']['AFI3']
    for n in m['classes']:
        assert (E[n],RDF.type,OWL.Class) in g
        assert list(g.objects(E[n],RDFS.subClassOf)) and list(g.objects(E[n],RDFS.comment)) and list(g.objects(E[n],RDFS.label))
    for n in m['object_properties']:
        assert len(list(g.objects(E[n],RDFS.domain)))==1
        assert len(list(g.objects(E[n],RDFS.range)))==1
        assert list(g.objects(E[n],RDFS.comment)) and list(g.objects(E[n],RDFS.label))

def test_multistate_models_subsume_to_general_life_models():
    g=graph()
    assert E.LifeContingencyModelAccount in ancestors(g,E.MultiStateLifeModelAccount)
    assert E.ActuarialModelAccount in ancestors(g,E.MultiStateLifeModelAccount)
    assert E.InformationContent in ancestors(g,E.LifeCourseStateSpecification)
    assert E.EvidenceAssessment in ancestors(g,E.LifeModelValidationAssessment)

def test_model_components_support_generic_kg_queries():
    g=graph()
    for p in [E.multiStateLifeModelAccountState,E.multiStateLifeModelAccountTransition]:
        assert (p,RDFS.subPropertyOf,E.multiStateLifeModelAccountComponent) in g
    assert (E.multiStateLifeModelAccountComponent,RDFS.range,E.InformationContent) in g

def test_modelled_states_not_events_and_projections_not_payments():
    g=graph()
    assert (E.LifeCourseStateSpecification,OWL.disjointWith,E.FinancialLossEvent) in g
    assert (E.LifeContingentCashFlowProjection,OWL.disjointWith,E.PaymentActivity) in g
    for n in ['LifeCourseTransitionSpecification','LifeCourseStateSpecification','LifeRiskStressScenario']:
        assert not list(g.triples((E[n],OWL.equivalentClass,None)))

def test_no_markov_or_independence_or_transition_functionality_imposed():
    g=graph()
    for p in [E.multiStateLifeModelAccountState,E.multiStateLifeModelAccountTransition,E.lifeCourseTransitionSpecificationOrigin,E.lifeCourseTransitionSpecificationDestination]:
        assert (p,RDF.type,OWL.FunctionalProperty) not in g
    assert not list(g.triples((None,OWL.hasKey,None)))

def test_unseen_state_sequence_and_competing_models_are_expressible():
    g=graph();x=Namespace('urn:afi3:synthetic:')
    g.add((x.unknownState,RDF.type,E.LifeCourseStateSpecification))
    g.add((x.transition,RDF.type,E.LifeCourseTransitionSpecification))
    g.add((x.transition,E.lifeCourseTransitionSpecificationDestination,x.unknownState))
    g.add((x.candidateA,RDF.type,E.MultiStateLifeModelAccount))
    g.add((x.candidateB,RDF.type,E.SurvivalModelAccount))
    g.add((x.comparison,RDF.type,E.LifeModelComparisonAccount))
    for m in [x.candidateA,x.candidateB]:g.add((x.comparison,E.lifeModelComparisonAccountCandidate,m))
    assert len(set(g.objects(x.comparison,E.lifeModelComparisonAccountCandidate)))==2
    assert not list(g.triples((x.unknownState,RDF.type,E.FinancialLossEvent)))
    assert not list(g.triples((x.transition,RDF.type,E.PaymentActivity)))

def test_advisory_shacl_does_not_impose_completeness_or_closed_world():
    g=Graph().parse(SH,format='turtle');s=Namespace('http://www.w3.org/ns/shacl#')
    assert (E.AFI3LifeModelShape,RDF.type,s.NodeShape) in g
    assert not list(g.triples((None,s.closed,None)))
    assert not list(g.triples((None,s.minCount,None)))

def test_roundtrip_and_no_redefinition_of_foundation():
    g=graph();h=Graph().parse(data=g.serialize(format='turtle'),format='turtle')
    assert len(g)==len(h)
    for existing in [E.ActuarialModelAccount,E.InsuranceExperienceAccount,E.PaymentActivity,E.FinancialLossEvent]:
        assert (existing,RDF.type,OWL.Class) not in g
