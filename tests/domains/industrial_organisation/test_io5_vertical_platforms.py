"""IO5 acceptance: context-qualified vertical markets, platforms and unforeseen cases.
Run: python -m pytest -q -p no:cacheprovider tests/domains/industrial_organisation/
"""
from pathlib import Path
from zipfile import ZipFile
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / 'ontology/domains/industrial-organisation'
CURRENT = DIR / 'industrial-organisation-vertical-platforms.ttl'
PREVIOUS = ['industrial-organisation-foundations.ttl','industrial-organisation-market-structure.ttl','industrial-organisation-pricing-demand.ttl','industrial-organisation-dynamics.ttl']
CLASSES = ['VerticalRelationshipSpecification', 'VerticalContractAccount', 'BargainingInteractionAccount', 'VerticalForeclosureAccount', 'SuccessiveMarkupsAccount', 'PlatformIntermediationSpecification', 'PlatformSideSpecification', 'CrossSideEffectAccount', 'NetworkCompatibilityAccount', 'VerticalPlatformScenarioComparison']
PROPERTIES = ['ioVerticalModel', 'ioVerticalScope', 'ioVerticalUpstream', 'ioVerticalDownstream', 'ioVerticalClaim', 'ioContractRelationship', 'ioContractAgreement', 'ioContractClaim', 'ioContractEvidence', 'ioBargainGame', 'ioBargainClaim', 'ioBargainAgreement', 'ioForeclosureRelation', 'ioForeclosureConstraint', 'ioForeclosureClaim', 'ioForeclosureEvidence', 'ioMarkupRelation', 'ioMarkupModel', 'ioMarkupClaim', 'ioPlatformModel', 'ioPlatformScope', 'ioPlatformSide', 'ioPlatformClaim', 'ioSideParticipant', 'ioSideContext', 'ioCrossSidePlatform', 'ioCrossSideSource', 'ioCrossSideTarget', 'ioCrossSideClaim', 'ioCrossSideEvidence', 'ioCompatibilityPlatform', 'ioCompatibilityClaim', 'ioScenarioModel', 'ioScenarioCandidate', 'ioScenarioClaim', 'ioScenarioEvidence']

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
      (x.machine,E.ioPlatformSide,x.platformSide1),
      (x.machine,E.ioPlatformSide,x.platformSide2),
      (x.machine,E.ioPlatformSide,x.platformSide3),
      (x.hypothesis1,RDF.type,E.CrossSideEffectAccount),
      (x.hypothesis2,RDF.type,E.NetworkCompatibilityAccount),
      (x.hypothesis1,E.ioCrossSidePlatform,x.machine),
      (x.hypothesis1,E.ioCrossSideSource,x.platformSide1),
      (x.hypothesis1,E.ioCrossSideTarget,x.platformSide3),
      (x.hypothesis1,E.ioCrossSideClaim,x.claim1),
      (x.hypothesis2,E.ioCompatibilityClaim,x.claim2),
      (x.compare,RDF.type,E.VerticalPlatformScenarioComparison),
      (x.compare,E.ioScenarioCandidate,x.hypothesis1),
      (x.compare,E.ioScenarioCandidate,x.hypothesis2),
      (x.compare,E.ioScenarioClaim,x.counterfactual),
    ]:case.add(triple)
    assert len(set(case.objects(x.machine,E.ioPlatformSide)))==3
    assert len(set(case.objects(x.compare,E.ioScenarioCandidate)))==2
    assert not list(case.triples((x.machine,E.ioForeclosureClaim,None)))
    assert not list(case.triples((x.machine,E.ioContractAgreement,None)))
    assert not list(case.triples((x.machine,E.assessmentConclusion,None)))

def test_candidate_contract_does_not_create_actual_agreement(g):
    x=Namespace('urn:io5:contract/')
    case=Graph()
    case.add((x.proposal,RDF.type,E.VerticalContractAccount))
    case.add((x.proposal,E.ioContractClaim,x.proposedTerms))
    case.add((x.rival,RDF.type,E.VerticalForeclosureAccount))
    case.add((x.rival,E.ioForeclosureClaim,x.rivalClaim))
    assert not list(case.triples((None,E.ioContractAgreement,None)))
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

def test_zip_is_source_only_when_present():
    z=ROOT/'EFFO-X-IO5-Vertical-Contracts-Platforms-Networks.zip'
    if not z.exists(): pytest.skip('ZIP is delivered separately from repository source tree')
    with ZipFile(z) as f:
        names=f.namelist()
        assert len(names)==2
        assert all(n.endswith(('.ttl','.py')) for n in names)
        assert f.testzip() is None
