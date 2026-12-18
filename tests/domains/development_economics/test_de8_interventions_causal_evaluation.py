"""DE8 regression: precise module signature, positive inference and guarded scientific evaluation."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT/'ontology/domains/development-economics'
FILE = DIR/'development-economics-interventions-causal-evaluation.ttl'
IRI = URIRef('https://w3id.org/effo/ontology/domains/development-economics-interventions-causal-evaluation')
UP = URIRef('https://w3id.org/effo/ontology/domains/development-economics-finance-trade-technology-sustainability')
PREVIOUS = sorted(p for p in DIR.glob('*.ttl') if p != FILE)
CLASSES = {'DevelopmentInterventionSpecification': 'InformationContent', 'DevelopmentEvaluationDesign': 'InformationContent', 'DevelopmentAssignmentAccount': 'InformationContent', 'DevelopmentImplementationAssessment': 'InformationContent', 'DevelopmentCausalEffectAssessment': 'InformationContent', 'DevelopmentEvaluationThreatAssessment': 'InformationContent', 'DevelopmentPolicyTransferAssessment': 'ContextTransferAssessment', 'DevelopmentEvaluationSynthesis': 'InformationContent'}
PROPS = {'developmentInterventionSpecificationTarget': ('DevelopmentInterventionSpecification', 'Entity'), 'developmentInterventionSpecificationMechanism': ('DevelopmentInterventionSpecification', 'EconomicMechanismRecord'), 'developmentInterventionSpecificationObjective': ('DevelopmentInterventionSpecification', 'Proposition'), 'developmentInterventionSpecificationContext': ('DevelopmentInterventionSpecification', 'Context'), 'developmentInterventionSpecificationSource': ('DevelopmentInterventionSpecification', 'SourceVersion'), 'developmentEvaluationDesignIntervention': ('DevelopmentEvaluationDesign', 'DevelopmentInterventionSpecification'), 'developmentEvaluationDesignPopulation': ('DevelopmentEvaluationDesign', 'Entity'), 'developmentEvaluationDesignOutcome': ('DevelopmentEvaluationDesign', 'InformationContent'), 'developmentEvaluationDesignEstimand': ('DevelopmentEvaluationDesign', 'InformationContent'), 'developmentEvaluationDesignIdentification': ('DevelopmentEvaluationDesign', 'CausalIdentificationArgument'), 'developmentEvaluationDesignModel': ('DevelopmentEvaluationDesign', 'ModelSpecification'), 'developmentEvaluationDesignContext': ('DevelopmentEvaluationDesign', 'Context'), 'developmentAssignmentAccountDesign': ('DevelopmentAssignmentAccount', 'DevelopmentEvaluationDesign'), 'developmentAssignmentAccountUnit': ('DevelopmentAssignmentAccount', 'Entity'), 'developmentAssignmentAccountAlternative': ('DevelopmentAssignmentAccount', 'InformationContent'), 'developmentAssignmentAccountClaim': ('DevelopmentAssignmentAccount', 'Proposition'), 'developmentAssignmentAccountSource': ('DevelopmentAssignmentAccount', 'SourceVersion'), 'developmentImplementationAssessmentIntervention': ('DevelopmentImplementationAssessment', 'DevelopmentInterventionSpecification'), 'developmentImplementationAssessmentAssignment': ('DevelopmentImplementationAssessment', 'DevelopmentAssignmentAccount'), 'developmentImplementationAssessmentEvidence': ('DevelopmentImplementationAssessment', 'EvidenceItem'), 'developmentImplementationAssessmentClaim': ('DevelopmentImplementationAssessment', 'Proposition'), 'developmentImplementationAssessmentContext': ('DevelopmentImplementationAssessment', 'Context'), 'developmentCausalEffectAssessmentDesign': ('DevelopmentCausalEffectAssessment', 'DevelopmentEvaluationDesign'), 'developmentCausalEffectAssessmentIdentification': ('DevelopmentCausalEffectAssessment', 'CausalIdentificationArgument'), 'developmentCausalEffectAssessmentEstimate': ('DevelopmentCausalEffectAssessment', 'StatisticalInferenceResult'), 'developmentCausalEffectAssessmentOutcome': ('DevelopmentCausalEffectAssessment', 'DevelopmentOutcomeAssessment'), 'developmentCausalEffectAssessmentEvidence': ('DevelopmentCausalEffectAssessment', 'EvidenceItem'), 'developmentCausalEffectAssessmentClaim': ('DevelopmentCausalEffectAssessment', 'Proposition'), 'developmentCausalEffectAssessmentContext': ('DevelopmentCausalEffectAssessment', 'Context'), 'developmentEvaluationThreatAssessmentDesign': ('DevelopmentEvaluationThreatAssessment', 'DevelopmentEvaluationDesign'), 'developmentEvaluationThreatAssessmentTarget': ('DevelopmentEvaluationThreatAssessment', 'InformationContent'), 'developmentEvaluationThreatAssessmentEvidence': ('DevelopmentEvaluationThreatAssessment', 'EvidenceItem'), 'developmentEvaluationThreatAssessmentClaim': ('DevelopmentEvaluationThreatAssessment', 'Proposition'), 'developmentEvaluationThreatAssessmentContext': ('DevelopmentEvaluationThreatAssessment', 'Context'), 'developmentPolicyTransferAssessmentFinding': ('DevelopmentPolicyTransferAssessment', 'DevelopmentCausalEffectAssessment'), 'developmentPolicyTransferAssessmentIntervention': ('DevelopmentPolicyTransferAssessment', 'DevelopmentInterventionSpecification'), 'developmentPolicyTransferAssessmentAssumption': ('DevelopmentPolicyTransferAssessment', 'Proposition'), 'developmentPolicyTransferAssessmentClaim': ('DevelopmentPolicyTransferAssessment', 'Proposition'), 'developmentEvaluationSynthesisStudy': ('DevelopmentEvaluationSynthesis', 'InformationContent'), 'developmentEvaluationSynthesisEffect': ('DevelopmentEvaluationSynthesis', 'DevelopmentCausalEffectAssessment'), 'developmentEvaluationSynthesisThreat': ('DevelopmentEvaluationSynthesis', 'DevelopmentEvaluationThreatAssessment'), 'developmentEvaluationSynthesisEvidence': ('DevelopmentEvaluationSynthesis', 'EvidenceItem'), 'developmentEvaluationSynthesisContext': ('DevelopmentEvaluationSynthesis', 'Context'), 'developmentEvaluationSynthesisQuestion': ('DevelopmentEvaluationSynthesis', 'Proposition')}

@pytest.fixture(scope='module')
def graph():
    return Graph().parse(FILE, format='turtle')

@pytest.fixture(scope='module')
def prior_graph():
    g=Graph()
    for f in PREVIOUS: g.parse(f,format='turtle')
    return g

def names(g,kind):
    return {s for s in g.subjects(RDF.type,kind) if str(s).startswith(str(E))}

def closure_rdfs(g):
    out=Graph();out+=g
    while True:
        add=set()
        for p,_,c in out.triples((None,RDFS.domain,None)):
            add.update((x,RDF.type,c) for x in out.subjects(p,None))
        for p,_,c in out.triples((None,RDFS.range,None)):
            add.update((x,RDF.type,c) for x in out.objects(None,p) if isinstance(x,URIRef))
        for a,_,b in out.triples((None,RDF.type,None)):
            add.update((a,RDF.type,c) for c in out.objects(b,RDFS.subClassOf))
        missing=add.difference(out)
        if not missing: return out
        for triple in missing:out.add(triple)

def test_identity_version_import_chain(graph,prior_graph):
    assert (IRI,RDF.type,OWL.Ontology) in graph
    assert (IRI,OWL.versionIRI,migrated_version(ROOT, str(IRI)+'/0.1.0-alpha.1')) in graph
    assert (IRI,OWL.imports,UP) in graph
    assert (UP,RDF.type,OWL.Ontology) in prior_graph
    assert len(set(graph.subjects(RDF.type,OWL.Ontology)))==1
    assert (IRI,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/causal-identification')) in graph
    assert (IRI,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/statistical-inference')) in graph

@pytest.mark.parametrize('name,base',sorted(CLASSES.items()))
def test_classes_documented_and_reused(graph,name,base):
    u=E[name]
    assert (u,RDF.type,OWL.Class) in graph
    assert list(graph.objects(u,RDFS.subClassOf))==[E[base]]
    assert len(list(graph.objects(u,RDFS.label)))==1
    assert len(list(graph.objects(u,RDFS.comment)))==1

@pytest.mark.parametrize('name,pair',sorted(PROPS.items()))
def test_properties_typed_documented_and_scoped(graph,name,pair):
    u=E[name]
    assert (u,RDF.type,OWL.ObjectProperty) in graph
    assert list(graph.objects(u,RDFS.domain))==[E[pair[0]]]
    assert list(graph.objects(u,RDFS.range))==[E[pair[1]]]
    assert len(list(graph.objects(u,RDFS.label)))==1
    assert len(list(graph.objects(u,RDFS.comment)))==1

def test_exact_signature_and_no_de1_de7_collision(graph,prior_graph):
    assert names(graph,OWL.Class)=={E[n] for n in CLASSES}
    assert names(graph,OWL.ObjectProperty)=={E[n] for n in PROPS}
    assert names(graph,OWL.DatatypeProperty)==set()
    for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        assert not names(graph,kind)&names(prior_graph,kind)
    assert {'development-economics-foundations.ttl', 'development-economics-poverty-inequality.ttl', 'development-economics-theories-structural-change.ttl', 'development-economics-human-capital-health-demography.ttl', 'development-economics-rural-urban-migration.ttl', 'development-economics-institutions-history-geography.ttl', 'development-economics-finance-trade-technology-sustainability.ttl'}.issubset({p.name for p in PREVIOUS})

def test_reference_integrity_prior_de(graph,prior_graph):
    ours=names(graph,OWL.Class)
    external=({E[base] for base in CLASSES.values()}|{E[t] for d,r in PROPS.values() for t in (d,r)})-ours
    for u in external:
        if u.split('/')[-1].startswith('Development'):
            assert (u,RDF.type,OWL.Class) in prior_graph,f'Missing DE prerequisite: {u}'

def test_repository_class_resolution():
    # No network resolution, test weakening or special-case skipping: full checkout required.
    expected={
        'Entity':'ontology/foundations/entity.ttl',
        'InformationContent':'ontology/foundations/entity.ttl',
        'Context':'ontology/foundations/entity.ttl',
        'EvidenceItem':'ontology/foundations/context.ttl',
        'SourceVersion':'ontology/foundations/context.ttl',
        'ModelSpecification':'ontology/foundations/context.ttl',
        'Proposition':'ontology/foundations/epistemology.ttl',
        'EconomicMechanismRecord':'ontology/core/decisions.ttl',
        'CausalIdentificationArgument':'ontology/domains/statistics/causal-identification.ttl',
        'StatisticalInferenceResult':'ontology/domains/statistics/statistical-inference.ttl',
    }
    for term,path in expected.items():
        source=ROOT/path
        assert source.is_file(),f'Missing required repository dependency: {source}'
        g=Graph().parse(source,format='turtle')
        assert (E[term],RDF.type,OWL.Class) in g,f'Missing class {term} in {source}'

def test_no_unwarranted_owl_axioms(graph):
    forbidden=(OWL.sameAs,OWL.equivalentClass,OWL.propertyChainAxiom,OWL.hasKey,
               OWL.disjointUnionOf,OWL.inverseOf,OWL.oneOf,OWL.equivalentProperty)
    for p in forbidden:assert not list(graph.triples((None,p,None)))
    for k in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.Restriction):
        assert not list(graph.subjects(RDF.type,k))
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))

def test_inference_positive_types_not_causal_certification(graph,prior_graph):
    ex=Namespace('urn:de8:infer:')
    kg=Graph();kg+=graph;kg+=prior_graph
    kg.add((ex.design,E.developmentEvaluationDesignIntervention,ex.treatment))
    kg.add((ex.effect,E.developmentCausalEffectAssessmentIdentification,ex.assumed_identification))
    kg.add((ex.effect,E.developmentCausalEffectAssessmentEstimate,ex.estimate))
    res=closure_rdfs(kg)
    assert (ex.design,RDF.type,E.DevelopmentEvaluationDesign) in res
    assert (ex.design,RDF.type,E.InformationContent) in res
    assert (ex.treatment,RDF.type,E.DevelopmentInterventionSpecification) in res
    assert (ex.effect,RDF.type,E.DevelopmentCausalEffectAssessment) in res
    assert (ex.assumed_identification,RDF.type,E.CausalIdentificationArgument) in res
    assert (ex.estimate,RDF.type,E.StatisticalInferenceResult) in res
    assert not list(res.triples((ex.effect,E.establishedCausalEffect,None)))

def test_assignment_offer_does_not_entail_receipt(graph):
    ex=Namespace('urn:de8:assignment:')
    kg=Graph();kg+=graph
    kg.add((ex.offering,E.developmentAssignmentAccountUnit,ex.school))
    kg.add((ex.offering,E.developmentAssignmentAccountAlternative,ex.tutoring))
    kg.add((ex.actual_delivery,E.developmentImplementationAssessmentAssignment,ex.offering))
    assert not list(kg.triples((ex.school,E.receivedTreatment,None)))
    assert not list(kg.triples((ex.offering,E.wasRandomised,None)))

def test_rival_estimands_and_null_results_remain_distinct(graph):
    ex=Namespace('urn:de8:estimands:')
    kg=Graph();kg+=graph
    for u in (ex.intent_to_treat,ex.effect_on_treated,ex.spillover_estimand):
        kg.add((ex.design,E.developmentEvaluationDesignEstimand,u))
    for p in (ex.positive_claim,ex.null_claim,ex.negative_claim):
        kg.add((ex.effect,E.developmentCausalEffectAssessmentClaim,p))
    assert len(set(kg.objects(ex.design,E.developmentEvaluationDesignEstimand)))==3
    assert len(set(kg.objects(ex.effect,E.developmentCausalEffectAssessmentClaim)))==3
    assert not list(kg.triples((None,E.isUniversallyEffective,None)))

def test_unseen_evaluation_method_not_blocked_by_taxonomy(graph):
    ex=Namespace('urn:de8:novel:')
    kg=Graph();kg+=graph
    kg.add((ex.new_design,RDF.type,E.DevelopmentEvaluationDesign))
    kg.add((ex.new_design,E.developmentEvaluationDesignModel,ex.adaptive_ai_assisted_natural_experiment))
    kg.add((ex.new_design,E.developmentEvaluationDesignIdentification,ex.partial_identification_argument))
    kg.add((ex.threat,E.developmentEvaluationThreatAssessmentTarget,ex.unknown_interference_pattern))
    kg.add((ex.threat,E.developmentEvaluationThreatAssessmentClaim,ex.candidate_bias))
    assert (ex.new_design,E.developmentEvaluationDesignModel,ex.adaptive_ai_assisted_natural_experiment) in kg
    assert not list(kg.triples((None,E.provenIdentification,None)))

def test_policy_transfer_is_not_automatic(graph):
    ex=Namespace('urn:de8:transfer:')
    shared = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    kg = graph + shared
    kg.add((ex.transfer,RDF.type,E.DevelopmentPolicyTransferAssessment))
    kg.add((ex.transfer,E.developmentPolicyTransferAssessmentFinding,ex.source_effect))
    kg.add((ex.transfer,E.transferSourceContext,ex.source_economy))
    kg.add((ex.transfer,E.transferTargetContext,ex.new_economy))
    kg.add((ex.transfer,E.developmentPolicyTransferAssessmentAssumption,ex.context_equivalence_hypothesis))
    inferred = closure_rdfs(kg)
    assert (ex.transfer,RDF.type,E.ContextTransferAssessment) in inferred
    assert (ex.new_economy,RDF.type,E.Context) in inferred
    assert set(inferred.objects(ex.transfer,E.transferSourceContext)) == {ex.source_economy}
    assert set(inferred.objects(ex.transfer,E.transferTargetContext)) == {ex.new_economy}
    assert not list(inferred.triples((ex.new_economy,E.hasSameEffect,None)))

def test_conflicting_studies_and_threats_are_preserved(graph):
    ex=Namespace('urn:de8:synthesis:')
    kg=Graph();kg+=graph
    for u in (ex.experimental,ex.quasi_experimental,ex.theory_based,ex.unknown_study):
        kg.add((ex.review,E.developmentEvaluationSynthesisStudy,u))
    for u in (ex.attrition,ex.contamination,ex.interference):
        kg.add((ex.review,E.developmentEvaluationSynthesisThreat,u))
    assert len(set(kg.objects(ex.review,E.developmentEvaluationSynthesisStudy)))==4
    assert len(set(kg.objects(ex.review,E.developmentEvaluationSynthesisThreat)))==3
    assert not list(kg.triples((ex.review,E.establishesTruth,None)))

def test_ethics_evidence_no_automatic_approval(graph):
    ex=Namespace('urn:de8:ethics:')
    kg=Graph();kg+=graph
    kg.add((ex.concern,E.developmentEvaluationThreatAssessmentClaim,ex.consent_claim))
    kg.add((ex.concern,E.developmentEvaluationThreatAssessmentEvidence,ex.review_document))
    assert not list(kg.triples((ex.concern,E.ethicallyApproved,None)))
