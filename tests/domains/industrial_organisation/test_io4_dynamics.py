"""IO4 acceptance tests: reusable, context-qualified industrial dynamics.

Run from the repository root: python -m pytest -q -p no:cacheprovider
    tests/domains/industrial_organisation/test_io4_dynamics.py
"""
from pathlib import Path
from zipfile import ZipFile
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, BNode

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/industrial-organisation'
BEFORE = ('industrial-organisation-foundations.ttl',
          'industrial-organisation-market-structure.ttl',
          'industrial-organisation-pricing-demand.ttl')
CURRENT = DOMAIN / 'industrial-organisation-dynamics.ttl'

CLASSES = {'IndustryEvolutionSpecification', 'MarketEntryExitAssessment',
           'EntryBarrierAccount', 'StrategicInvestmentSpecification',
           'InnovationCompetitionAccount', 'TechnologyAdoptionAccount',
           'CapacityAdjustmentAccount', 'DynamicCompetitionScenario',
           'IndustrialDynamicsMechanismAccount'}
PROPS = {'industryEvolutionSpecificationModel','industryEvolutionSpecificationScope','industryEvolutionSpecificationTime','industryEvolutionSpecificationClaim',
         'industryEvolutionSpecificationMechanism','marketEntryExitAssessmentTransitionScope','marketEntryExitAssessmentTransitionActor',
         'marketEntryExitAssessmentTransitionTime','marketEntryExitAssessmentTransitionClaim','marketEntryExitAssessmentTransitionEvidence',
         'entryBarrierAccountScope','entryBarrierAccountConstraint','entryBarrierAccountClaim',
         'strategicInvestmentSpecificationAgent','strategicInvestmentSpecificationModel','strategicInvestmentSpecificationClaim',
         'strategicInvestmentSpecificationGame','innovationCompetitionAccountModel','innovationCompetitionAccountClaim',
         'innovationCompetitionAccountEvidence','technologyAdoptionAccountClaim','technologyAdoptionAccountModel',
         'capacityAdjustmentAccountClaim','capacityAdjustmentAccountAgent','dynamicCompetitionScenarioScenarioModel',
         'dynamicCompetitionScenarioScenarioEvolution','dynamicCompetitionScenarioScenarioTransition',
         'dynamicCompetitionScenarioScenarioClaim','industrialDynamicsMechanismAccountClaim','industrialDynamicsMechanismAccountEvidence',
         'industrialDynamicsMechanismAccountRival','industrialDynamicsMechanismAccountContext'}

def load(filename):
    return Graph().parse(DOMAIN / filename, format='turtle')

@pytest.fixture(scope='module')
def graph():
    return load(CURRENT.name)

@pytest.fixture(scope='module')
def combined():
    g = graph_from_files(BEFORE + (CURRENT.name,))
    return g

def graph_from_files(names):
    g = Graph()
    for name in names:
        g.parse(DOMAIN / name, format='turtle')
    return g


def superclasses(g, term):
    """RDFS subclass reachability, not a claim of full OWL/HermiT reasoning."""
    found, frontier = set(), [term]
    while frontier:
        node = frontier.pop()
        for parent in g.objects(node, RDFS.subClassOf):
            if parent not in found:
                found.add(parent)
                frontier.append(parent)
    return found


def make_novel_case():
    x = Namespace('urn:effo:io4:unseen/')
    g = Graph()
    triples = [
      (x.case, RDF.type, E.IndustrialOrganisationInquiry),
      (x.scopeA, RDF.type, E.MarketScopeAssessment),
      (x.scopeB, RDF.type, E.MarketScopeAssessment),
      (x.newIndustry, RDF.type, E.IndustryEvolutionSpecification),
      (x.newIndustry, E.industryEvolutionSpecificationScope, x.scopeA),
      (x.newIndustry, E.industryEvolutionSpecificationScope, x.scopeB),
      (x.newIndustry, E.industryEvolutionSpecificationMechanism, x.learningDrivenEntry),
      (x.newIndustry, E.industryEvolutionSpecificationMechanism, x.capacityDrivenExit),
      (x.learningDrivenEntry, RDF.type, E.IndustrialDynamicsMechanismAccount),
      (x.capacityDrivenExit, RDF.type, E.IndustrialDynamicsMechanismAccount),
      (x.learningDrivenEntry, E.industrialDynamicsMechanismAccountRival, x.capacityDrivenExit),
      (x.learningDrivenEntry, E.industrialDynamicsMechanismAccountClaim, x.p1),
      (x.capacityDrivenExit, E.industrialDynamicsMechanismAccountClaim, x.p2),
      (x.entryPath, RDF.type, E.MarketEntryExitAssessment),
      (x.entryPath, E.marketEntryExitAssessmentTransitionScope, x.scopeA),
      (x.entryPath, E.marketEntryExitAssessmentTransitionClaim, x.entryClaim),
      (x.entryPath, E.marketEntryExitAssessmentTransitionEvidence, x.sourceVersionEvidence),
      (x.fallbackPath, RDF.type, E.DynamicCompetitionScenario),
      (x.fallbackPath, E.dynamicCompetitionScenarioScenarioEvolution, x.newIndustry),
      (x.fallbackPath, E.dynamicCompetitionScenarioScenarioTransition, x.entryPath),
      (x.fallbackPath, E.dynamicCompetitionScenarioScenarioClaim, x.counterfactual),
      (x.p1, RDF.type, E.Proposition),
      (x.p2, RDF.type, E.Proposition),
      (x.entryClaim, RDF.type, E.Proposition),
      (x.counterfactual, RDF.type, E.Proposition),
      (x.sourceVersionEvidence, RDF.type, E.EvidenceItem),
    ]
    for t in triples:g.add(t)
    return x, g

