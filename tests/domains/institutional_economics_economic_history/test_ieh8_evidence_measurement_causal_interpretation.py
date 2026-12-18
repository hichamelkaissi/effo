"""IEH8: archival provenance, measurement revision and historical identification competencies.
Full-repository import declaration gate stays enabled in CI; it is not a network request.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL
import pytest
ROOT=Path(__file__).resolve().parents[3]
F=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-evidence-measurement-causal-interpretation.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-evidence-measurement-causal-interpretation')
IMPORTS={URIRef(x) for x in ['https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-long-run-structural-transformation', 'https://w3id.org/effo/ontology/domains/statistical-data', 'https://w3id.org/effo/ontology/domains/causal-identification', 'https://w3id.org/effo/ontology/domains/statistical-evaluation', 'https://w3id.org/effo/ontology/epistemic-evaluation']}
CLASSES={'HistoricalArchivalSourceAccount': 'InformationContent',
 'HistoricalCausalIdentificationAssessment': 'EvidenceAssessment',
 'HistoricalComparabilityAssessment': 'EvidenceAssessment',
 'HistoricalCounterfactualAssessment': 'EvidenceAssessment',
 'HistoricalEvidenceSynthesis': 'EvidenceAssessment',
 'HistoricalMeasurementReconstructionAccount': 'InformationContent',
 'HistoricalRecordCoverageAssessment': 'EvidenceAssessment',
 'HistoricalSelectionBiasAssessment': 'EvidenceAssessment'}
PROPERTIES={'historicalArchivalSourceAccountArchiveClaim': ('HistoricalArchivalSourceAccount', 'Proposition'),
 'historicalArchivalSourceAccountArchiveContext': ('HistoricalArchivalSourceAccount', 'Context'),
 'historicalArchivalSourceAccountArchiveEpisode': ('HistoricalArchivalSourceAccount', 'HistoricalEconomicEpisodeAccount'),
 'historicalArchivalSourceAccountArchiveEvidence': ('HistoricalArchivalSourceAccount', 'EvidenceItem'),
 'historicalArchivalSourceAccountArchiveProvenance': ('HistoricalArchivalSourceAccount', 'ProvenanceRecord'),
 'historicalArchivalSourceAccountArchiveRecord': ('HistoricalArchivalSourceAccount', 'SourceVersion'),
 'historicalSelectionBiasAssessmentClaim': ('HistoricalSelectionBiasAssessment', 'Proposition'),
 'historicalSelectionBiasAssessmentDependence': ('HistoricalSelectionBiasAssessment', 'EvidenceDependenceRecord'),
 'historicalSelectionBiasAssessmentEvidence': ('HistoricalSelectionBiasAssessment', 'EvidenceItem'),
 'historicalSelectionBiasAssessmentMechanism': ('HistoricalSelectionBiasAssessment', 'EconomicMechanismRecord'),
 'historicalSelectionBiasAssessmentPopulation': ('HistoricalSelectionBiasAssessment', 'StatisticalPopulation'),
 'historicalSelectionBiasAssessmentSample': ('HistoricalSelectionBiasAssessment', 'StatisticalSample'),
 'historicalCausalIdentificationAssessmentArgument': ('HistoricalCausalIdentificationAssessment', 'CausalIdentificationArgument'),
 'historicalCausalIdentificationAssessmentClaim': ('HistoricalCausalIdentificationAssessment', 'Proposition'),
 'historicalCausalIdentificationAssessmentContext': ('HistoricalCausalIdentificationAssessment', 'Context'),
 'historicalCausalIdentificationAssessmentEvidence': ('HistoricalCausalIdentificationAssessment', 'EvidenceItem'),
 'historicalCausalIdentificationAssessmentMechanism': ('HistoricalCausalIdentificationAssessment', 'EconomicMechanismRecord'),
 'historicalCausalIdentificationAssessmentThreat': ('HistoricalCausalIdentificationAssessment', 'HistoricalSelectionBiasAssessment'),
 'historicalComparabilityAssessmentClaim': ('HistoricalComparabilityAssessment', 'Proposition'),
 'historicalComparabilityAssessmentEarlier': ('HistoricalComparabilityAssessment', 'StatisticalMeasure'),
 'historicalComparabilityAssessmentEvidence': ('HistoricalComparabilityAssessment', 'EvidenceItem'),
 'historicalComparabilityAssessmentFramework': ('HistoricalComparabilityAssessment', 'NationalAccountingFramework'),
 'historicalComparabilityAssessmentLater': ('HistoricalComparabilityAssessment', 'StatisticalMeasure'),
 'historicalComparabilityAssessmentMethod': ('HistoricalComparabilityAssessment', 'AssessmentMethod'),
 'historicalCounterfactualAssessmentClaim': ('HistoricalCounterfactualAssessment', 'Proposition'),
 'historicalCounterfactualAssessmentContext': ('HistoricalCounterfactualAssessment', 'Context'),
 'historicalCounterfactualAssessmentEpisode': ('HistoricalCounterfactualAssessment', 'HistoricalEconomicEpisodeAccount'),
 'historicalCounterfactualAssessmentEvidence': ('HistoricalCounterfactualAssessment', 'EvidenceItem'),
 'historicalCounterfactualAssessmentMechanism': ('HistoricalCounterfactualAssessment', 'EconomicMechanismRecord'),
 'historicalCounterfactualAssessmentModel': ('HistoricalCounterfactualAssessment', 'ModelSpecification'),
 'historicalRecordCoverageAssessmentClaim': ('HistoricalRecordCoverageAssessment', 'Proposition'),
 'historicalRecordCoverageAssessmentContext': ('HistoricalRecordCoverageAssessment', 'Context'),
 'historicalRecordCoverageAssessmentDesign': ('HistoricalRecordCoverageAssessment', 'SamplingDesign'),
 'historicalRecordCoverageAssessmentPopulation': ('HistoricalRecordCoverageAssessment', 'StatisticalPopulation'),
 'historicalRecordCoverageAssessmentSample': ('HistoricalRecordCoverageAssessment', 'StatisticalSample'),
 'historicalRecordCoverageAssessmentSource': ('HistoricalRecordCoverageAssessment', 'SourceVersion'),
 'historicalMeasurementReconstructionAccountClaim': ('HistoricalMeasurementReconstructionAccount', 'Proposition'),
 'historicalMeasurementReconstructionAccountContext': ('HistoricalMeasurementReconstructionAccount', 'Context'),
 'historicalMeasurementReconstructionAccountMeasure': ('HistoricalMeasurementReconstructionAccount', 'StatisticalMeasure'),
 'historicalMeasurementReconstructionAccountMethod': ('HistoricalMeasurementReconstructionAccount', 'StatisticalCompilationMethod'),
 'historicalMeasurementReconstructionAccountOriginal': ('HistoricalMeasurementReconstructionAccount', 'SourceVersion'),
 'historicalMeasurementReconstructionAccountRevision': ('HistoricalMeasurementReconstructionAccount', 'SourceVersion'),
 'historicalEvidenceSynthesisArchive': ('HistoricalEvidenceSynthesis', 'HistoricalArchivalSourceAccount'),
 'historicalEvidenceSynthesisCausal': ('HistoricalEvidenceSynthesis', 'HistoricalCausalIdentificationAssessment'),
 'historicalEvidenceSynthesisClaim': ('HistoricalEvidenceSynthesis', 'Proposition'),
 'historicalEvidenceSynthesisDependence': ('HistoricalEvidenceSynthesis', 'EvidenceDependenceRecord'),
 'historicalEvidenceSynthesisMeasure': ('HistoricalEvidenceSynthesis', 'HistoricalMeasurementReconstructionAccount'),
 'historicalEvidenceSynthesisMethod': ('HistoricalEvidenceSynthesis', 'AssessmentMethod')}
@pytest.fixture(scope='module')
def graph():return Graph().parse(F,format='turtle')

def test_ontology_identity_version_imports(graph):
    assert set(graph.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in graph
    assert set(graph.objects(I,OWL.imports))==IMPORTS

def test_ieh8_exact_signature_and_previous_modules_unchanged(graph):
    assert set(graph.subjects(RDF.type,OWL.Class))=={E[x] for x in CLASSES}
    assert set(graph.subjects(RDF.type,OWL.ObjectProperty))=={E[x] for x in PROPERTIES}
    assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))
    older=sorted(F.parent.glob('institutional-economic-history-*.ttl'))
    assert F in older
    assert len(older)>=8  # preserve IEH8 baseline while allowing future independent modules
    for p in older:
        if p==F:continue
        previous=Graph().parse(p,format='turtle')
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(graph.subjects(RDF.type,kind)).isdisjoint(set(previous.subjects(RDF.type,kind)))

@pytest.mark.parametrize('name,parent',sorted(CLASSES.items()))
def test_classes_are_scoped_and_documented(graph,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in graph
    assert list(graph.objects(E[name],RDFS.label))
    assert list(graph.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name,signature',sorted(PROPERTIES.items()))
def test_properties_have_single_declared_domain_range_and_explanation(graph,name,signature):
    dom,ran=signature
    assert set(graph.objects(E[name],RDFS.domain))=={E[dom]}
    assert set(graph.objects(E[name],RDFS.range))=={E[ran]}
    assert list(graph.objects(E[name],RDFS.label))
    assert list(graph.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_no_universal_history_causation_or_evidential_rank(graph,name):
    for p in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,RDFS.subPropertyOf):
        assert not list(graph.objects(E[name],p))
    for typ in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.SymmetricProperty):
        assert (E[name],RDF.type,typ) not in graph

@pytest.mark.parametrize('pred',(OWL.equivalentClass,OWL.disjointWith,OWL.oneOf,OWL.unionOf,OWL.intersectionOf,OWL.complementOf,OWL.hasKey,OWL.sameAs,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality))
def test_no_closed_taxonomy_or_forced_certainty(graph,pred):
    assert not list(graph.triples((None,pred,None)))

def test_versioned_official_sources_are_metadata_not_logical_truth(graph):
    refs={str(x) for x in graph.objects(I,RDFS.seeAlso)}
    assert any('RiC-O_1-1.html' in s for s in refs)
    assert any('unesco.org' in s for s in refs)
    assert any('unstats.un.org/fpos' in s for s in refs)
    assert any('sna2025' in s for s in refs)
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))

@pytest.mark.parametrize('setting',(
    'medieval-merchant-ledger','colonial-tax-register','lost-census','oral-history',
    'digitised-newspaper','archival-reclassification','censored-archive',
    'retrospective-gdp-series','biassed-survivor-record','ai-governance-ledger',
    'future-alien-institution','unobserved-contract','competing-crisis-narratives'))
def test_unseen_sources_and_rival_historical_explanations_are_representable(graph,setting):
    n=Namespace('urn:effo:ieh8:'+setting+':');g=Graph()
    g.add((n.archive,RDF.type,E.HistoricalArchivalSourceAccount))
    g.add((n.bias,RDF.type,E.HistoricalSelectionBiasAssessment))
    g.add((n.causal,RDF.type,E.HistoricalCausalIdentificationAssessment))
    g.add((n.synthesis,RDF.type,E.HistoricalEvidenceSynthesis))
    for prop,val in ((E.historicalEvidenceSynthesisClaim,n.claimA),(E.historicalEvidenceSynthesisClaim,n.claimB),
                     (E.historicalEvidenceSynthesisArchive,n.archive),(E.historicalEvidenceSynthesisCausal,n.causal)):
        g.add((n.synthesis,prop,val))
    for prop,val in ((E.historicalCausalIdentificationAssessmentMechanism,n.mechanismA),(E.historicalCausalIdentificationAssessmentMechanism,n.mechanismB),
                     (E.historicalCausalIdentificationAssessmentThreat,n.bias),(E.historicalCausalIdentificationAssessmentClaim,n.claimA)):
        g.add((n.causal,prop,val))
    assert len(set(g.objects(n.synthesis,E.historicalEvidenceSynthesisClaim)))==2
    assert len(set(g.objects(n.causal,E.historicalCausalIdentificationAssessmentMechanism)))==2
    for forbidden in (E.Event,E.RealisedOutcomeRecord,E.EconomicAgent,E.LegalEnforceabilityAssessment):
        assert not list(g.subjects(RDF.type,forbidden))
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_positive_rdfs_typing_preserves_claim_referent_distinction(graph):
    n=Namespace('urn:effo:ieh8:inference:');g=Graph();g+=graph
    g.add((n.appraisal,E.historicalCausalIdentificationAssessmentClaim,n.disputedProposition))
    g.add((n.appraisal,E.historicalCausalIdentificationAssessmentThreat,n.selectionConcern))
    for _ in range(5):
        additions=set()
        for s,p,v in list(g):
            for d in graph.objects(p,RDFS.domain):additions.add((s,RDF.type,d))
            for r in graph.objects(p,RDFS.range):additions.add((v,RDF.type,r))
            if p==RDF.type:
                for parent in graph.objects(v,RDFS.subClassOf):additions.add((s,RDF.type,parent))
        new=additions-set(g)
        if not new:break
        for triple in new:g.add(triple)
    assert (n.appraisal,RDF.type,E.HistoricalCausalIdentificationAssessment) in g
    assert (n.appraisal,RDF.type,E.EvidenceAssessment) in g
    assert (n.disputedProposition,RDF.type,E.Proposition) in g
    assert (n.selectionConcern,RDF.type,E.HistoricalSelectionBiasAssessment) in g
    assert (n.appraisal,RDF.type,E.Event) not in g
    assert (n.disputedProposition,RDF.type,E.RealisedOutcomeRecord) not in g

def test_record_nonappearance_is_not_event_nonexistence(graph):
    n=Namespace('urn:effo:ieh8:missing:');g=Graph()
    g.add((n.coverage,E.historicalRecordCoverageAssessmentClaim,n.claimNoLedgerEntries))
    g.add((n.coverage,E.historicalRecordCoverageAssessmentPopulation,n.merchants))
    assert not list(g.triples((n.unrecordedTransaction,None,None)))
    assert not list(g.triples((None,OWL.complementOf,None)))
    assert (E.historicalRecordCoverageAssessmentClaim,RDF.type,OWL.FunctionalProperty) not in graph

def test_revision_and_historical_counterfactual_are_not_observed_outcomes(graph):
    n=Namespace('urn:effo:ieh8:revision:');g=Graph()
    g.add((n.reconstruction,E.historicalMeasurementReconstructionAccountOriginal,n.archiveEditionOne))
    g.add((n.reconstruction,E.historicalMeasurementReconstructionAccountRevision,n.archiveEditionTwo))
    g.add((n.counterfactual,E.historicalCounterfactualAssessmentClaim,n.alternativeHistory))
    assert n.archiveEditionOne!=n.archiveEditionTwo
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.subjects(RDF.type,E.Event))
    assert (E.historicalCounterfactualAssessmentClaim,RDF.type,OWL.FunctionalProperty) not in graph

def test_complete_repository_owl_import_closure_and_declarations():
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    assert len(closure)>=8
    combined=Graph()
    for entry in closure:combined.parse(ROOT/entry['path'],format='turtle')
    assert set(combined.objects(I,OWL.imports))==IMPORTS
    required=set(CLASSES.values()) | {x for pair in PROPERTIES.values() for x in pair}
    declared=set(combined.subjects(RDF.type,OWL.Class))
    assert {E[x] for x in required}<=declared
