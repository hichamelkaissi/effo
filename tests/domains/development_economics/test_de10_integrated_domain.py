"""DE10 integrated Development Economics domain: dependency, KG and inference acceptance.

The tests use source-controlled Turtle, not remote W3ID resolution or ZIP artefacts.
One strictly enabled external-closure test needs the full EFFO repository checkout.
"""
from collections import defaultdict
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / 'ontology/domains/development-economics'
PROFILE = DIR/'development-economics.ttl'
IRI = URIRef('https://w3id.org/effo/ontology/domains/development-economics')
DE9 = URIRef('https://w3id.org/effo/ontology/domains/development-economics-epistemic-generalisation')
FILES = (
 ('development-economics-foundations.ttl','development-economics-foundations'),
 ('development-economics-poverty-inequality.ttl','development-economics-poverty-inequality'),
 ('development-economics-theories-structural-change.ttl','development-economics-theories-structural-change'),
 ('development-economics-human-capital-health-demography.ttl','development-economics-human-capital-health-demography'),
 ('development-economics-rural-urban-migration.ttl','development-economics-rural-urban-migration'),
 ('development-economics-institutions-history-geography.ttl','development-economics-institutions-history-geography'),
 ('development-economics-finance-trade-technology-sustainability.ttl','development-economics-finance-trade-technology-sustainability'),
 ('development-economics-interventions-causal-evaluation.ttl','development-economics-interventions-causal-evaluation'),
 ('development-economics-epistemic-generalisation.ttl','development-economics-epistemic-generalisation'),
)
EXTERNAL_IMPORTS = {
 URIRef('https://w3id.org/effo/ontology/core/decisions'),
 URIRef('https://w3id.org/effo/ontology/domains/causal-identification'),
 URIRef('https://w3id.org/effo/ontology/domains/statistical-inference'),
 URIRef('https://w3id.org/effo/ontology/extensions/epistemology/guarded-cross-domain-generalisation'),
 URIRef('https://w3id.org/effo/ontology/epistemic-guardian'),
 URIRef('https://w3id.org/effo/ontology/extensions/scoped-conditional-inference'),
 URIRef('https://w3id.org/effo/ontology/domains/labour-economics-mobility'),
 URIRef('https://w3id.org/effo/ontology/domains/international-economics-finance/trade-production-networks'),
 URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/institutional-functions'),
 URIRef('https://w3id.org/effo/ontology/domains/international-economics-finance/international-financial-markets-exposures'),
 URIRef('https://w3id.org/effo/ontology/domains/public-economics/public-finance-arrangements'),
 URIRef('https://w3id.org/effo/ontology/domains/contingent-financial-support'),
 URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-dynamics'),
}
# Exact source locations verified against upstream EFFO at DE10 release preparation.
EXTERNAL_CLASSES = {
 'ContextTransferAssessment':'ontology/extensions/epistemology/epistemic-evaluation.ttl',
 'EpistemicRevisionRecord':'ontology/extensions/epistemology/epistemic-evaluation.ttl',
 'CausalIdentificationArgument':'ontology/domains/statistics/causal-identification.ttl',
 'Context':'ontology/foundations/entity.ttl',
 'ContingentFinancialSupportSpecification':'ontology/domains/financial-support/contingent-financial-support.ttl',
 'EconomicMeasurementRecord':'ontology/core/measurement.ttl',
 'EconomicMechanismRecord':'ontology/core/decisions.ttl',
 'Entity':'ontology/foundations/entity.ttl',
 'EvidenceAssessment':'ontology/foundations/epistemology.ttl',
 'EvidenceItem':'ontology/foundations/context.ttl',
 'GuardianInferenceChallenge':'ontology/extensions/epistemology/epistemic-guardian.ttl',
 'GuardianInferenceWarrant':'ontology/extensions/epistemology/epistemic-guardian.ttl',
 'InformationContent':'ontology/foundations/entity.ttl',
 'InstitutionalFunctionSpecification':'ontology/domains/financial-institutions-regulation/institutional-functions.ttl',
 'InstitutionalRule':'ontology/core/agents.ttl',
 'InternationalFundingArrangementDescription':'ontology/domains/international-economics-finance/international-financial-markets-exposures.ttl',
 'LabourMigrationEpisode':'ontology/domains/labour-economics/labour-economics-mobility.ttl',
 'LabourMobilityDecisionSpecification':'ontology/domains/labour-economics/labour-economics-mobility.ttl',
 'ModelSpecification':'ontology/foundations/context.ttl',
 'ProductionStructureDescription':'ontology/domains/international-economics-finance/trade-production-networks.ttl',
 'Proposition':'ontology/foundations/epistemology.ttl',
 'PublicFinanceArrangementSpecification':'ontology/domains/public-economics/public-finance-arrangements.ttl',
 'ScientificInvestigation':'ontology/foundations/context.ttl',
 'ScopedGeneralisationAssessment':'ontology/extensions/epistemology/guarded-cross-domain-generalisation.ttl',
 'ScopedInferenceRule':'ontology/extensions/reasoning/scoped-conditional-inference.ttl',
 'ScopedReferentInterpretationRecord':'ontology/extensions/epistemology/scoped-referent-interpretations.ttl',
 'SourceVersion':'ontology/foundations/context.ttl',
 'StatisticalInferenceResult':'ontology/domains/statistics/statistical-inference.ttl',
 'TechnologyAdoptionAccount':'ontology/domains/industrial-organisation/industrial-organisation-dynamics.ttl',
 'TradeProductionComparison':'ontology/domains/international-economics-finance/trade-production-networks.ttl',
}

