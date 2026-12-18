"""DE3: ontology contract, inference, integration and unseen-development competency tests."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'ontology/domains/development-economics/development-economics-theories-structural-change.ttl'
DE2 = ROOT / 'ontology/domains/development-economics/development-economics-poverty-inequality.ttl'
DE1 = ROOT / 'ontology/domains/development-economics/development-economics-foundations.ttl'
O = URIRef('https://w3id.org/effo/ontology/domains/development-economics-theories-structural-change')
EXPECTED_CLASSES = {'DevelopmentTheoryAccount': 'InformationContent', 'DevelopmentStructuralTransformation': 'DevelopmentPathwaySpecification', 'DevelopmentSectorTransition': 'InformationContent', 'DevelopmentCoordinationAccount': 'InformationContent', 'DevelopmentEquilibriumAccount': 'InformationContent', 'DevelopmentDiagnosticAssessment': 'DevelopmentConstraintAssessment', 'DevelopmentMechanismComparison': 'DevelopmentComparisonRecord'}
EXPECTED_PROPERTIES = {'developmentTheoryAccountModel': ('DevelopmentTheoryAccount', 'ModelSpecification'), 'developmentTheoryAccountClaim': ('DevelopmentTheoryAccount', 'Proposition'), 'developmentTheoryAccountSource': ('DevelopmentTheoryAccount', 'SourceVersion'), 'developmentTheoryAccountContext': ('DevelopmentTheoryAccount', 'Context'), 'developmentTheoryAccountPathway': ('DevelopmentTheoryAccount', 'DevelopmentPathwaySpecification'), 'developmentStructuralTransformationSituation': ('DevelopmentStructuralTransformation', 'DevelopmentSituationAccount'), 'developmentStructuralTransformationTransition': ('DevelopmentStructuralTransformation', 'DevelopmentSectorTransition'), 'developmentStructuralTransformationMechanism': ('DevelopmentStructuralTransformation', 'EconomicMechanismRecord'), 'developmentSectorTransitionFrom': ('DevelopmentSectorTransition', 'Entity'), 'developmentSectorTransitionTo': ('DevelopmentSectorTransition', 'Entity'), 'developmentSectorTransitionMeasure': ('DevelopmentSectorTransition', 'EconomicMeasurementRecord'), 'developmentSectorTransitionContext': ('DevelopmentSectorTransition', 'Context'), 'developmentCoordinationAccountParticipant': ('DevelopmentCoordinationAccount', 'Entity'), 'developmentCoordinationAccountMechanism': ('DevelopmentCoordinationAccount', 'EconomicMechanismRecord'), 'developmentCoordinationAccountClaim': ('DevelopmentCoordinationAccount', 'Proposition'), 'developmentEquilibriumAccountModel': ('DevelopmentEquilibriumAccount', 'ModelSpecification'), 'developmentEquilibriumAccountClaim': ('DevelopmentEquilibriumAccount', 'Proposition'), 'developmentEquilibriumAccountContext': ('DevelopmentEquilibriumAccount', 'Context'), 'developmentDiagnosticAssessmentCandidate': ('DevelopmentDiagnosticAssessment', 'DevelopmentCoordinationAccount'), 'developmentDiagnosticAssessmentEvidence': ('DevelopmentDiagnosticAssessment', 'EvidenceItem'), 'developmentDiagnosticAssessmentClaim': ('DevelopmentDiagnosticAssessment', 'Proposition'), 'developmentMechanismComparisonTheory': ('DevelopmentMechanismComparison', 'DevelopmentTheoryAccount'), 'developmentMechanismComparisonClaim': ('DevelopmentMechanismComparison', 'Proposition'), 'developmentMechanismComparisonContext': ('DevelopmentMechanismComparison', 'Context'), 'developmentMechanismComparisonEvidence': ('DevelopmentMechanismComparison', 'EvidenceItem')}

@pytest.fixture(scope='module')
def graph():
    assert SOURCE.is_file()
    return Graph().parse(SOURCE, format='turtle')

def test_ontology_identity_version_and_import(graph):
    assert (O, RDF.type, OWL.Ontology) in graph
    assert (O, OWL.versionIRI, migrated_version(ROOT, str(O) + '/0.1.0-alpha.1')) in graph
    assert (O, OWL.imports, URIRef('https://w3id.org/effo/ontology/domains/development-economics-poverty-inequality')) in graph

@pytest.mark.parametrize('name,parent', sorted(EXPECTED_CLASSES.items()))
def test_exact_documented_classes_and_reused_parents(graph,name,parent):
    assert (E[name], RDF.type, OWL.Class) in graph
    assert (E[name], RDFS.subClassOf, E[parent]) in graph
    assert len(list(graph.objects(E[name], RDFS.label))) == 1
    assert len(list(graph.objects(E[name], RDFS.comment))) == 1

@pytest.mark.parametrize('name,pair', sorted(EXPECTED_PROPERTIES.items()))
def test_properties_are_documented_and_scoped(graph,name,pair):
    assert (E[name], RDF.type, OWL.ObjectProperty) in graph
    assert list(graph.objects(E[name], RDFS.domain)) == [E[pair[0]]]
    assert list(graph.objects(E[name], RDFS.range)) == [E[pair[1]]]
    assert len(list(graph.objects(E[name], RDFS.label))) == 1
    assert len(list(graph.objects(E[name], RDFS.comment))) == 1

def test_signature_is_exact_and_no_duplicate_de1_de2_terms(graph):
    classes={str(s).removeprefix(str(E)) for s in graph.subjects(RDF.type, OWL.Class) if str(s).startswith(str(E))}
    props={str(s).removeprefix(str(E)) for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(str(E))}
    assert classes == set(EXPECTED_CLASSES)
    assert props == set(EXPECTED_PROPERTIES)
    assert not list(graph.subjects(RDF.type, OWL.DatatypeProperty))
    for path in (DE1, DE2):
        assert path.is_file(), f'Missing prerequisite {path}'
        older=Graph().parse(path,format='turtle')
        assert not any((E[n],RDF.type,OWL.Class) in older for n in classes)
        assert not any((E[n],RDF.type,OWL.ObjectProperty) in older for n in props)

def test_local_import_chain_declares_correct_ontology_ids():
    a=Graph().parse(DE1,format='turtle')
    b=Graph().parse(DE2,format='turtle')
    assert (URIRef('https://w3id.org/effo/ontology/domains/development-economics-foundations'),RDF.type,OWL.Ontology) in a
    assert (URIRef('https://w3id.org/effo/ontology/domains/development-economics-poverty-inequality'),RDF.type,OWL.Ontology) in b

@pytest.mark.parametrize('parent', ['DevelopmentPathwaySpecification','DevelopmentConstraintAssessment','DevelopmentComparisonRecord'])
def test_de1_dependency_classes_are_declared(parent):
    a=Graph().parse(DE1,format='turtle')
    assert (E[parent],RDF.type,OWL.Class) in a

def test_real_rdfs_domain_range_and_subclass_inferences(graph):
    # RDFS rules are explicitly applied here rather than assuming rdflib.Graph performs inference.
    ex=Namespace('urn:de3:inference:')
    kg=Graph(); kg += graph
    kg.add((ex.account,E.developmentTheoryAccountPathway,ex.path))
    kg.add((ex.comparison,E.developmentMechanismComparisonTheory,ex.account))
    # RDFS domain and range entailment
    for subj,pred,obj in list(kg):
        for dom in graph.objects(pred,RDFS.domain): kg.add((subj,RDF.type,dom))
        for rng in graph.objects(pred,RDFS.range): kg.add((obj,RDF.type,rng))
    assert (ex.account,RDF.type,E.DevelopmentTheoryAccount) in kg
    assert (ex.path,RDF.type,E.DevelopmentPathwaySpecification) in kg
    assert (ex.comparison,RDF.type,E.DevelopmentMechanismComparison) in kg
    assert (E.DevelopmentMechanismComparison,RDFS.subClassOf,E.DevelopmentComparisonRecord) in kg
    assert (ex.path,RDF.type,E.DevelopmentOutcomeAssessment) not in kg
    assert (ex.account,RDF.type,E.EconomicAgent) not in kg

def test_unseen_theory_can_link_rival_incompatible_accounts_without_forced_truth(graph):
    ex=Namespace('urn:de3:unseen:'); kg=Graph(); kg += graph
    for a in (ex.energy_transition_model,ex.network_learning_model):
        kg.add((a,RDF.type,E.DevelopmentTheoryAccount))
        kg.add((ex.comparison,E.developmentMechanismComparisonTheory,a))
        kg.add((a,E.developmentTheoryAccountClaim,ex.hypothesis))
    kg.add((ex.comparison,E.developmentMechanismComparisonContext,ex.new_sector_context))
    assert len(set(kg.objects(ex.comparison,E.developmentMechanismComparisonTheory)))==2
    assert (ex.energy_transition_model,OWL.sameAs,ex.network_learning_model) not in kg
    assert (ex.hypothesis,RDF.type,E.Proposition) not in kg # raw graph is not an entailment engine
    assert not list(kg.triples((ex.hypothesis,E.assessmentConclusion,None)))

def test_coordination_scenario_does_not_entail_inefficiency_or_causal_fact(graph):
    ex=Namespace('urn:de3:coordination:'); kg=Graph(); kg += graph
    kg.add((ex.c,E.developmentCoordinationAccountParticipant,ex.worker))
    kg.add((ex.c,E.developmentCoordinationAccountParticipant,ex.firm))
    kg.add((ex.c,E.developmentCoordinationAccountClaim,ex.possible_complementarity))
    kg.add((ex.d,E.developmentDiagnosticAssessmentCandidate,ex.c))
    assert len(list(kg.objects(ex.c,E.developmentCoordinationAccountParticipant)))==2
    for name in ('isCoordinationFailure','causesUnderdevelopment','isBindingConstraint','isWelfareImproving'):
        assert not list(kg.triples((None,E[name],None)))

def test_no_automatic_stage_equilibrium_causality_or_welfare_axioms(graph):
    forbidden={OWL.equivalentClass,OWL.sameAs,OWL.propertyChainAxiom,OWL.hasKey,OWL.disjointUnionOf,OWL.oneOf,OWL.hasValue}
    assert not any(p in forbidden for _,p,_ in graph)
    assert not any((s,RDF.type,t) in graph for s in graph.subjects() for t in (OWL.FunctionalProperty,OWL.TransitiveProperty,OWL.InverseFunctionalProperty,OWL.Restriction))
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))
    assert not list(graph.triples((None,E.assessmentConclusion,None)))

def test_referenced_external_types_are_declared_in_full_repository(graph):
    # Fail closed when full repository is absent: this gate belongs to GitHub CI.
    paths=[
        ROOT/'ontology/foundations/entity.ttl',
        ROOT/'ontology/foundations/epistemology.ttl',
        ROOT/'ontology/foundations/context.ttl',
        ROOT/'ontology/core/measurement.ttl',
        ROOT/'ontology/core/decisions.ttl',
        DE1, DE2,
    ]
    closure=Graph()
    for path in paths:
        assert path.is_file(),f'Missing declared EFFO dependency {path}'
        closure.parse(path,format='turtle')
    local={E[name] for name in EXPECTED_CLASSES}
    external={o for p in (RDFS.subClassOf,RDFS.domain,RDFS.range) for _,_,o in graph.triples((None,p,None)) if str(o).startswith(str(E)) and o not in local}
    assert all((term,RDF.type,OWL.Class) in closure for term in external),[str(t) for t in external if (t,RDF.type,OWL.Class) not in closure]
