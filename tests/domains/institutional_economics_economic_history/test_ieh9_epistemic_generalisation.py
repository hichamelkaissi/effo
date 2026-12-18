from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph,RDF,RDFS,OWL,Namespace,URIRef

ROOT=Path(__file__).resolve().parents[3]
F=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-epistemic-generalisation.ttl'
I=URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-epistemic-generalisation')
E=Namespace('https://w3id.org/effo/')
IMPORTS=set(map(URIRef,['https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-evidence-measurement-causal-interpretation', 'https://w3id.org/effo/ontology/extensions/epistemology/scoped-mechanism-composition', 'https://w3id.org/effo/ontology/epistemic-evaluation']))
CLASSES={'InstitutionalConditionalReasoningAccount': 'InformationContent',
 'InstitutionalCrossContextTransferAssessment': 'EvidenceAssessment',
 'InstitutionalEpistemicChallengeAssessment': 'EvidenceAssessment',
 'InstitutionalGeneralisationComparison': 'EvidenceAssessment',
 'InstitutionalHistoricalAnalogyAssessment': 'EvidenceAssessment',
 'InstitutionalKnowledgeGraphAlignmentAssessment': 'EvidenceAssessment',
 'InstitutionalNovelEvidenceIntegrationAssessment': 'EvidenceAssessment',
 'InstitutionalNovelMechanismAccount': 'InformationContent'}
