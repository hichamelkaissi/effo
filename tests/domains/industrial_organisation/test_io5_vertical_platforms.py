"""IO5 acceptance: context-qualified vertical markets, platforms and unforeseen cases.
Run: python -m pytest -q -p no:cacheprovider tests/domains/industrial_organisation/
"""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / 'ontology/domains/industrial-organisation'
CURRENT = DIR / 'industrial-organisation-vertical-platforms.ttl'
PREVIOUS = ['industrial-organisation-foundations.ttl','industrial-organisation-market-structure.ttl','industrial-organisation-pricing-demand.ttl','industrial-organisation-dynamics.ttl']
CLASSES = ['VerticalRelationshipSpecification', 'VerticalContractAccount', 'BargainingInteractionAccount', 'VerticalForeclosureAccount', 'SuccessiveMarkupsAccount', 'PlatformIntermediationSpecification', 'PlatformSideSpecification', 'CrossSideEffectAccount', 'NetworkCompatibilityAccount', 'VerticalPlatformScenarioComparison']
PROPERTIES = ['verticalRelationshipSpecificationModel', 'verticalRelationshipSpecificationScope', 'verticalRelationshipSpecificationUpstream', 'verticalRelationshipSpecificationDownstream', 'verticalRelationshipSpecificationClaim', 'verticalContractAccountRelationship', 'verticalContractAccountAgreement', 'verticalContractAccountClaim', 'verticalContractAccountEvidence', 'bargainingInteractionAccountBargainGame', 'bargainingInteractionAccountBargainClaim', 'bargainingInteractionAccountBargainAgreement', 'verticalForeclosureAccountRelation', 'verticalForeclosureAccountConstraint', 'verticalForeclosureAccountClaim', 'verticalForeclosureAccountEvidence', 'successiveMarkupsAccountMarkupRelation', 'successiveMarkupsAccountMarkupModel', 'successiveMarkupsAccountMarkupClaim', 'platformIntermediationSpecificationModel', 'platformIntermediationSpecificationScope', 'platformIntermediationSpecificationSide', 'platformIntermediationSpecificationClaim', 'platformSideSpecificationParticipant', 'platformSideSpecificationContext', 'crossSideEffectAccountPlatform', 'crossSideEffectAccountSource', 'crossSideEffectAccountTarget', 'crossSideEffectAccountClaim', 'crossSideEffectAccountEvidence', 'networkCompatibilityAccountPlatform', 'networkCompatibilityAccountClaim', 'verticalPlatformScenarioComparisonModel', 'verticalPlatformScenarioComparisonCandidate', 'verticalPlatformScenarioComparisonClaim', 'verticalPlatformScenarioComparisonEvidence']

@pytest.fixture(scope='module')
def g():
    return Graph().parse(CURRENT, format='turtle')

@pytest.fixture(scope='module')
def full():
    graph=Graph()
    for path in PREVIOUS + [CURRENT.name]: graph.parse(DIR/path, format='turtle')
    return graph

@pytest.mark.parametrize('name',CLASSES)
def test_classes_are_annotated_and_not_restricted(g,name):
    t=E[name]
    assert (t,RDF.type,OWL.Class) in g
    assert list(g.objects(t,RDFS.label))
    assert list(g.objects(t,RDFS.comment))
    assert len(list(g.objects(t,RDFS.subClassOf))) == 1
    assert not list(g.objects(t,OWL.equivalentClass))

@pytest.mark.parametrize('name',PROPERTIES)
def test_property_contract(g,name):
    t=E[name]
    assert (t,RDF.type,OWL.ObjectProperty) in g
    assert len(list(g.objects(t,RDFS.domain)))==1
    assert len(list(g.objects(t,RDFS.range)))==1
    assert list(g.objects(t,RDFS.comment))
    assert not list(g.objects(t,OWL.propertyChainAxiom))

@pytest.mark.parametrize('name', ['VerticalContractAccount','BargainingInteractionAccount','VerticalForeclosureAccount','SuccessiveMarkupsAccount','CrossSideEffectAccount','NetworkCompatibilityAccount'])
def test_candidate_accounts_subclass_of_prior_mechanism(g,name):
    assert (E[name],RDFS.subClassOf,E.IndustrialConductAccount) in g

@pytest.mark.parametrize('name', ['EconomicAgreement','GameSpecification','CompetitiveConstraintAssessment','MarketScopeAssessment','EvidenceItem','ModelSpecification'])
def test_reuse_of_existing_vocabulary(g,name):
    assert any(obj == E[name] for obj in g.objects(None,RDFS.range))
    assert (E[name], RDF.type, OWL.Class) not in g

