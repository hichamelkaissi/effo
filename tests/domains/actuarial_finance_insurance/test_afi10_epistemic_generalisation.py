"""AFI10 competency tests: ontology contracts, safe entailments and synthetic novel research.

The local reference evaluator exercises the specified 2-hop documentation chains;
it is *not* an OWL 2 DL or HermiT reasoner and cannot certify complete consistency.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from collections import defaultdict
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
from rdflib.collection import Collection

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
ONT=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-epistemic-generalisation')
ONTDIR=ROOT/'ontology/domains/actuarial-finance-insurance'
SCHEMA=ONTDIR/'actuarial-finance-insurance-epistemic-generalisation.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SHACL=ROOT/'constraints/domains/actuarial-finance-insurance/afi10-epistemic-generalisation.shacl.ttl'
EXAMPLES=ROOT/'tests/fixtures/actuarial_finance_insurance/afi10_unseen_case.ttl'
EX=Namespace('urn:effo:afi10:synthetic#')

@pytest.fixture(scope='module')
def g():return Graph().parse(SCHEMA,format='turtle')
@pytest.fixture(scope='module')
def data():return Graph().parse(EXAMPLES,format='turtle')
@pytest.fixture(scope='module')
def register():return json.loads(REG.read_text(encoding='utf-8'))

def ancestors(graph,cls):
    seen=set();frontier=[cls]
    while frontier:
        x=frontier.pop()
        if x in seen: continue
        seen.add(x)
        frontier.extend(graph.objects(x,RDFS.subClassOf))
    return seen

def info_chain_entailments(schema,data):
    """Targeted two-hop chain evaluation over assertion-level data; no domain/range truth promotion.

    Complements the test of OWL axiom syntax; does not replace an OWL reasoner.
    """
    inferred=Graph()
    for superp,_,node in schema.triples((None,OWL.propertyChainAxiom,None)):
        chain=list(Collection(schema,node))
        assert len(chain)==2
        first,second=chain
        for s,_,mid in data.triples((None,first,None)):
            for target in data.objects(mid,second):
                inferred.add((s,superp,target))
    return inferred

def test_metadata_imports_and_distinct_ontology_name(g):
    assert set(g.subjects(RDF.type,OWL.Ontology))=={ONT}
    assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in g
    names=set(map(str,g.objects(ONT,OWL.imports)))
    assert names=={
      'https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-valuation-hedging',
      'https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-life-contingencies',
      'https://w3id.org/effo/ontology/extensions/epistemology/guarded-cross-domain-generalisation',
      'https://w3id.org/effo/ontology/extensions/scoped-conditional-inference',
      'https://w3id.org/effo/ontology/epistemic-evaluation',
    }

def test_registry_matches_new_vocabulary(g,register):
    p=register['phase_history']['AFI10']
    assert register['phase']=='AFI10'
    for kind,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
        actual=sorted(str(x)[len(str(E)):] for x in g.subjects(RDF.type,kind) if str(x).startswith(str(E)))
        assert actual==p[key]
    assert len(p['classes'])==15 and len(p['object_properties'])==70 and not p['datatype_properties']
    assert register['ontology_iris']['AFI10']==str(ONT)

@pytest.mark.parametrize('leaf,ancestor',[
    ('ActuarialCrossDomainInquiry','ActuarialInsuranceInquiry'),
    ('ActuarialMechanismHypothesisAccount','EconomicMechanismRecord'),
    ('ActuarialGeneralisationArgument','ScopedGeneralisationAssessment'),
    ('ActuarialDefeaterReview','DefeaterAssessment'),
    ('ActuarialCandidateKGStatement','InformationContent'),
    ('ActuarialRegulatoryScopeAssessment','EvidenceAssessment'),
    ('ActuarialRegulatoryScopeAssessment','RegulatoryApplicabilityAssessment'),
    ('ActuarialConditionalResultAccount','InformationContent'),
])
def test_semantic_reuse(g,leaf,ancestor):
    assert E[ancestor] in ancestors(g,E[leaf])

@pytest.mark.parametrize('term',[
    'ActuarialCandidateKGStatement',
    'ActuarialCounterfactualAccount',
    'ActuarialConditionalResultAccount',
    'ActuarialMechanismHypothesisAccount',
])
def test_description_not_payment(g,term):
    assert (E[term],OWL.disjointWith,E.PaymentActivity) in g


def test_new_classes_properties_are_documented_and_not_functional(g,register):
    phase=register['phase_history']['AFI10']
    for name in phase['classes']:
        iri=E[name]
        assert (iri,RDF.type,OWL.Class) in g
        parents = set(g.objects(iri, RDFS.subClassOf))
        if iri == E.ActuarialRegulatoryScopeAssessment:
            assert parents == {E.EvidenceAssessment, E.RegulatoryApplicabilityAssessment}
        else:
            assert len(parents) == 1
        assert list(g.objects(iri,RDFS.label))
        assert list(g.objects(iri,RDFS.comment))
    for name in phase['object_properties']:
        iri=E[name]
        assert (iri,RDF.type,OWL.ObjectProperty) in g
        assert len(list(g.objects(iri,RDFS.domain)))==1
        assert len(list(g.objects(iri,RDFS.range)))==1
        assert list(g.objects(iri,RDFS.label)) and list(g.objects(iri,RDFS.comment))
        assert (iri,RDF.type,OWL.FunctionalProperty) not in g


def test_property_chains_only_index_source_proposition_and_defeater(g):
    observed={}
    for superp,_,head in g.triples((None,OWL.propertyChainAxiom,None)):
        observed[str(superp).split('/')[-1]]=[str(x).split('/')[-1] for x in Collection(g,head)]
    assert observed=={
      'actuarialReasoningDossierCaseIndexedProposition':['actuarialReasoningDossierCaseCandidateStatement','actuarialCandidateKGStatementProposition'],
      'actuarialReasoningDossierCaseIndexedSource':['actuarialReasoningDossierCaseCandidateStatement','actuarialCandidateKGStatementSource'],
      'actuarialReasoningDossierCaseIndexedDefeater':['actuarialReasoningDossierCaseAssessment','actuarialKGQualificationAssessmentDefeater'],
    }
    forbidden={OWL.sameAs,OWL.equivalentClass,OWL.hasKey,OWL.oneOf,OWL.allValuesFrom,OWL.someValuesFrom}
    assert not [(s,p,o) for s,p,o in g if p in forbidden]


def test_information_only_forward_chain_inference(g,data):
    entailed=info_chain_entailments(g,data)
    assert (EX.caseA,E.actuarialReasoningDossierCaseIndexedProposition,EX.projectedLiquidityShortfall) in entailed
    assert (EX.caseA,E.actuarialReasoningDossierCaseIndexedSource,EX.source2026v1) in entailed
    assert (EX.caseA,E.actuarialReasoningDossierCaseIndexedDefeater,EX.reviewDefeater) in entailed
    assert len(entailed)==3
    # Neither case indices nor observation/source citations entail real economic events.
    forbidden={E.PaymentActivity,E.FinancialLossEvent,E.ConfirmedRegulatoryCompliance}
    assert not [(s,p,o) for s,p,o in entailed if p==RDF.type and o in forbidden]


def test_unseen_multidomain_case_remains_a_candidate(data):
    for cls,obj in [
      (E.SurvivalModelAccount,EX.survivalModel),
      (E.AggregateLossModelAccount,EX.aggregateLossModel),
      (E.InsuranceCapitalModelAccount,EX.capitalModel),
      (E.ActuarialValuationModelAccount,EX.hybridValuationModel),
      (E.ActuarialMechanismHypothesisAccount,EX.unfamiliarMechanism),
    ]:
        assert (obj,RDF.type,cls) in data
    assert (EX.unfamiliarMechanism,E.actuarialMechanismHypothesisAccountModel,EX.hybridValuationModel) in data
    assert (EX.candidateKG,E.actuarialCandidateKGStatementProposition,EX.projectedLiquidityShortfall) in data
    assert not list(data.triples((EX.projectedLiquidityShortfall,RDF.type,E.FinancialLossEvent)))


def test_rival_interpretations_and_contested_transfer(data):
    assert (EX.altInterpretation,E.actuarialClaimInterpretationAccountContext,EX['2026PilotContext']) in data
    assert (EX.claimedBenefit,E.actuarialClaimInterpretationAccountContext,EX.counterfactualContext) in data
    assert (EX.transfer,E.actuarialGeneralisationArgumentWarrant,EX.transferWarrant) in data
    assert (EX.transfer,E.actuarialGeneralisationArgumentChallenge,EX.challenger) in data
    assert (EX.review,E.actuarialKGQualificationAssessmentDefeater,EX.reviewDefeater) in data
    assert (EX.transfer,RDF.type,E.ActuarialGeneralisationArgument) in data
    assert not list(data.triples((EX.transfer,OWL.sameAs,None)))


def test_portability_reuses_directional_context_links(g):
    extension = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    schema = g + extension
    assert ancestors(schema, E.ActuarialAssumptionPortabilityAssessment) >= {
        E.ContextTransferAssessment,
        E.EvidenceAssessment,
    }
    for predicate in (E.transferSourceContext, E.transferTargetContext):
        assert (predicate, RDFS.domain, E.ContextTransferAssessment) in schema
        assert (predicate, RDFS.range, E.Context) in schema
    assert (E.actuarialAssumptionPortabilityAssessmentAssumption, RDFS.range, E.ActuarialAssumptionSet) in schema


def test_factuality_and_regulatory_guards(g,data):
    for bad in (E.ActualPayment,E.PaymentActivity,E.ConfirmedRegulatoryCompliance,E.FinancialLossEvent):
        assert (EX.candidateKG,RDF.type,bad) not in data
        assert (EX.projectedLiquidityShortfall,RDF.type,bad) not in data
    assert not list(g.triples((None,OWL.equivalentProperty,None)))
    assert not list(g.triples((None,OWL.disjointUnionOf,None)))


def test_sparql_retrieves_source_qualified_claim(g,data):
    rows=list(data.query('''PREFIX e: <https://w3id.org/effo/>
      SELECT ?claim ?source ?context WHERE {
      ?candidate a e:ActuarialCandidateKGStatement ;
                 e:actuarialCandidateKGStatementProposition ?claim ;
                 e:actuarialCandidateKGStatementSource ?source ;
                 e:actuarialCandidateKGStatementContext ?context .
      }'''))
    assert rows==[(EX.projectedLiquidityShortfall,EX.source2026v1,EX.counterfactualContext)]


def test_advisory_shacl_is_warning_not_closed_world():
    sh=Namespace('http://www.w3.org/ns/shacl#')
    graph=Graph().parse(SHACL,format='turtle')
    shapes=['AFI10CandidateStatementShape','AFI10GeneralisationShape','AFI10KGQualificationShape','AFI10RegulatoryScopeShape']
    for name in shapes:
        assert (E[name],RDF.type,sh.NodeShape) in graph
        assert (E[name],sh.severity,sh.Warning) in graph
        for shape in graph.objects(E[name],sh.property):
            assert (shape,sh.severity,sh.Warning) in graph
            assert int(graph.value(shape,sh.minCount))==1  # advisory completeness warning only


def test_shape_min_count_reference_check_is_nonblocking(data):
    """Small reference check for minCount 1 on fixture; not full SHACL engine."""
    sh=Namespace('http://www.w3.org/ns/shacl#')
    graph=Graph().parse(SHACL,format='turtle')
    for shape in graph.subjects(RDF.type,sh.NodeShape):
        target=graph.value(shape,sh.targetClass)
        for node in data.subjects(RDF.type,target):
            for restriction in graph.objects(shape,sh.property):
                pred=graph.value(restriction,sh.path)
                count=int(graph.value(restriction,sh.minCount))
                assert len(list(data.objects(node,pred)))>=count,(node,pred)
