"""IEH4: historical evolution, alternative trajectories and epistemic limits.
Full-checkout test intentionally active in EFFO; isolated ZIP-only staging deselects it.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'ontology/domains/institutional-economics-economic-history'
FILE=BASE/'institutional-economic-history-evolution-path-dependence.ttl'
PREVIOUS=sorted(x for x in BASE.glob('*.ttl') if x != FILE)
E=Namespace('https://w3id.org/effo/')
N='https://w3id.org/effo/ontology/'
I=URIRef(N+'domains/institutional-economics-economic-history-evolution-path-dependence')
PRE=URIRef(N+'domains/institutional-economics-economic-history-transaction-costs-contracts-organisation')
PARENTS={'InstitutionalHistoricalSequenceAccount': 'InformationContent', 'InstitutionalTransitionAssessment': 'EvidenceAssessment', 'InstitutionalPersistenceAssessment': 'EvidenceAssessment', 'InstitutionalPathDependenceAssessment': 'EvidenceAssessment', 'InstitutionalCriticalJunctureAssessment': 'EvidenceAssessment', 'InstitutionalFeedbackMechanismAccount': 'InformationContent', 'InstitutionalHistoricalContingencyAssessment': 'EvidenceAssessment', 'InstitutionalTrajectoryComparison': 'InformationContent'}
PROPERTIES={'institutionalHistoricalSequenceAccountEarlier': ('InstitutionalHistoricalSequenceAccount', 'HistoricalEconomicEpisodeAccount'), 'institutionalHistoricalSequenceAccountLater': ('InstitutionalHistoricalSequenceAccount', 'HistoricalEconomicEpisodeAccount'), 'institutionalHistoricalSequenceAccountTime': ('InstitutionalHistoricalSequenceAccount', 'TemporalContext'), 'institutionalHistoricalSequenceAccountSource': ('InstitutionalHistoricalSequenceAccount', 'SourceVersion'), 'institutionalHistoricalSequenceAccountClaim': ('InstitutionalHistoricalSequenceAccount', 'Proposition'), 'institutionalHistoricalSequenceAccountEvidence': ('InstitutionalHistoricalSequenceAccount', 'EvidenceItem'), 'institutionalTransitionAssessmentBefore': ('InstitutionalTransitionAssessment', 'InstitutionalConfigurationAccount'), 'institutionalTransitionAssessmentAfter': ('InstitutionalTransitionAssessment', 'InstitutionalConfigurationAccount'), 'institutionalTransitionAssessmentAccount': ('InstitutionalTransitionAssessment', 'InstitutionalContinuityChangeAccount'), 'institutionalTransitionAssessmentMechanism': ('InstitutionalTransitionAssessment', 'EconomicMechanismRecord'), 'institutionalTransitionAssessmentContext': ('InstitutionalTransitionAssessment', 'Context'), 'institutionalTransitionAssessmentClaim': ('InstitutionalTransitionAssessment', 'Proposition'), 'institutionalPersistenceAssessmentConfiguration': ('InstitutionalPersistenceAssessment', 'InstitutionalConfigurationAccount'), 'institutionalPersistenceAssessmentEarlierTime': ('InstitutionalPersistenceAssessment', 'TemporalContext'), 'institutionalPersistenceAssessmentLaterTime': ('InstitutionalPersistenceAssessment', 'TemporalContext'), 'institutionalPersistenceAssessmentEvidence': ('InstitutionalPersistenceAssessment', 'EvidenceItem'), 'institutionalPersistenceAssessmentClaim': ('InstitutionalPersistenceAssessment', 'Proposition'), 'institutionalPersistenceAssessmentSource': ('InstitutionalPersistenceAssessment', 'SourceVersion'), 'institutionalPathDependenceAssessmentEarlier': ('InstitutionalPathDependenceAssessment', 'InstitutionalConfigurationAccount'), 'institutionalPathDependenceAssessmentLater': ('InstitutionalPathDependenceAssessment', 'InstitutionalConfigurationAccount'), 'institutionalPathDependenceAssessmentMechanism': ('InstitutionalPathDependenceAssessment', 'EconomicMechanismRecord'), 'institutionalPathDependenceAssessmentModel': ('InstitutionalPathDependenceAssessment', 'ModelSpecification'), 'institutionalPathDependenceAssessmentEvidence': ('InstitutionalPathDependenceAssessment', 'EvidenceItem'), 'institutionalPathDependenceAssessmentClaim': ('InstitutionalPathDependenceAssessment', 'Proposition'), 'institutionalCriticalJunctureAssessmentEpisode': ('InstitutionalCriticalJunctureAssessment', 'HistoricalEconomicEpisodeAccount'), 'institutionalCriticalJunctureAssessmentAlternative': ('InstitutionalCriticalJunctureAssessment', 'HistoricalInterpretationAccount'), 'institutionalCriticalJunctureAssessmentMechanism': ('InstitutionalCriticalJunctureAssessment', 'EconomicMechanismRecord'), 'institutionalCriticalJunctureAssessmentClaim': ('InstitutionalCriticalJunctureAssessment', 'Proposition'), 'institutionalCriticalJunctureAssessmentEvidence': ('InstitutionalCriticalJunctureAssessment', 'EvidenceItem'), 'institutionalCriticalJunctureAssessmentContext': ('InstitutionalCriticalJunctureAssessment', 'Context'), 'institutionalFeedbackMechanismAccountActor': ('InstitutionalFeedbackMechanismAccount', 'EconomicAgent'), 'institutionalFeedbackMechanismAccountPractice': ('InstitutionalFeedbackMechanismAccount', 'InstitutionalPracticeAccount'), 'institutionalFeedbackMechanismAccountMechanism': ('InstitutionalFeedbackMechanismAccount', 'EconomicMechanismRecord'), 'institutionalFeedbackMechanismAccountPath': ('InstitutionalFeedbackMechanismAccount', 'InstitutionalPathDependenceAssessment'), 'institutionalFeedbackMechanismAccountClaim': ('InstitutionalFeedbackMechanismAccount', 'Proposition'), 'institutionalFeedbackMechanismAccountContext': ('InstitutionalFeedbackMechanismAccount', 'Context'), 'institutionalHistoricalContingencyAssessmentCondition': ('InstitutionalHistoricalContingencyAssessment', 'Proposition'), 'institutionalHistoricalContingencyAssessmentEpisode': ('InstitutionalHistoricalContingencyAssessment', 'HistoricalEconomicEpisodeAccount'), 'institutionalHistoricalContingencyAssessmentAlternative': ('InstitutionalHistoricalContingencyAssessment', 'InstitutionalHistoricalSequenceAccount'), 'institutionalHistoricalContingencyAssessmentEvidence': ('InstitutionalHistoricalContingencyAssessment', 'EvidenceItem'), 'institutionalHistoricalContingencyAssessmentModel': ('InstitutionalHistoricalContingencyAssessment', 'ModelSpecification'), 'institutionalHistoricalContingencyAssessmentContext': ('InstitutionalHistoricalContingencyAssessment', 'Context'), 'institutionalTrajectoryComparisonPath': ('InstitutionalTrajectoryComparison', 'InstitutionalHistoricalSequenceAccount'), 'institutionalTrajectoryComparisonAlternativePath': ('InstitutionalTrajectoryComparison', 'InstitutionalHistoricalSequenceAccount'), 'institutionalTrajectoryComparisonInterpretation': ('InstitutionalTrajectoryComparison', 'HistoricalInterpretationAccount'), 'institutionalTrajectoryComparisonEvidence': ('InstitutionalTrajectoryComparison', 'EvidenceItem'), 'institutionalTrajectoryComparisonMethod': ('InstitutionalTrajectoryComparison', 'AssessmentMethod'), 'institutionalTrajectoryComparisonContext': ('InstitutionalTrajectoryComparison', 'Context')}

@pytest.fixture(scope='module')
def schema(): return Graph().parse(FILE,format='turtle')

def test_exact_ontology_identity_and_import(schema):
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in schema
    assert set(schema.objects(I,OWL.imports))=={PRE}

def test_exact_signature_and_additive_reuse(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E[k] for k in PARENTS}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[k] for k in PROPERTIES}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
    assert len(PREVIOUS)>=3
    for prior in PREVIOUS:
        old=Graph().parse(prior,format='turtle')
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(schema.subjects(RDF.type,kind)).isdisjoint(set(old.subjects(RDF.type,kind)))

@pytest.mark.parametrize('name,parent',sorted(PARENTS.items()))
def test_class_parent_and_documentation(schema,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in schema
    assert list(schema.objects(E[name],RDFS.label))
    assert list(schema.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name,signature',sorted(PROPERTIES.items()))
def test_property_domain_range_and_documentation(schema,name,signature):
    d,r=signature
    assert (E[name],RDFS.domain,E[d]) in schema
    assert (E[name],RDFS.range,E[r]) in schema
    assert list(schema.objects(E[name],RDFS.comment))
    assert list(schema.objects(E[name],RDFS.label))

@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_no_automatic_causal_or_transitive_inferences(schema,name):
    for predicate in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.propertyDisjointWith):
        assert not list(schema.objects(E[name],predicate))
    for kind in (OWL.TransitiveProperty,OWL.FunctionalProperty,OWL.InverseFunctionalProperty):
        assert (E[name],RDF.type,kind) not in schema

@pytest.mark.parametrize('predicate',[
    OWL.equivalentClass,OWL.disjointWith,OWL.AllDisjointClasses,OWL.Restriction,
    OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue,OWL.hasKey,
    OWL.oneOf,OWL.unionOf,OWL.intersectionOf,OWL.complementOf,
    OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.sameAs,
])
def test_no_unwarranted_axioms(schema,predicate):
    assert not list(schema.triples((None,predicate,None)))

@pytest.mark.parametrize('source',[
    'www.ica.org/standards/RiC/RiC-O_1-1.html',
    'www.unesco.org/en/legal-affairs/recommendation-concerning-preservation',
])
def test_official_sources_referenced_without_regulatory_enactment(schema,source):
    links={str(u) for u in schema.objects(I,RDFS.seeAlso)}
    assert any(source in x for x in links)
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

@pytest.mark.parametrize('term',[
    'HistoricalEconomicEpisodeAccount','InstitutionalConfigurationAccount',
    'InstitutionalContinuityChangeAccount','EconomicMechanismRecord',
    'TemporalContext','SourceVersion','EvidenceItem','Proposition',
    'EconomicAgent','HistoricalInterpretationAccount','ModelSpecification',
])
def test_reused_terms_not_redeclared(schema,term):
    assert (E[term],RDF.type,OWL.Class) not in schema

@pytest.mark.parametrize('case',[
    'medieval-credit-network','unknown-ai-native-institution','self-organising-community-governance',
    'colonial-legal-systems','historical-banking-shocks','climate-driven-institutional-adaptation',
    'sudden-regime-change','slow-informal-practice-drift','counterfactual-trade-route',
    'post-disaster-reconstruction','institutional-collapse-and-rebirth','future-multinational-currency',
])
def test_rival_historical_paths_and_unseen_mechanisms(schema,case):
    n=Namespace('urn:effo:ieh4:'+case+':')
    g=Graph()
    for s,c in ((n.sequenceA,E.InstitutionalHistoricalSequenceAccount),
                (n.sequenceB,E.InstitutionalHistoricalSequenceAccount),
                (n.rivalA,E.HistoricalInterpretationAccount),
                (n.rivalB,E.HistoricalInterpretationAccount),
                (n.comparison,E.InstitutionalTrajectoryComparison),
                (n.juncture,E.InstitutionalCriticalJunctureAssessment),
                (n.contingency,E.InstitutionalHistoricalContingencyAssessment)):
        g.add((s,RDF.type,c))
    for p,v in ((E.institutionalTrajectoryComparisonPath,n.sequenceA),
                (E.institutionalTrajectoryComparisonAlternativePath,n.sequenceB),
                (E.institutionalTrajectoryComparisonInterpretation,n.rivalA),
                (E.institutionalTrajectoryComparisonInterpretation,n.rivalB),
                (E.institutionalTrajectoryComparisonEvidence,n.sourceA),
                (E.institutionalTrajectoryComparisonEvidence,n.sourceB)):
        g.add((n.comparison,p,v))
    g.add((n.sequenceA,E.institutionalHistoricalSequenceAccountEarlier,n.episodeA))
    g.add((n.sequenceA,E.institutionalHistoricalSequenceAccountLater,n.episodeB))
    g.add((n.contingency,E.institutionalHistoricalContingencyAssessmentAlternative,n.sequenceB))
    assert len(set(g.objects(n.comparison,E.institutionalTrajectoryComparisonInterpretation)))==2
    assert len(set(g.objects(n.comparison,E.institutionalTrajectoryComparisonEvidence)))==2
    assert (n.episodeA,RDF.type,E.Event) not in g
    assert (n.episodeB,RDF.type,E.Event) not in g
    assert (n.sequenceB,RDF.type,E.RealisedOutcomeRecord) not in g
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_positive_rdfs_domain_range_subclass_inference(schema):
    # Limited, explicit RDFS demonstration (not a proof of non-entailment under OWL).
    a=URIRef('urn:ieh4:synthetic:assessment')
    b=URIRef('urn:ieh4:synthetic:hypothesis')
    p=E.institutionalPathDependenceAssessmentClaim
    g=Graph()
    for x in schema: g.add(x)
    g.add((a,p,b))
    for _ in range(5):
        new=set()
        for s,rel,o in list(g):
            for c in schema.objects(rel,RDFS.domain):new.add((s,RDF.type,c))
            for c in schema.objects(rel,RDFS.range):new.add((o,RDF.type,c))
            if rel==RDF.type:
                for sup in schema.objects(o,RDFS.subClassOf):new.add((s,RDF.type,sup))
        delta=new-set(g)
        if not delta:break
        for t in delta:g.add(t)
    assert (a,RDF.type,E.InstitutionalPathDependenceAssessment) in g
    assert (a,RDF.type,E.EvidenceAssessment) in g
    assert (b,RDF.type,E.Proposition) in g
    assert (a,RDF.type,E.RealisedOutcomeRecord) not in g

def test_multiple_and_reflexive_temporal_descriptions_allowed(schema):
    # No unique predecessor, total order or OWL restriction on chronology.
    n=Namespace('urn:ieh4:temporal:')
    g=Graph()
    for p,o in ((E.institutionalHistoricalSequenceAccountEarlier,n.episodeA),
                (E.institutionalHistoricalSequenceAccountEarlier,n.episodeB),
                (E.institutionalHistoricalSequenceAccountLater,n.episodeC),
                (E.institutionalHistoricalSequenceAccountLater,n.episodeA)):
        g.add((n.account,p,o))
    assert len(set(g.objects(n.account,E.institutionalHistoricalSequenceAccountEarlier)))==2
    assert len(set(g.objects(n.account,E.institutionalHistoricalSequenceAccountLater)))==2
    assert (E.institutionalHistoricalSequenceAccountEarlier,RDF.type,OWL.FunctionalProperty) not in schema
    assert not list(schema.triples((None,OWL.disjointWith,None)))

def test_actual_full_checkout_import_closure_and_classes():
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    ids={str(I),str(PRE)}
    assert ids <= set(modules)
    closure=plan(modules,[str(I)])
    combined=Graph()
    for entry in closure:
        combined.parse(ROOT/entry['path'],format='turtle')
    used=set(PARENTS.values())
    used.update(term for dr in PROPERTIES.values() for term in dr)
    assert all((E[term],RDF.type,OWL.Class) in combined for term in used)
    referenced={x for pred in (RDFS.domain,RDFS.range,RDFS.subClassOf)
                for x in Graph().parse(FILE,format="turtle").objects(None,pred)}
    assert referenced <= set(combined.subjects(RDF.type,OWL.Class))
    assert ids <= {str(x) for x in combined.subjects(RDF.type,OWL.Ontology)}