PROPERTIES={'institutionalKnowledgeGraphAlignmentAssessmentCandidate': ('InstitutionalKnowledgeGraphAlignmentAssessment', 'Entity'),
 'institutionalKnowledgeGraphAlignmentAssessmentChallenge': ('InstitutionalKnowledgeGraphAlignmentAssessment', 'DefeaterAssessment'),
 'institutionalKnowledgeGraphAlignmentAssessmentContext': ('InstitutionalKnowledgeGraphAlignmentAssessment', 'Context'),
 'institutionalKnowledgeGraphAlignmentAssessmentExpression': ('InstitutionalKnowledgeGraphAlignmentAssessment', 'InformationContent'),
 'institutionalKnowledgeGraphAlignmentAssessmentInterpretation': ('InstitutionalKnowledgeGraphAlignmentAssessment',
                                 'ScopedReferentInterpretationRecord'),
 'institutionalKnowledgeGraphAlignmentAssessmentSource': ('InstitutionalKnowledgeGraphAlignmentAssessment', 'SourceVersion'),
 'institutionalHistoricalAnalogyAssessmentContext': ('InstitutionalHistoricalAnalogyAssessment', 'Context'),
 'institutionalHistoricalAnalogyAssessmentCounterclaim': ('InstitutionalHistoricalAnalogyAssessment', 'Proposition'),
 'institutionalHistoricalAnalogyAssessmentEvidence': ('InstitutionalHistoricalAnalogyAssessment', 'EvidenceItem'),
 'institutionalHistoricalAnalogyAssessmentGuardedReview': ('InstitutionalHistoricalAnalogyAssessment', 'ScopedGeneralisationAssessment'),
 'institutionalHistoricalAnalogyAssessmentSource': ('InstitutionalHistoricalAnalogyAssessment', 'ScopedReferentInterpretationRecord'),
 'institutionalHistoricalAnalogyAssessmentTarget': ('InstitutionalHistoricalAnalogyAssessment', 'ScopedReferentInterpretationRecord'),
 'institutionalEpistemicChallengeAssessmentClaim': ('InstitutionalEpistemicChallengeAssessment', 'Proposition'),
 'institutionalEpistemicChallengeAssessmentContext': ('InstitutionalEpistemicChallengeAssessment', 'Context'),
 'institutionalEpistemicChallengeAssessmentDefeater': ('InstitutionalEpistemicChallengeAssessment', 'DefeaterAssessment'),
 'institutionalEpistemicChallengeAssessmentEvidence': ('InstitutionalEpistemicChallengeAssessment', 'EvidenceItem'),
 'institutionalEpistemicChallengeAssessmentSource': ('InstitutionalEpistemicChallengeAssessment', 'SourceVersion'),
 'institutionalEpistemicChallengeAssessmentTarget': ('InstitutionalEpistemicChallengeAssessment', 'EvidenceAssessment'),
 'institutionalGeneralisationComparisonAlternative': ('InstitutionalGeneralisationComparison', 'Proposition'),
 'institutionalGeneralisationComparisonAnalogy': ('InstitutionalGeneralisationComparison',
                           'InstitutionalHistoricalAnalogyAssessment'),
 'institutionalGeneralisationComparisonCandidate': ('InstitutionalGeneralisationComparison',
                             'InstitutionalCrossContextTransferAssessment'),
 'institutionalGeneralisationComparisonContext': ('InstitutionalGeneralisationComparison', 'Context'),
 'institutionalGeneralisationComparisonEvidence': ('InstitutionalGeneralisationComparison', 'EvidenceItem'),
 'institutionalGeneralisationComparisonReview': ('InstitutionalGeneralisationComparison', 'EpistemicEvaluationContext'),
 'institutionalNovelEvidenceIntegrationAssessmentDefeater': ('InstitutionalNovelEvidenceIntegrationAssessment', 'DefeaterAssessment'),
 'institutionalNovelEvidenceIntegrationAssessmentDependence': ('InstitutionalNovelEvidenceIntegrationAssessment', 'EvidenceDependenceRecord'),
 'institutionalNovelEvidenceIntegrationAssessmentNewItem': ('InstitutionalNovelEvidenceIntegrationAssessment', 'EvidenceItem'),
 'institutionalNovelEvidenceIntegrationAssessmentNewSource': ('InstitutionalNovelEvidenceIntegrationAssessment', 'SourceVersion'),
 'institutionalNovelEvidenceIntegrationAssessmentPriorSynthesis': ('InstitutionalNovelEvidenceIntegrationAssessment',
                                'HistoricalEvidenceSynthesis'),
 'institutionalNovelEvidenceIntegrationAssessmentRevisionClaim': ('InstitutionalNovelEvidenceIntegrationAssessment', 'Proposition'),
 'institutionalNovelMechanismAccountContext': ('InstitutionalNovelMechanismAccount', 'Context'),
 'institutionalNovelMechanismAccountEvidence': ('InstitutionalNovelMechanismAccount', 'EvidenceItem'),
 'institutionalNovelMechanismAccountModel': ('InstitutionalNovelMechanismAccount', 'ModelSpecification'),
 'institutionalNovelMechanismAccountSource': ('InstitutionalNovelMechanismAccount', 'SourceVersion'),
 'institutionalNovelMechanismAccountSpecification': ('InstitutionalNovelMechanismAccount', 'EconomicMechanismRecord'),
 'institutionalNovelMechanismAccountTheory': ('InstitutionalNovelMechanismAccount', 'Proposition'),
 'institutionalConditionalReasoningAccountComposition': ('InstitutionalConditionalReasoningAccount', 'ScopedMechanismComposition'),
 'institutionalConditionalReasoningAccountConclusion': ('InstitutionalConditionalReasoningAccount', 'Proposition'),
 'institutionalConditionalReasoningAccountContext': ('InstitutionalConditionalReasoningAccount', 'Context'),
 'institutionalConditionalReasoningAccountPremise': ('InstitutionalConditionalReasoningAccount', 'Proposition'),
 'institutionalConditionalReasoningAccountSource': ('InstitutionalConditionalReasoningAccount', 'SourceVersion'),
 'institutionalConditionalReasoningAccountStep': ('InstitutionalConditionalReasoningAccount', 'ConditionalCompositionStep'),
 'institutionalCrossContextTransferAssessmentChallenge': ('InstitutionalCrossContextTransferAssessment', 'DefeaterAssessment'),
 'institutionalCrossContextTransferAssessmentMechanism': ('InstitutionalCrossContextTransferAssessment',
                           'InstitutionalNovelMechanismAccount'),
 'institutionalCrossContextTransferAssessmentOrigin': ('InstitutionalCrossContextTransferAssessment', 'Context'),
 'institutionalCrossContextTransferAssessmentPremise': ('InstitutionalCrossContextTransferAssessment', 'Proposition'),
 'institutionalCrossContextTransferAssessmentReview': ('InstitutionalCrossContextTransferAssessment', 'ScopedGeneralisationAssessment'),
 'institutionalCrossContextTransferAssessmentTarget': ('InstitutionalCrossContextTransferAssessment', 'Context')}

@pytest.fixture(scope='module')
def graph(): return Graph().parse(F,format='turtle')

def test_ieh9_ontology_identity_version_and_exact_imports(graph):
    assert (I,RDF.type,OWL.Ontology) in graph
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in graph
    assert set(graph.objects(I,OWL.imports))==IMPORTS