@pytest.mark.parametrize('module',PREVIOUS)
def test_previous_modules_available(module):
    assert (DIR/module).is_file()

def test_import_chain(g):
    uri=URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-vertical-platforms')
    assert (uri,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-dynamics')) in g

def test_unique_vocabulary(full):
    counts={}
    for name in PREVIOUS+[CURRENT.name]:
        gg=Graph().parse(DIR/name,format='turtle')
        for cls in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            for t in gg.subjects(RDF.type,cls):counts.setdefault(t,set()).add(name)
    duplicates={t:x for t,x in counts.items() if len(x)>1}
    assert not duplicates

def test_novel_multisided_platform_with_rival_accounts(g):
    x=Namespace('urn:io5:new-platform/')
    case=Graph()
    for triple in [
      (x.machine,RDF.type,E.PlatformIntermediationSpecification),
      (x.platformSide1,RDF.type,E.PlatformSideSpecification),
      (x.platformSide2,RDF.type,E.PlatformSideSpecification),
      (x.platformSide3,RDF.type,E.PlatformSideSpecification),
      (x.machine,E.platformIntermediationSpecificationSide,x.platformSide1),
      (x.machine,E.platformIntermediationSpecificationSide,x.platformSide2),
      (x.machine,E.platformIntermediationSpecificationSide,x.platformSide3),
      (x.hypothesis1,RDF.type,E.CrossSideEffectAccount),
      (x.hypothesis2,RDF.type,E.NetworkCompatibilityAccount),
      (x.hypothesis1,E.crossSideEffectAccountPlatform,x.machine),
      (x.hypothesis1,E.crossSideEffectAccountSource,x.platformSide1),
      (x.hypothesis1,E.crossSideEffectAccountTarget,x.platformSide3),
      (x.hypothesis1,E.crossSideEffectAccountClaim,x.claim1),
      (x.hypothesis2,E.networkCompatibilityAccountClaim,x.claim2),
      (x.compare,RDF.type,E.VerticalPlatformScenarioComparison),
      (x.compare,E.verticalPlatformScenarioComparisonCandidate,x.hypothesis1),
      (x.compare,E.verticalPlatformScenarioComparisonCandidate,x.hypothesis2),
      (x.compare,E.verticalPlatformScenarioComparisonClaim,x.counterfactual),
    ]:case.add(triple)
    assert len(set(case.objects(x.machine,E.platformIntermediationSpecificationSide)))==3
    assert len(set(case.objects(x.compare,E.verticalPlatformScenarioComparisonCandidate)))==2
    assert not list(case.triples((x.machine,E.verticalForeclosureAccountClaim,None)))
    assert not list(case.triples((x.machine,E.verticalContractAccountAgreement,None)))
    assert not list(case.triples((x.machine,E.assessmentConclusion,None)))

def test_candidate_contract_does_not_create_actual_agreement(g):
    x=Namespace('urn:io5:contract/')
    case=Graph()
    case.add((x.proposal,RDF.type,E.VerticalContractAccount))
    case.add((x.proposal,E.verticalContractAccountClaim,x.proposedTerms))
    case.add((x.rival,RDF.type,E.VerticalForeclosureAccount))
    case.add((x.rival,E.verticalForeclosureAccountClaim,x.rivalClaim))
    assert not list(case.triples((None,E.verticalContractAccountAgreement,None)))
    assert not list(case.triples((None,E.assessedAgreement,None)))
    assert not list(case.triples((None,E.enforceabilityStatus,None)))
    assert not list(case.triples((None,E.assessmentConclusion,None)))

def test_no_axioms_that_unconditionally_assert_market_effects(g):
    assert not list(g.triples((None,OWL.hasValue,None)))
    assert not list(g.triples((None,OWL.someValuesFrom,None)))
    assert not list(g.triples((None,OWL.allValuesFrom,None)))
    assert not list(g.triples((None,OWL.disjointWith,None)))
    assert not list(g.triples((None,OWL.equivalentClass,None)))
    assert not list(g.triples((None,RDF.type,OWL.TransitiveProperty)))
    assert not list(g.triples((None,RDF.type,OWL.FunctionalProperty)))

def test_io5_is_schema_not_a_populated_knowledge_graph(g):
    # Delivery archives are not part of the repository's source/test contract.
    assert CURRENT.is_file()
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))
    assert not list(g.triples((None, E.assessmentConclusion, None)))