@pytest.fixture(scope='module')
def graphs():
    result={}
    for name,_ in FILES:
        p=DIR/name
        assert p.is_file(), f'Missing required DE source: {p}'
        result[p]=Graph().parse(p, format='turtle')
    result[PROFILE]=Graph().parse(PROFILE,format='turtle')
    return result

@pytest.fixture(scope='module')
def merged(graphs):
    graph=Graph()
    for g in graphs.values(): graph += g
    return graph

def own(g, typ):
    return {s for s in g.subjects(RDF.type,typ) if str(s).startswith(str(E))}

def rdfs_types(g):
    """Small transparent RDFS type closure; does not assert causation or truth."""
    derived=Graph(); derived+=g
    while True:
        proposed=set()
        for p,_,c in derived.triples((None,RDFS.domain,None)):
            proposed.update((s,RDF.type,c) for s in derived.subjects(p,None))
        for p,_,c in derived.triples((None,RDFS.range,None)):
            proposed.update((o,RDF.type,c) for o in derived.objects(None,p) if isinstance(o,URIRef))
        for s,_,c in derived.triples((None,RDF.type,None)):
            proposed.update((s,RDF.type,supertype) for supertype in derived.objects(c,RDFS.subClassOf))
        novel=proposed.difference(derived)
        if not novel:return derived
        for triple in novel:derived.add(triple)

def test_integration_profile_identity_import_and_no_signature(graphs):
    g=graphs[PROFILE]
    assert set(g.subjects(RDF.type, OWL.Ontology))=={IRI}
    assert set(g.objects(IRI,OWL.imports))=={DE9}
    assert (IRI,OWL.versionIRI,migrated_version(ROOT, str(IRI)+'/0.1.0-alpha.1')) in g
    for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual):
        assert not set(g.subjects(RDF.type,typ))
    assert not list(g.triples((None, RDFS.domain, None)))
    assert not list(g.triples((None, RDFS.range, None)))

@pytest.mark.parametrize('name,part',FILES)
def test_each_required_module_has_exact_ontology_and_version(graphs,name,part):
    g=graphs[DIR/name]
    ontology=URIRef('https://w3id.org/effo/ontology/domains/'+part)
    assert set(g.subjects(RDF.type,OWL.Ontology))=={ontology}
    assert (ontology, OWL.versionIRI, migrated_version(ROOT, str(ontology)+'/0.1.0-alpha.1')) in g
    assert not list(g.subjects(RDF.type,OWL.NamedIndividual))

def test_dependency_chain_and_external_imports(graphs):
    uri_for_path={}
    for p,g in graphs.items():
        uri=next(g.subjects(RDF.type,OWL.Ontology))
        assert uri not in uri_for_path, f'Duplicate ontology IRI: {uri}'
        uri_for_path[uri]=p
    expected=[URIRef('https://w3id.org/effo/ontology/domains/'+part) for _,part in FILES]
    current=IRI
    visited=set()
    for required in reversed(expected):
        assert current not in visited, 'Cycle in the Development Economics import chain'
        visited.add(current)
        assert required in set(graphs[uri_for_path[current]].objects(current,OWL.imports))
        current=required
    assert current not in visited
    direct_external={obj for graph in graphs.values() for uri in graph.subjects(RDF.type,OWL.Ontology)
                     for obj in graph.objects(uri,OWL.imports) if obj not in uri_for_path}
    assert direct_external==EXTERNAL_IMPORTS
    # Optional future extension modules do not make existing nine-module chain invalid.

def test_distinct_class_and_property_owners(graphs):
    seen=defaultdict(list)
    for path,g in graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            for item in own(g,kind):seen[(kind,item)].append(path.name)
    assert seen
    duplicates={str(k):v for k,v in seen.items() if len(v)>1}
    assert not duplicates, f'Duplicate vocabulary declarations: {duplicates}'
    assert not (set(k[1] for k in seen if k[0]==OWL.Class)&set(k[1] for k in seen if k[0]==OWL.ObjectProperty))