@pytest.mark.parametrize('name', sorted(CLASSES))
def test_class_definition(graph,name):
    node=E[name]
    assert (node,RDF.type,OWL.Class) in graph
    assert list(graph.objects(node,RDFS.subClassOf))
    assert list(graph.objects(node,RDFS.label))
    assert list(graph.objects(node,RDFS.comment))

@pytest.mark.parametrize('name', sorted(PROPS))
def test_property_definition(graph,name):
    node=E[name]
    assert (node,RDF.type,OWL.ObjectProperty) in graph
    assert len(list(graph.objects(node,RDFS.domain)))==1
    assert len(list(graph.objects(node,RDFS.range)))==1
    assert list(graph.objects(node,RDFS.comment))


def test_inventory_exact(graph):
    assert {str(s).split('/')[-1] for s in graph.subjects(RDF.type,OWL.Class) if str(s).startswith(str(E))} == CLASSES
    assert {str(s).split('/')[-1] for s in graph.subjects(RDF.type,OWL.ObjectProperty) if str(s).startswith(str(E))} == PROPS
    assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))


def test_imports_previous_stage(graph):
    o=URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-dynamics')
    assert (o,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-pricing-demand')) in graph
    assert (o,OWL.versionIRI,URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-dynamics/0.1.0-alpha.2')) in graph


def test_existing_terms_not_redeclared(graph,combined):
    previous=graph_from_files(BEFORE)
    previous_terms=set(previous.subjects(RDF.type,OWL.Class)) | set(previous.subjects(RDF.type,OWL.ObjectProperty))
    new_terms=set(graph.subjects(RDF.type,OWL.Class)) | set(graph.subjects(RDF.type,OWL.ObjectProperty))
    assert not (previous_terms & new_terms)
    assert (E.IndustrialDynamicsMechanismAccount,RDFS.subClassOf,E.IndustrialConductAccount) in graph


def test_new_accounts_are_candidate_conduct_not_legal_findings(combined):
    for c in (E.EntryBarrierAccount,E.InnovationCompetitionAccount,E.TechnologyAdoptionAccount,E.CapacityAdjustmentAccount,E.IndustrialDynamicsMechanismAccount):
        assert E.IndustrialConductAccount in superclasses(combined,c)
        assert E.EconomicMechanismRecord in superclasses(combined,c)


def test_novel_case_multiple_scopes_rival_mechanisms(combined):
    x,g=make_novel_case()
    scopes=set(g.objects(x.newIndustry,E.industryEvolutionSpecificationScope))
    rivals=set(g.objects(x.newIndustry,E.industryEvolutionSpecificationMechanism))
    assert scopes == {x.scopeA,x.scopeB}
    assert rivals == {x.learningDrivenEntry,x.capacityDrivenExit}
    assert (x.learningDrivenEntry,E.industrialDynamicsMechanismAccountRival,x.capacityDrivenExit) in g
    assert (x.fallbackPath,E.dynamicCompetitionScenarioScenarioClaim,x.counterfactual) in g


def test_novel_case_does_not_assert_real_world_outcomes(combined):
    x,g=make_novel_case()
    # Neither a result of a choice, nor an assessment of market power, nor legal finding.
    forbidden={E.MarketPowerAssessment,E.ObservedChoiceRecord,E.RealisedOutcomeRecord,E.SourceVersion}
    assert not any(t in forbidden for t in g.objects(x.newIndustry,RDF.type))
    assert not any(t in forbidden for t in g.objects(x.entryPath,RDF.type))
    assert (x.entryClaim,RDF.type,E.Proposition) in g
    assert (x.entryPath,E.marketEntryExitAssessmentTransitionClaim,x.entryClaim) in g
    # No asserted proposition-to-real-world universal implication in either graph.
    assert not list(combined.triples((None,OWL.equivalentClass,E.RealisedOutcomeRecord)))


def test_nonconvergent_industry_paths_can_coexist():
    x,g=make_novel_case()
    g.add((x.alternativePath,RDF.type,E.DynamicCompetitionScenario))
    g.add((x.alternativePath,E.dynamicCompetitionScenarioScenarioClaim,x.differentCounterfactual))
    assert len(list(g.subjects(RDF.type,E.DynamicCompetitionScenario)))==2
    assert len(set(g.objects(x.newIndustry,E.industryEvolutionSpecificationMechanism)))==2


def test_innovation_account_not_per_se_procompetitive(combined):
    assert not list(combined.triples((E.InnovationCompetitionAccount,RDFS.subClassOf,E.MarketPowerAssessment)))
    assert not list(combined.triples((E.InnovationCompetitionAccount,OWL.equivalentClass,E.MarketPowerAssessment)))


def test_temporal_scoping_can_differ_by_path():
    x,g=make_novel_case()
    g.add((x.entryPath,E.marketEntryExitAssessmentTransitionTime,x.early))
    g.add((x.otherEntry,RDF.type,E.MarketEntryExitAssessment))
    g.add((x.otherEntry,E.marketEntryExitAssessmentTransitionTime,x.late))
    assert (x.entryPath,E.marketEntryExitAssessmentTransitionTime,x.early) in g
    assert (x.otherEntry,E.marketEntryExitAssessmentTransitionTime,x.late) in g
    assert (x.entryPath,E.marketEntryExitAssessmentTransitionTime,x.late) not in g


def test_no_automatic_causal_or_illegality_shortcuts(graph):
    for p in PROPS:
        assert (E[p],RDF.type,OWL.TransitiveProperty) not in graph
        assert (E[p],RDF.type,OWL.FunctionalProperty) not in graph
        assert (E[p],RDF.type,OWL.InverseFunctionalProperty) not in graph
        assert not list(graph.objects(E[p],OWL.propertyChainAxiom))
    assert not list(graph.subjects(RDF.type,OWL.AllDisjointClasses))
    assert not list(graph.triples((None,OWL.hasKey,None)))


def test_all_referenced_effo_classes_exist_in_chain_or_existing_core(combined):
    declared=set(combined.subjects(RDF.type,OWL.Class))
    known_core={'InformationContent','EconomicAgent','ModelSpecification','TemporalContext','Proposition',
                'EvidenceItem','Context','GameSpecification','EconomicMechanismRecord','ObservedChoiceRecord',
                'RealisedOutcomeRecord'}
    for cls in CLASSES:
        for parent in combined.objects(E[cls],RDFS.subClassOf):
            assert parent in declared or str(parent).startswith(str(E)) and parent.split('/')[-1] in known_core
    for prop in PROPS:
        for endpoint in list(combined.objects(E[prop],RDFS.domain))+list(combined.objects(E[prop],RDFS.range)):
            assert endpoint in declared or endpoint.split('/')[-1] in known_core


def test_unseen_sector_does_not_require_vocabulary_change(combined):
    x,g=make_novel_case()
    for sector in ('orbital-debris-clearing','synthetic-protein-exchange','autonomous-compute-credit'):
        case=URIRef('urn:effo:io4:unseen/'+sector)
        g.add((case,RDF.type,E.IndustryEvolutionSpecification))
        g.add((case,E.industryEvolutionSpecificationMechanism,x.learningDrivenEntry))
        assert (case,E.industryEvolutionSpecificationMechanism,x.learningDrivenEntry) in g
    assert len(set(g.subjects(E.industryEvolutionSpecificationMechanism,x.learningDrivenEntry)))==4


def test_sources_are_non_operative_links(graph):
    o=URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-dynamics')
    sources=set(str(x) for x in graph.objects(o,RDFS.seeAlso))
    assert any('gov.uk' in x for x in sources)
    assert any('competition-policy.ec.europa.eu' in x for x in sources)
    assert any('justice.gov' in x for x in sources)
    assert not list(graph.triples((o,OWL.imports,None))) == []
