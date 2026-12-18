"""IEH6: market, firm, state, mixed governance and coordination KG competency tests.
Full EFFO checkout gate is mandatory in CI and deliberately excluded only in isolated ZIP staging.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL
import pytest
ROOT=Path(__file__).resolve().parents[3]
F=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-markets-firms-states-coordination.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-markets-firms-states-coordination')
IMPORTS={URIRef(x) for x in ['https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-political-economy-power-collective-action', 'https://w3id.org/effo/ontology/domains/industrial-organisation-foundations', 'https://w3id.org/effo/ontology/domains/corporate-finance-governance', 'https://w3id.org/effo/ontology/domains/public-economics/collective-provision-assessments', 'https://w3id.org/effo/ontology/domains/industrial-organisation-vertical-platforms']}
CLASSES={'InstitutionalBoundaryInteractionAssessment': 'EvidenceAssessment',
 'InstitutionalCoordinationComplementarityAssessment': 'EvidenceAssessment',
 'InstitutionalCoordinationMechanismComparison': 'InformationContent',
 'InstitutionalCoordinationSubstitutionAssessment': 'EvidenceAssessment',
 'InstitutionalFirmOrganisationAccount': 'InformationContent',
 'InstitutionalMarketCoordinationAccount': 'InformationContent',
 'InstitutionalPublicAuthorityAccount': 'InformationContent',
 'InstitutionalPublicPrivateArrangementAccount': 'InformationContent'}
PROPERTIES={'institutionalBoundaryInteractionAssessmentAuthority': ('InstitutionalBoundaryInteractionAssessment', 'InstitutionalPublicAuthorityAccount'),
 'institutionalBoundaryInteractionAssessmentClaim': ('InstitutionalBoundaryInteractionAssessment', 'Proposition'),
 'institutionalBoundaryInteractionAssessmentContext': ('InstitutionalBoundaryInteractionAssessment', 'Context'),
 'institutionalBoundaryInteractionAssessmentFirm': ('InstitutionalBoundaryInteractionAssessment', 'InstitutionalFirmOrganisationAccount'),
 'institutionalBoundaryInteractionAssessmentMarket': ('InstitutionalBoundaryInteractionAssessment', 'InstitutionalMarketCoordinationAccount'),
 'institutionalBoundaryInteractionAssessmentSource': ('InstitutionalBoundaryInteractionAssessment', 'SourceVersion'),
 'institutionalCoordinationMechanismComparisonAlternative': ('InstitutionalCoordinationMechanismComparison',
                               'InstitutionalCoordinationSubstitutionAssessment'),
 'institutionalCoordinationMechanismComparisonClaim': ('InstitutionalCoordinationMechanismComparison', 'Proposition'),
 'institutionalCoordinationMechanismComparisonComplementarity': ('InstitutionalCoordinationMechanismComparison',
                                   'InstitutionalCoordinationComplementarityAssessment'),
 'institutionalCoordinationMechanismComparisonMarket': ('InstitutionalCoordinationMechanismComparison', 'InstitutionalMarketCoordinationAccount'),
 'institutionalCoordinationMechanismComparisonMixed': ('InstitutionalCoordinationMechanismComparison',
                         'InstitutionalPublicPrivateArrangementAccount'),
 'institutionalCoordinationMechanismComparisonSource': ('InstitutionalCoordinationMechanismComparison', 'SourceVersion'),
 'institutionalCoordinationComplementarityAssessmentClaim': ('InstitutionalCoordinationComplementarityAssessment', 'Proposition'),
 'institutionalCoordinationComplementarityAssessmentContext': ('InstitutionalCoordinationComplementarityAssessment', 'Context'),
 'institutionalCoordinationComplementarityAssessmentEvidence': ('InstitutionalCoordinationComplementarityAssessment', 'EvidenceItem'),
 'institutionalCoordinationComplementarityAssessmentFirst': ('InstitutionalCoordinationComplementarityAssessment', 'InformationContent'),
 'institutionalCoordinationComplementarityAssessmentMechanism': ('InstitutionalCoordinationComplementarityAssessment', 'EconomicMechanismRecord'),
 'institutionalCoordinationComplementarityAssessmentSecond': ('InstitutionalCoordinationComplementarityAssessment', 'InformationContent'),
 'institutionalFirmOrganisationAccountClaim': ('InstitutionalFirmOrganisationAccount', 'Proposition'),
 'institutionalFirmOrganisationAccountContext': ('InstitutionalFirmOrganisationAccount', 'Context'),
 'institutionalFirmOrganisationAccountGovernance': ('InstitutionalFirmOrganisationAccount', 'GovernanceArrangementSpecification'),
 'institutionalFirmOrganisationAccountOrganisation': ('InstitutionalFirmOrganisationAccount', 'Entity'),
 'institutionalFirmOrganisationAccountRule': ('InstitutionalFirmOrganisationAccount', 'InstitutionalRule'),
 'institutionalFirmOrganisationAccountTransaction': ('InstitutionalFirmOrganisationAccount', 'InstitutionalTransactionAccount'),
 'institutionalMarketCoordinationAccountActor': ('InstitutionalMarketCoordinationAccount', 'Entity'),
 'institutionalMarketCoordinationAccountClaim': ('InstitutionalMarketCoordinationAccount', 'Proposition'),
 'institutionalMarketCoordinationAccountConduct': ('InstitutionalMarketCoordinationAccount', 'IndustrialConductAccount'),
 'institutionalMarketCoordinationAccountRule': ('InstitutionalMarketCoordinationAccount', 'InstitutionalRule'),
 'institutionalMarketCoordinationAccountScope': ('InstitutionalMarketCoordinationAccount', 'MarketScopeAssessment'),
 'institutionalMarketCoordinationAccountSource': ('InstitutionalMarketCoordinationAccount', 'SourceVersion'),
 'institutionalPublicPrivateArrangementAccountMixedActor': ('InstitutionalPublicPrivateArrangementAccount', 'Entity'),
 'institutionalPublicPrivateArrangementAccountMixedClaim': ('InstitutionalPublicPrivateArrangementAccount', 'Proposition'),
 'institutionalPublicPrivateArrangementAccountMixedFinance': ('InstitutionalPublicPrivateArrangementAccount', 'PublicFinanceArrangementSpecification'),
 'institutionalPublicPrivateArrangementAccountMixedGovernance': ('InstitutionalPublicPrivateArrangementAccount', 'GovernanceArrangementSpecification'),
 'institutionalPublicPrivateArrangementAccountMixedRelationship': ('InstitutionalPublicPrivateArrangementAccount', 'VerticalRelationshipSpecification'),
 'institutionalPublicPrivateArrangementAccountMixedSource': ('InstitutionalPublicPrivateArrangementAccount', 'SourceVersion'),
 'institutionalPublicAuthorityAccountSubject': ('InstitutionalPublicAuthorityAccount', 'Entity'),
 'institutionalPublicAuthorityAccountClaim': ('InstitutionalPublicAuthorityAccount', 'Proposition'),
 'institutionalPublicAuthorityAccountFinance': ('InstitutionalPublicAuthorityAccount', 'PublicFinanceArrangementSpecification'),
 'institutionalPublicAuthorityAccountProvision': ('InstitutionalPublicAuthorityAccount', 'CollectiveProvisionAssessmentSpecification'),
 'institutionalPublicAuthorityAccountRule': ('InstitutionalPublicAuthorityAccount', 'InstitutionalRule'),
 'institutionalPublicAuthorityAccountSource': ('InstitutionalPublicAuthorityAccount', 'SourceVersion'),
 'institutionalCoordinationSubstitutionAssessmentClaim': ('InstitutionalCoordinationSubstitutionAssessment', 'Proposition'),
 'institutionalCoordinationSubstitutionAssessmentContext': ('InstitutionalCoordinationSubstitutionAssessment', 'Context'),
 'institutionalCoordinationSubstitutionAssessmentEvidence': ('InstitutionalCoordinationSubstitutionAssessment', 'EvidenceItem'),
 'institutionalCoordinationSubstitutionAssessmentFirst': ('InstitutionalCoordinationSubstitutionAssessment', 'InformationContent'),
 'institutionalCoordinationSubstitutionAssessmentMechanism': ('InstitutionalCoordinationSubstitutionAssessment', 'EconomicMechanismRecord'),
 'institutionalCoordinationSubstitutionAssessmentSecond': ('InstitutionalCoordinationSubstitutionAssessment', 'InformationContent')}
@pytest.fixture(scope='module')
def graph():return Graph().parse(F,format='turtle')

def test_ontology_identity_version_and_canonical_imports(graph):
    assert set(graph.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in graph
    assert set(graph.objects(I,OWL.imports))==IMPORTS

def test_exact_ieh6_vocabulary_and_collision_free_addition(graph):
    assert set(graph.subjects(RDF.type,OWL.Class))=={E[n] for n in CLASSES}
    assert set(graph.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in PROPERTIES}
    assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))
    predecessors=sorted(F.parent.glob('institutional-economic-history-*.ttl'))
    assert len(predecessors)>=6
    for path in predecessors:
        if path==F:continue
        older=Graph().parse(path,format='turtle')
        for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(graph.subjects(RDF.type,k)).isdisjoint(set(older.subjects(RDF.type,k)))

@pytest.mark.parametrize('name,parent', sorted(CLASSES.items()))
def test_class_parent_and_labels(graph,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in graph
    assert list(graph.objects(E[name],RDFS.comment)) and list(graph.objects(E[name],RDFS.label))

@pytest.mark.parametrize('name,pair', sorted(PROPERTIES.items()))
def test_property_signatures_and_labels(graph,name,pair):
    dom,ran=pair
    assert (E[name],RDFS.domain,E[dom]) in graph
    assert (E[name],RDFS.range,E[ran]) in graph
    assert list(graph.objects(E[name],RDFS.comment)) and list(graph.objects(E[name],RDFS.label))

@pytest.mark.parametrize('name', sorted(PROPERTIES))
def test_no_unwarranted_inferences_from_properties(graph,name):
    for p in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,RDFS.subPropertyOf):
        assert not list(graph.objects(E[name],p))
    for k in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.SymmetricProperty,OWL.TransitiveProperty):
        assert (E[name],RDF.type,k) not in graph

@pytest.mark.parametrize('p', [OWL.equivalentClass,OWL.disjointWith,OWL.oneOf,OWL.unionOf,OWL.intersectionOf,OWL.complementOf,OWL.hasKey,OWL.sameAs,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality])
def test_no_forced_taxonomy_cardinality_or_class_equivalence(graph,p):
    assert not list(graph.triples((None,p,None)))

def test_no_prior_vocabulary_redefinition(graph):
    for n in ('MarketScopeAssessment','IndustrialConductAccount','GovernanceArrangementSpecification','PublicFinanceArrangementSpecification','CollectiveProvisionAssessmentSpecification','VerticalRelationshipSpecification','Organisation','Firm','EconomicMechanismRecord','EconomicRight','InstitutionalRule'):
        assert (E[n],RDF.type,OWL.Class) not in graph

def test_official_version_and_scope_disclaimers(graph):
    links={str(x) for x in graph.objects(I,RDFS.seeAlso)}
    assert any('oecd.org' in x and '2024' in x for x in links)
    assert any('uncitral.un.org/en/lgppp' in x for x in links)
    assert any('unstats.un.org' in x for x in links)
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))

@pytest.mark.parametrize('case',('medieval-merchant-commune','public-platform-hybrid','ai-agent-commons','informal-credit-network','state-managed-market','mixed-ownership-utility','unknown-future-coordinator','historical-trade-guild','financial-clearing-house','shared-resource-consortium','cross-border-platform','archival-public-private-status'))
def test_unseen_institutional_coordination_kg_preserves_plurality(graph,case):
    n=Namespace('urn:effo:ieh6:'+case+':')
    g=Graph()
    for subj,cl in ((n.market,E.InstitutionalMarketCoordinationAccount),(n.firm,E.InstitutionalFirmOrganisationAccount),(n.authority,E.InstitutionalPublicAuthorityAccount),(n.mixed,E.InstitutionalPublicPrivateArrangementAccount),(n.comp,E.InstitutionalCoordinationComplementarityAssessment),(n.sub,E.InstitutionalCoordinationSubstitutionAssessment),(n.compare,E.InstitutionalCoordinationMechanismComparison)):
        g.add((subj,RDF.type,cl))
    for p,o in ((E.institutionalCoordinationMechanismComparisonMarket,n.market),(E.institutionalCoordinationMechanismComparisonMixed,n.mixed),(E.institutionalCoordinationMechanismComparisonComplementarity,n.comp),(E.institutionalCoordinationMechanismComparisonAlternative,n.sub),(E.institutionalCoordinationMechanismComparisonClaim,n.claimA),(E.institutionalCoordinationMechanismComparisonClaim,n.claimB),(E.institutionalCoordinationMechanismComparisonSource,n.sourceA),(E.institutionalCoordinationMechanismComparisonSource,n.sourceB)):
        g.add((n.compare,p,o))
    g.add((n.mixed,E.institutionalPublicPrivateArrangementAccountMixedActor,n.hypotheticalActor))
    assert len(set(g.objects(n.compare,E.institutionalCoordinationMechanismComparisonClaim)))==2
    assert len(set(g.objects(n.compare,E.institutionalCoordinationMechanismComparisonSource)))==2
    for x in (E.Organisation,E.EconomicAgent,E.LegalApplicabilityRecord,E.RealisedOutcomeRecord):
        assert (n.hypotheticalActor,RDF.type,x) not in g
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_positive_rdfs_typing_from_source_qualified_claim(graph):
    s=URIRef('urn:ieh6:assessment');o=URIRef('urn:ieh6:claim');p=E.institutionalCoordinationComplementarityAssessmentClaim
    g=Graph();[g.add(x) for x in graph];g.add((s,p,o))
    for _ in range(4):
        inferred=set()
        for subj,pred,obj in list(g):
            for c in graph.objects(pred,RDFS.domain):inferred.add((subj,RDF.type,c))
            for c in graph.objects(pred,RDFS.range):inferred.add((obj,RDF.type,c))
            if pred==RDF.type:
                for c in graph.objects(obj,RDFS.subClassOf):inferred.add((subj,RDF.type,c))
        delta=inferred-set(g)
        if not delta:break
        for triple in delta:g.add(triple)
    assert (s,RDF.type,E.InstitutionalCoordinationComplementarityAssessment) in g
    assert (s,RDF.type,E.EvidenceAssessment) in g
    assert (o,RDF.type,E.Proposition) in g
    assert (s,RDF.type,E.RealisedOutcomeRecord) not in g

def test_conflicting_sector_and_ownership_classifications_can_coexist(graph):
    n=Namespace('urn:ieh6:classification:'); g=Graph()
    for claim in (n.publicClaim,n.privateClaim,n.communityClaim,n.unclassifiedClaim):
        g.add((n.assessment,E.institutionalBoundaryInteractionAssessmentClaim,claim))
    assert len(set(g.objects(n.assessment,E.institutionalBoundaryInteractionAssessmentClaim)))==4
    assert (E.institutionalBoundaryInteractionAssessmentClaim,RDF.type,OWL.FunctionalProperty) not in graph
    assert not list(graph.triples((None,OWL.disjointWith,None)))

def test_ieh6_full_repository_import_closure_and_external_declarations():
    # Must run in the actual EFFO checkout; never silently skip in CI.
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    combined=Graph()
    for x in closure:combined.parse(ROOT/x['path'],format='turtle')
    assert set(combined.objects(I,OWL.imports))==IMPORTS
    expected=set(CLASSES.values())
    expected.update(x for pair in PROPERTIES.values() for x in pair)
    declared=set(combined.subjects(RDF.type,OWL.Class))
    assert {E[x] for x in expected}<=declared
    # Ontology-closure test intentionally permits pre-existing named individuals.
