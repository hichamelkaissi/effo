"""IO2 competency and epistemic boundary tests; no remote access required."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
import pytest

E = Namespace('https://w3id.org/effo/')
O = URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-market-structure')
ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'ontology/domains/industrial-organisation/industrial-organisation-market-structure.ttl'
FOUNDATIONS = ROOT / 'ontology/domains/industrial-organisation/industrial-organisation-foundations.ttl'
CLASSES = {'MarketStructureSpecification', 'MarketParticipationRecord', 'MarketStructureIndicator', 'MarketPowerAssessment', 'RivalryMechanismAccount', 'CompetitionScenarioComparison'}
PROPS = {'marketStructureSpecificationScope', 'marketStructureSpecificationModel', 'marketStructureSpecificationParticipation', 'marketStructureSpecificationIndicator', 'marketStructureSpecificationClaim',
'marketParticipationRecordActor', 'marketParticipationRecordScope', 'marketParticipationRecordClaim', 'marketStructureIndicatorScope', 'marketStructureIndicatorClaim', 'marketStructureIndicatorEvidence',
'marketStructureIndicatorMethod', 'marketPowerAssessmentActor', 'marketPowerAssessmentScope', 'marketPowerAssessmentClaim', 'marketPowerAssessmentEvidence', 'marketPowerAssessmentConstraint', 'marketPowerAssessmentModel',
'rivalryMechanismAccountStructure', 'rivalryMechanismAccountConstraint', 'rivalryMechanismAccountClaim', 'rivalryMechanismAccountGame', 'competitionScenarioComparisonStructure', 'competitionScenarioComparisonPower', 'competitionScenarioComparisonClaim'}

@pytest.fixture(scope='module')
def g():
    return Graph().parse(SOURCE, format='turtle')

@pytest.fixture(scope='module')
def prior():
    return Graph().parse(FOUNDATIONS, format='turtle')

def test_versioned_import_identity(g):
    assert (O, RDF.type, OWL.Ontology) in g
    assert (O, OWL.imports, URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-foundations')) in g
    assert (O, OWL.versionIRI, migrated_version(ROOT, str(O)+'/0.1.0-alpha.1')) in g

def test_all_new_terms_are_unique_and_additive(g,prior):
    assert {str(x).removeprefix(str(E)) for x in g.subjects(RDF.type, OWL.Class)} == CLASSES
    assert {str(x).removeprefix(str(E)) for x in g.subjects(RDF.type, OWL.ObjectProperty)} == PROPS
    assert not (set(g.subjects(RDF.type, OWL.Class)) | set(g.subjects(RDF.type, OWL.ObjectProperty))) & (set(prior.subjects(RDF.type, OWL.Class)) | set(prior.subjects(RDF.type, OWL.ObjectProperty)))
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))

@pytest.mark.parametrize('name',sorted(CLASSES))
def test_class_documented(g,name):
    term=E[name]
    assert (term,RDF.type,OWL.Class) in g
    assert list(g.objects(term,RDFS.subClassOf))
    assert list(g.objects(term,RDFS.label))
    assert list(g.objects(term,RDFS.comment))

@pytest.mark.parametrize('name',sorted(PROPS))
def test_property_documented_and_qualified(g,name):
    term=E[name]
    assert (term,RDF.type,OWL.ObjectProperty) in g
    assert len(list(g.objects(term,RDFS.domain)))==1
    assert len(list(g.objects(term,RDFS.range)))==1
    assert list(g.objects(term,RDFS.label)) and list(g.objects(term,RDFS.comment))

def test_parent_classes_reused_without_redeclaration(g,prior):
    declared={x for x in g.subjects(RDF.type,OWL.Class)}
    expected={E.InformationContent, E.EconomicMechanismRecord,E.ModelComparison,E.MarketScopeAssessment,
              E.ModelSpecification,E.Proposition,E.Entity,E.EvidenceItem,E.AssessmentMethod,
              E.CompetitiveConstraintAssessment,E.GameSpecification}
    referenced={o for pred in (RDFS.domain,RDFS.range,RDFS.subClassOf) for o in g.objects(None,pred) if str(o).startswith(str(E)) and o not in declared}
    assert referenced == expected
    for term in (E.MarketScopeAssessment,E.CompetitiveConstraintAssessment):
        assert (term,RDF.type,OWL.Class) in prior

def test_weak_reasoning_entails_information_content_type(g):
    """Direct RDFS subclass consequence, independently computed on generated individuals."""
    instance=URIRef('urn:io2:novel-structure')
    assert (E.MarketStructureSpecification,RDFS.subClassOf,E.InformationContent) in g
    asserted={(instance,RDF.type,E.MarketStructureSpecification)}
    conclusion={(s,RDF.type,o) for s,p,c in asserted if p==RDF.type for o in g.objects(c,RDFS.subClassOf)}
    assert (instance,RDF.type,E.InformationContent) in conclusion

def test_non_dogmatic_axioms(g):
    for pred in (OWL.equivalentClass,OWL.disjointWith,OWL.sameAs,OWL.hasKey,OWL.propertyChainAxiom,OWL.oneOf,OWL.inverseOf):
        assert not list(g.triples((None,pred,None)))
    for cls in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.Restriction):
        assert not list(g.subjects(RDF.type,cls))
    assert not list(g.objects(None,OWL.cardinality))

def test_indicator_is_not_automatically_market_power(g):
    assert (E.MarketStructureIndicator,RDFS.subClassOf,E.MarketPowerAssessment) not in g
    assert not list(g.triples((E.MarketStructureIndicator,OWL.equivalentClass,None)))
    assert not list(g.triples((None,OWL.propertyChainAxiom,None)))
    assert (E.marketStructureSpecificationIndicator,RDFS.range,E.MarketStructureIndicator) in g
    assert (E.marketPowerAssessmentEvidence,RDFS.domain,E.MarketPowerAssessment) in g

def test_novel_cross_side_market_competing_scopes_and_mechanisms(g):
    """Compositional KG involving future platform with unsettled boundaries and asymmetric constraints."""
    data=Graph(); x=Namespace('urn:io2-unseen:')
    data.add((x.platform,RDF.type,E.Entity))
    for s in [x.scope_core,x.scope_ecosystem]: data.add((s,RDF.type,E.MarketScopeAssessment))
    for m,s in [(x.structure_narrow,x.scope_core),(x.structure_wide,x.scope_ecosystem)]:
        data.add((m,RDF.type,E.MarketStructureSpecification))
        data.add((m,E.marketStructureSpecificationScope,s))
        data.add((m,E.marketStructureSpecificationIndicator,x.concentration_measure))
    data.add((x.concentration_measure,RDF.type,E.MarketStructureIndicator))
    data.add((x.concentration_measure,E.marketStructureIndicatorClaim,x.hhi_estimate_claim))
    for explanation in [x.account_network_feedback,x.account_low_search_cost]:
        data.add((explanation,RDF.type,E.RivalryMechanismAccount))
        data.add((explanation,E.rivalryMechanismAccountStructure,x.structure_wide))
    data.add((x.comp,RDF.type,E.CompetitionScenarioComparison))
    for s in [x.structure_narrow,x.structure_wide]: data.add((x.comp,E.competitionScenarioComparisonStructure,s))
    assert len(set(data.objects(x.comp,E.competitionScenarioComparisonStructure)))==2
    assert len(set(data.subjects(E.rivalryMechanismAccountStructure,x.structure_wide)))==2
    assert len(set(data.objects(x.structure_wide,E.marketStructureSpecificationIndicator)))==1
    assert not list(data.subjects(RDF.type,E.MarketPowerAssessment))
    assert not list(data.triples((None,E.marketPowerAssessmentClaim,None)))

def test_firm_not_implied_sole_participant(g):
    assert (E.marketParticipationRecordActor,RDFS.range,E.Entity) in g
    assert (E.marketPowerAssessmentActor,RDFS.range,E.Entity) in g

def test_regulatory_sources_are_links_not_universal_rules(g):
    links={str(x) for x in g.objects(O,RDFS.seeAlso)}
    assert any('gov.uk' in x for x in links)
    assert any('eur-lex.europa.eu' in x for x in links)
    assert any('justice.gov' in x for x in links)
    text=' '.join(map(str,g.objects(O,RDFS.comment))).lower()
    assert 'threshold' in text and 'not universal' in text

def test_no_predefined_thresholds_or_legal_findings(g):
    assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))
    assert not list(g.triples((None,OWL.hasValue,None)))
    assert not list(g.triples((None,OWL.oneOf,None)))
    assert not list(g.subjects(RDF.type,E.LegalRule))