def test_all_local_type_references_resolve_or_have_verified_upstream_mapping(merged):
    local=own(merged,OWL.Class)
    external=set()
    for predicate in (RDFS.subClassOf,RDFS.domain,RDFS.range):
        external.update(o for _,_,o in merged.triples((None,predicate,None))
                        if isinstance(o, URIRef) and str(o).startswith(str(E)) and o not in local)
    assert external
    assert {u.split('/')[-1] for u in external} == set(EXTERNAL_CLASSES)

def test_full_repository_external_type_resolutions(merged):
    """Strict full-checkout gate; do not skip missing modules or invent stub sources."""
    for name,relpath in sorted(EXTERNAL_CLASSES.items()):
        path=ROOT/relpath
        assert path.is_file(), f'Missing EFFO source dependency: {path}'
        graph=Graph().parse(path,format='turtle')
        assert (E[name], RDF.type, OWL.Class) in graph, f'Missing EFFO class {name}: {path}'

def test_classes_and_properties_have_local_description_and_typing(graphs):
    for path,g in graphs.items():
        if path==PROFILE: continue
        assert own(g,OWL.Class), f'No class declarations in {path}'
        assert own(g,OWL.ObjectProperty), f'No object property declarations in {path}'
        for c in own(g,OWL.Class):
            assert list(g.objects(c,RDFS.label)), f'Missing class label {c}'
            assert list(g.objects(c,RDFS.comment)), f'Missing class definition {c}'
            assert list(g.objects(c,RDFS.subClassOf)), f'Missing subclass link {c}'
        for p in own(g,OWL.ObjectProperty):
            assert len(list(g.objects(p,RDFS.label)))==1
            assert len(list(g.objects(p,RDFS.comment)))==1
            assert len(list(g.objects(p,RDFS.domain)))==1
            assert len(list(g.objects(p,RDFS.range)))==1

def test_no_unqualified_reasoning_shortcuts_or_empirical_individuals(merged):
    dangerous=(OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,
               OWL.propertyChainAxiom,OWL.inverseOf,OWL.hasKey,OWL.disjointUnionOf)
    for p in dangerous: assert not list(merged.triples((None,p,None)))
    for typ in (OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,
                OWL.TransitiveProperty,OWL.Restriction):
        assert not list(merged.subjects(RDF.type,typ))

def test_transitive_subclass_typing_across_de1_de9(merged):
    ex=Namespace('urn:de10:unseen:')
    kg=Graph(); kg+=merged
    kg.add((ex.hypothesis, E.developmentNovelClaimAssessmentTheory, ex.ai_resilient_agriculture_theory))
    kg.add((ex.analogy, E.developmentStructuralAnalogyAssessmentTargetSituation, ex.energy_institutional_scenario))
    kg.add((ex.analogy, E.developmentStructuralAnalogyAssessmentDifference, ex.technology_context_mismatch))
    closure=rdfs_types(kg)
    assert (ex.hypothesis,RDF.type,E.DevelopmentNovelClaimAssessment) in closure
    assert (ex.ai_resilient_agriculture_theory,RDF.type,E.DevelopmentTheoryAccount) in closure
    assert (ex.analogy,RDF.type,E.DevelopmentStructuralAnalogyAssessment) in closure
    assert (ex.analogy,RDF.type,E.ScopedGeneralisationAssessment) in closure
    assert (ex.energy_institutional_scenario,RDF.type,E.DevelopmentSituationAccount) in closure
    assert (ex.technology_context_mismatch,RDF.type,E.DevelopmentContextDifferenceAssessment) in closure
    assert not list(closure.triples((ex.ai_resilient_agriculture_theory,E.isScientificallyEstablished,None)))

def test_competing_accounts_can_coexist_without_conclusion_or_same_as(merged):
    ex=Namespace('urn:de10:competition:')
    kg=Graph();kg+=merged
    for theory in (ex.institutional, ex.geographic, ex.new_financing_mechanism):
        kg.add((ex.novel,E.developmentNovelClaimAssessmentTheory,theory))
    for rival in (ex.coord_failure,ex.resource_constraint):
        kg.add((ex.alternatives,E.developmentAlternativeExplanationAccountTarget,rival))
    inferred=rdfs_types(kg)
    assert len(set(inferred.objects(ex.novel,E.developmentNovelClaimAssessmentTheory)))==3
    assert len(set(inferred.objects(ex.alternatives,E.developmentAlternativeExplanationAccountTarget)))==2
    for target in (ex.institutional,ex.geographic,ex.new_financing_mechanism):
        assert (target,RDF.type,E.DevelopmentTheoryAccount) in inferred
    assert not list(inferred.triples((None,OWL.sameAs,None)))
    assert not list(inferred.triples((None,E.causesPoverty,None)))