def test_ieh9_signature_is_incremental_and_non_overlapping(graph):
    assert set(graph.subjects(RDF.type,OWL.Class))=={E[n] for n in CLASSES}
    assert set(graph.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in PROPERTIES}
    assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))
    files=sorted(F.parent.glob('institutional-economic-history-*.ttl'))
    assert len(files)>=9  # the IEH9 baseline remains present; later integration modules are permitted
    for path in files:
        if path==F: continue
        old=Graph().parse(path,format='turtle')
        for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(graph.subjects(RDF.type,typ)).isdisjoint(set(old.subjects(RDF.type,typ)))

@pytest.mark.parametrize('name,parent',sorted(CLASSES.items()))
def test_ieh9_class_is_documented_and_has_canonical_parent(graph,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in graph
    assert list(graph.objects(E[name],RDFS.comment))
    assert list(graph.objects(E[name],RDFS.label))

@pytest.mark.parametrize('name,signature',sorted(PROPERTIES.items()))
def test_ieh9_property_semantic_signature(graph,name,signature):
    d,r=signature
    assert set(graph.objects(E[name],RDFS.domain))=={E[d]}
    assert set(graph.objects(E[name],RDFS.range))=={E[r]}
    assert list(graph.objects(E[name],RDFS.comment))
    assert list(graph.objects(E[name],RDFS.label))

@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_ieh9_no_silent_inference_chain_or_universal_relation(graph,name):
    for pred in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,RDFS.subPropertyOf):
        assert not list(graph.objects(E[name],pred))
    for kind in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.SymmetricProperty):
        assert (E[name],RDF.type,kind) not in graph

@pytest.mark.parametrize('pred',(OWL.equivalentClass,OWL.disjointWith,OWL.oneOf,OWL.unionOf,OWL.intersectionOf,OWL.complementOf,OWL.hasKey,OWL.sameAs,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality))
def test_ieh9_no_forced_truth_identity_or_closed_world(graph,pred):
    assert not list(graph.triples((None,pred,None)))

def test_ieh9_provenance_standards_are_references_not_imported_theorems(graph):
    refs={str(x) for x in graph.objects(I,RDFS.seeAlso)}
    assert any('prov-o' in r for r in refs)
    assert any('/shacl/' in r for r in refs)
    assert any('RiC-O_1-1' in r for r in refs)
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))

@pytest.mark.parametrize('setting',(
    'medieval-merchant-trust','unseen-ai-treasury','autonomous-contract-network',
    'novel-central-bank-arrangement','unrecorded-historical-coalition',
    'synthetic-economic-history','future-public-private-mechanism',
    'cross-cultural-property-right','hypothetical-financial-exchange',
    'transnational-distributed-institution','new-scientific-claim',
    'disputed-archival-finding','counterfactual-reform'))
def test_ieh9_unseen_mechanisms_and_competing_explanations(setting):
    n=Namespace('urn:effo:ieh9:'+setting+':'); data=Graph()
    data.add((n.mechanism,RDF.type,E.InstitutionalNovelMechanismAccount))
    data.add((n.review,RDF.type,E.InstitutionalCrossContextTransferAssessment))
    data.add((n.comparison,RDF.type,E.InstitutionalGeneralisationComparison))
    data.add((n.alignment,RDF.type,E.InstitutionalKnowledgeGraphAlignmentAssessment))
    for p,v in ((E.institutionalCrossContextTransferAssessmentOrigin,n.historicalContext),(E.institutionalCrossContextTransferAssessmentTarget,n.novelContext),
                (E.institutionalCrossContextTransferAssessmentMechanism,n.mechanism),(E.institutionalCrossContextTransferAssessmentPremise,n.assumption)):
        data.add((n.review,p,v))
    for p,v in ((E.institutionalGeneralisationComparisonCandidate,n.review),(E.institutionalGeneralisationComparisonAlternative,n.alternative1),
                (E.institutionalGeneralisationComparisonAlternative,n.alternative2)):
        data.add((n.comparison,p,v))
    data.add((n.alignment,E.institutionalKnowledgeGraphAlignmentAssessmentCandidate,n.unknownReferent))
    assert len(set(data.objects(n.comparison,E.institutionalGeneralisationComparisonAlternative)))==2
    assert n.historicalContext!=n.novelContext
    assert not list(data.triples((None,OWL.sameAs,None)))
    for asserted in (E.Event,E.RealisedOutcomeRecord,E.EconomicAgent,E.LegalEnforceabilityAssessment):
        assert not list(data.subjects(RDF.type,asserted))