def test_poverty_measurement_needs_own_threshold_and_basis(merged):
    ex=Namespace('urn:de10:measurement:')
    kg=Graph();kg+=merged
    kg.add((ex.profile_A,E.developmentDeprivationProfileThreshold,ex.threshold_A))
    kg.add((ex.profile_B,E.developmentDeprivationProfileThreshold,ex.threshold_B))
    kg.add((ex.threshold_A,E.povertyThresholdSpecificationSource,ex.source_2021_ppp))
    kg.add((ex.threshold_B,E.povertyThresholdSpecificationSource,ex.source_other_standard))
    inferred=rdfs_types(kg)
    assert (ex.threshold_A,RDF.type,E.PovertyThresholdSpecification) in inferred
    assert (ex.threshold_B,RDF.type,E.PovertyThresholdSpecification) in inferred
    assert (ex.threshold_A,OWL.sameAs,ex.threshold_B) not in inferred
    assert (ex.profile_A,E.developmentDeprivationProfileThreshold,ex.threshold_B) not in inferred

def test_migration_pathway_is_not_completed_labour_migration(merged):
    ex=Namespace('urn:de10:migration:')
    kg=Graph();kg+=merged
    kg.add((ex.proposed_pathway,RDF.type,E.DevelopmentMigrationPathwayAccount))
    closure=rdfs_types(kg)
    assert (ex.proposed_pathway,RDF.type,E.DevelopmentPathwaySpecification) in closure
    assert (ex.proposed_pathway,RDF.type,E.LabourMigrationEpisode) not in closure

def test_causal_estimate_does_not_establish_development_outcome(merged):
    ex=Namespace('urn:de10:evaluation:')
    kg=Graph();kg+=merged
    kg.add((ex.estimate,E.developmentCausalEffectAssessmentEstimate,ex.statistical_result))
    kg.add((ex.estimate,E.developmentCausalEffectAssessmentClaim,ex.policy_claim))
    closure=rdfs_types(kg)
    assert (ex.estimate,RDF.type,E.DevelopmentCausalEffectAssessment) in closure
    assert (ex.statistical_result,RDF.type,E.StatisticalInferenceResult) in closure
    assert (ex.policy_claim,RDF.type,E.Proposition) in closure
    assert not list(closure.triples((ex.policy_claim,E.establishedCausalEffect,None)))

def test_knowledge_graph_provenance_and_conflicts_retrievable(merged):
    ex=Namespace('urn:de10:kg:')
    kg=Graph();kg+=merged
    triples=[
      (ex.record,E.developmentKnowledgeGraphIntegrationAccountClaim,ex.novel_development_claim),
      (ex.record,E.developmentKnowledgeGraphIntegrationAccountSource,ex.source_version),
      (ex.record,E.developmentKnowledgeGraphIntegrationAccountConflict,ex.alternative_explanation),
      (ex.record,E.developmentKnowledgeGraphIntegrationAccountAssessment,ex.assessment),
      (ex.record,E.developmentKnowledgeGraphIntegrationAccountContext,ex.scoped_context),
    ]
    for triple in triples:kg.add(triple)
    rows=list(kg.query("""PREFIX e: <https://w3id.org/effo/>
      SELECT ?claim ?source ?alternative WHERE {
       ?record e:developmentKnowledgeGraphIntegrationAccountClaim ?claim ;
               e:developmentKnowledgeGraphIntegrationAccountSource ?source ;
               e:developmentKnowledgeGraphIntegrationAccountConflict ?alternative .
      }"""))
    assert (ex.novel_development_claim,ex.source_version,ex.alternative_explanation) in rows
    assert (ex.novel_development_claim, RDF.type,E.Proposition) not in kg # no auto-RDFS when only RDF parsing


def test_policy_transfer_and_climate_finance_not_automatic_delivery(merged):
    ex=Namespace('urn:de10:transfer:')
    kg=Graph();kg+=merged
    kg.add((ex.transfer,E.developmentPolicyTransferAssessmentFinding,ex.hypothetical_estimate))
    kg.add((ex.funding,E.developmentAssistanceAccountFinancing,ex.proposed_support))
    inferred=rdfs_types(kg)
    assert (ex.transfer,RDF.type,E.DevelopmentPolicyTransferAssessment) in inferred
    assert (ex.funding,RDF.type,E.DevelopmentAssistanceAccount) in inferred
    assert not list(inferred.triples((ex.proposed_support,E.hasBeenDisbursed,None)))
    assert not list(inferred.triples((ex.transfer,E.establishedPolicyEffect,None)))