def _rdfs_closure(graph):
    result=Graph();result+=graph
    for _ in range(6):
        add=set()
        for s,p,o in list(result):
            for d in result.objects(p,RDFS.domain): add.add((s,RDF.type,d))
            for r in result.objects(p,RDFS.range): add.add((o,RDF.type,r))
            if p==RDF.type:
                for parent in result.objects(o,RDFS.subClassOf):add.add((s,RDF.type,parent))
        fresh=add-set(result)
        if not fresh:break
        for tr in fresh:result.add(tr)
    return result

def test_ieh9_positive_rdfs_inference_without_empirical_entailment(graph):
    n=Namespace('urn:effo:ieh9:inference:')
    data=Graph();data+=graph
    data.add((n.transfer,E.institutionalCrossContextTransferAssessmentMechanism,n.unfamiliarMechanism))
    data.add((n.transfer,E.institutionalCrossContextTransferAssessmentChallenge,n.defeater))
    data.add((n.reasoning,E.institutionalConditionalReasoningAccountConclusion,n.candidateConclusion))
    result=_rdfs_closure(data)
    assert (n.transfer,RDF.type,E.InstitutionalCrossContextTransferAssessment) in result
    assert (n.transfer,RDF.type,E.EvidenceAssessment) in result
    assert (n.unfamiliarMechanism,RDF.type,E.InstitutionalNovelMechanismAccount) in result
    assert (n.candidateConclusion,RDF.type,E.Proposition) in result
    assert (n.defeater,RDF.type,E.DefeaterAssessment) in result
    assert (n.candidateConclusion,RDF.type,E.Event) not in result
    assert (n.candidateConclusion,RDF.type,E.RealisedOutcomeRecord) not in result

def test_ieh9_conditional_composition_remains_hypothetical():
    n=Namespace('urn:effo:ieh9:composition:');d=Graph()
    d.add((n.account,E.institutionalConditionalReasoningAccountComposition,n.rr4))
    d.add((n.account,E.institutionalConditionalReasoningAccountPremise,n.p1))
    d.add((n.account,E.institutionalConditionalReasoningAccountConclusion,n.p2))
    d.add((n.account,E.institutionalConditionalReasoningAccountConclusion,n.p3))
    assert len(set(d.objects(n.account,E.institutionalConditionalReasoningAccountConclusion)))==2
    assert not list(d.triples((n.p2,RDF.type,E.Event)))
    assert not list(d.triples((None,OWL.sameAs,None)))

def test_ieh9_new_evidence_does_not_automatically_replace_prior_knowledge():
    n=Namespace('urn:effo:ieh9:revision:');d=Graph()
    d.add((n.appraisal,E.institutionalNovelEvidenceIntegrationAssessmentPriorSynthesis,n.oldStudy))
    d.add((n.appraisal,E.institutionalNovelEvidenceIntegrationAssessmentNewItem,n.newFinding))
    d.add((n.appraisal,E.institutionalNovelEvidenceIntegrationAssessmentRevisionClaim,n.challenge))
    assert not list(d.triples((n.oldStudy,OWL.deprecated,None)))
    assert not list(d.triples((n.challenge,RDF.type,E.Event)))

def test_ieh9_alignment_does_not_collapse_source_and_referent():
    n=Namespace('urn:effo:ieh9:alignment:');d=Graph()
    d.add((n.review,E.institutionalKnowledgeGraphAlignmentAssessmentExpression,n.document))
    d.add((n.review,E.institutionalKnowledgeGraphAlignmentAssessmentCandidate,n.possibleEntity))
    assert n.document!=n.possibleEntity
    assert (n.document,OWL.sameAs,n.possibleEntity) not in d
    assert (n.possibleEntity,RDF.type,E.Occurrence) not in d

def test_ieh9_complete_repository_import_closure_and_class_declarations():
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    assert len(closure)>=9
    combined=Graph()
    for item in closure:combined.parse(ROOT/item['path'],format='turtle')
    assert set(combined.objects(I,OWL.imports))==IMPORTS
    required=set(CLASSES.values())|{x for pair in PROPERTIES.values() for x in pair}
    declared=set(combined.subjects(RDF.type,OWL.Class))
    assert {E[x] for x in required}<=declared
