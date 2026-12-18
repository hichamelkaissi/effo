"""IO7: epistemic qualification and unseen industrial contexts, never truth promotion."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from collections import defaultdict
import re
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, Literal, BNode
from rdflib.collection import Collection

E=Namespace('https://w3id.org/effo/')
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/industrial-organisation/industrial-organisation-epistemic-generalisation.ttl'
PREVIOUS=ROOT/'ontology/domains/industrial-organisation/industrial-organisation-competition-policy.ttl'
DIRECTORY=MODULE.parent

CLASSES=('IndustrialHypothesisAssessment','IndustrialEvidenceDisagreement','IndustrialTransferAssessment',
 'IndustrialDefeaterAccount','IndustrialNovelCaseMapping','IndustrialEpistemicRevision','IndustrialInferenceCandidate')
PROPERTIES=('industrialOrganisationInquiryAssessment','industrialHypothesisAssessmentAssessedAccount','industrialHypothesisAssessmentModel','industrialHypothesisAssessmentClaim',
 'industrialHypothesisAssessmentEvidence','industrialHypothesisAssessmentContext','industrialHypothesisAssessmentSource','industrialHypothesisAssessmentDefeater',
 'industrialHypothesisAssessmentAlternative','industrialOrganisationInquiryReferencedEvidence','industrialEvidenceDisagreementAssessment',
 'industrialEvidenceDisagreementEvidence','industrialEvidenceDisagreementClaim','industrialTransferAssessmentAccount',
 'industrialTransferAssessmentCandidateClaim','industrialTransferAssessmentDefeater','industrialDefeaterAccountDefeatsClaim',
 'industrialDefeaterAccountEvidence','industrialNovelCaseMappingInquiry','industrialNovelCaseMappingTargetAccount','industrialNovelCaseMappingClaim',
 'industrialEpistemicRevisionPrevious','industrialEpistemicRevisionUpdated','industrialEpistemicRevisionSource',
 'industrialInferenceCandidateAssessment','industrialInferenceCandidateContent')

@pytest.fixture(scope='module')
def schema():
 return Graph().parse(MODULE,format='turtle')

@pytest.fixture(scope='module')
def composite():
 g=Graph()
 for f in sorted(DIRECTORY.glob('industrial-organisation-*.ttl')):g.parse(f,format='turtle')
 return g

@pytest.mark.parametrize('name', CLASSES)
def test_class_complete(schema,name):
 u=E[name]
 assert (u,RDF.type,OWL.Class) in schema
 assert len(set(schema.objects(u,RDFS.subClassOf)))==1
 assert list(schema.objects(u,RDFS.label))
 assert list(schema.objects(u,RDFS.comment))

@pytest.mark.parametrize('name',PROPERTIES)
def test_property_complete(schema,name):
 u=E[name]
 assert (u,RDF.type,OWL.ObjectProperty) in schema
 assert len(set(schema.objects(u,RDFS.domain)))==1
 assert len(set(schema.objects(u,RDFS.range)))==1
 assert list(schema.objects(u,RDFS.label))
 assert list(schema.objects(u,RDFS.comment))

def test_exact_io7_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E[c] for c in CLASSES}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPERTIES}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_single_import_and_version(schema):
 base=URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-epistemic-generalisation')
 assert (base,RDF.type,OWL.Ontology) in schema
 assert set(schema.objects(base,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-competition-policy')}
 assert PREVIOUS.exists()
 assert (base,OWL.versionIRI,migrated_version(ROOT, str(base)+'/0.1.0-alpha.2')) in schema

def test_all_io1_to_io7_imports_form_one_chain(composite):
 expected=['foundations','market-structure','pricing-demand','dynamics',
           'vertical-platforms','competition-policy','epistemic-generalisation']
 # Titles are local names, and each ontology imports exactly the previous module.
 for i,suffix in enumerate(expected):
  iri=URIRef(f'https://w3id.org/effo/ontology/domains/industrial-organisation-{suffix}')
  got=list(composite.objects(iri,OWL.imports))
  assert len(got)==1
  assert got==[URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-'+expected[i-1]) if i else URIRef('https://w3id.org/effo/ontology/domains/game-theory')]

def test_no_duplicate_vocabulary_declarations(composite):
 counts=defaultdict(int)
 for filename in DIRECTORY.glob('*.ttl'):
  g=Graph().parse(filename,format='turtle')
  for t in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
   for s in g.subjects(RDF.type,t):counts[s]+=1
 assert all(v==1 for v in counts.values()),[(str(k),v) for k,v in counts.items() if v>1]

def test_transfer_roles_reuse_the_shared_domains(schema):
    evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    for name, range_name in (('transferSourceContext', 'Context'), ('transferTargetContext', 'Context'),
                             ('transferBridgePremise', 'Proposition')):
        assert (E[name], RDF.type, OWL.ObjectProperty) not in schema
        assert (E[name], RDFS.domain, E.ContextTransferAssessment) in evaluation
        assert (E[name], RDFS.range, E[range_name]) in evaluation
    assert (E.IndustrialTransferAssessment, RDFS.subClassOf, E.ContextTransferAssessment) in schema


def test_no_closed_world_or_premature_identity(schema):
 for predicate in (OWL.equivalentClass,OWL.disjointWith,OWL.sameAs,OWL.differentFrom,OWL.hasKey,
                   OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.cardinality,
                   OWL.minCardinality,OWL.maxCardinality):
  assert not list(schema.triples((None,predicate,None))),predicate
 for typ in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty):
  assert not list(schema.subjects(RDF.type,typ))
 assert (E.IndustrialHypothesisAssessment,RDFS.subClassOf,E.EvidenceAssessment) in schema
 assert not list(schema.triples((None,OWL.equivalentProperty,None)))

def test_property_chain_only_traces_evidence(schema):
 chain=list(schema.objects(E.industrialOrganisationInquiryReferencedEvidence,OWL.propertyChainAxiom))
 assert len(chain)==1
 assert list(Collection(schema,chain[0]))==[E.industrialOrganisationInquiryAssessment,E.industrialHypothesisAssessmentEvidence]
 assert not list(schema.triples((None,OWL.propertyChainAxiom,None))) or len(list(schema.triples((None,OWL.propertyChainAxiom,None))))==1

def _direct_chain_closure(data, schema):
 """Independently exercise the one declared OWL property-chain composition only.
 This is NOT an OWL DL reasoner or an assertion of proof of other consequences.
 """
 chains=list(schema.objects(E.industrialOrganisationInquiryReferencedEvidence,OWL.propertyChainAxiom))
 assert len(chains)==1
 p,q=list(Collection(schema,chains[0])); results=set()
 for a,_,b in data.triples((None,p,None)):
  for c in data.objects(b,q):results.add((a,E.industrialOrganisationInquiryReferencedEvidence,c))
 return results

def test_property_chain_positive_and_negative_cases(schema):
 n=Namespace('https://example.org/novel-io7/')
 g=Graph()
 g.add((n.caseA,E.industrialOrganisationInquiryAssessment,n.a1))
 g.add((n.a1,E.industrialHypothesisAssessmentEvidence,n.marketSurvey))
 g.add((n.caseB,E.industrialOrganisationInquiryAssessment,n.a2))
 g.add((n.a2,E.industrialHypothesisAssessmentEvidence,n.investmentMemo))
 g.add((n.a1,E.industrialHypothesisAssessmentClaim,n.unprovenMarketPower))
 inferences=_direct_chain_closure(g,schema)
 assert inferences=={(n.caseA,E.industrialOrganisationInquiryReferencedEvidence,n.marketSurvey),
                     (n.caseB,E.industrialOrganisationInquiryReferencedEvidence,n.investmentMemo)}
 assert (n.caseA,E.industrialOrganisationInquiryReferencedEvidence,n.investmentMemo) not in inferences
 assert all(t[1]!=E.assessmentConclusion for t in inferences)
 assert (n.unprovenMarketPower,RDF.type,E.Proposition) not in g

def test_unseen_market_supports_rival_hypotheses_conflict_transfer_and_defeater(schema,composite):
 n=Namespace('https://example.org/io7/novel-credit-energy-market/')
 g=Graph()
 for u,c in ((n.marketInquiry,E.IndustrialOrganisationInquiry),
             (n.inferenceA,E.IndustrialHypothesisAssessment),
             (n.inferenceB,E.IndustrialHypothesisAssessment),
             (n.disagreement,E.IndustrialEvidenceDisagreement),
             (n.transfer,E.IndustrialTransferAssessment),
             (n.newMechanism,E.IndustrialNovelCaseMapping),
             (n.defeater,E.IndustrialDefeaterAccount),
             (n.revision,E.IndustrialEpistemicRevision),
             (n.candidate,E.IndustrialInferenceCandidate)):
  g.add((u,RDF.type,c))
 g.add((n.marketInquiry,E.industrialOrganisationInquiryAssessment,n.inferenceA));g.add((n.marketInquiry,E.industrialOrganisationInquiryAssessment,n.inferenceB))
 g.add((n.inferenceA,E.industrialHypothesisAssessmentAssessedAccount,n.platformSubsidyHypothesis))
 g.add((n.inferenceB,E.industrialHypothesisAssessmentAssessedAccount,n.capacityConstraintHypothesis))
 g.add((n.inferenceA,E.industrialHypothesisAssessmentEvidence,n.studyOne))
 g.add((n.inferenceB,E.industrialHypothesisAssessmentEvidence,n.studyTwo))
 g.add((n.disagreement,E.industrialEvidenceDisagreementAssessment,n.inferenceA))
 g.add((n.disagreement,E.industrialEvidenceDisagreementAssessment,n.inferenceB))
 g.add((n.transfer,E.transferSourceContext,n.consumerPaymentNetwork))
 g.add((n.transfer,E.transferTargetContext,n.energyCreditNetwork))
 g.add((n.transfer,E.industrialTransferAssessmentDefeater,n.defeater))
 g.add((n.defeater,E.industrialDefeaterAccountDefeatsClaim,n.unchangedDemandAssumption))
 g.add((n.newMechanism,E.industrialNovelCaseMappingInquiry,n.marketInquiry))
 g.add((n.newMechanism,E.industrialNovelCaseMappingTargetAccount,n.platformSubsidyHypothesis))
 g.add((n.revision,E.industrialEpistemicRevisionPrevious,n.inferenceA))
 g.add((n.revision,E.industrialEpistemicRevisionUpdated,n.inferenceB))
 g.add((n.candidate,E.industrialInferenceCandidateAssessment,n.inferenceB))
 g.add((n.candidate,E.industrialInferenceCandidateContent,n.conditionalEntryConclusion))
 inferred=_direct_chain_closure(g,schema)
 assert len(inferred)==2
 assert (n.marketInquiry,E.industrialOrganisationInquiryReferencedEvidence,n.studyOne) in inferred
 assert (n.marketInquiry,E.industrialOrganisationInquiryReferencedEvidence,n.studyTwo) in inferred
 assert set(g.objects(n.disagreement,E.industrialEvidenceDisagreementAssessment))=={n.inferenceA,n.inferenceB}
 assert set(g.objects(n.transfer,E.transferSourceContext))!={n.energyCreditNetwork}
 assert not list(g.triples((n.conditionalEntryConclusion,RDF.type,E.ScientificResult)))
 assert not list(g.triples((n.marketInquiry,E.competitionRegulatoryAssessmentConclusion,None)))
 assert not list(g.triples((n.transfer,OWL.sameAs,None)))

def test_novel_industry_no_hard_coded_market_types(schema):
 text=MODULE.read_text(encoding='utf8')
 for item in ('oligopoly','monopoly','fintech', 'electricity', 'telecommunications'):
  assert ('e:'+item) not in text
 assert 'owl:imports' in text

def test_distinct_scopes_and_competing_sources_do_not_collapse():
 n=Namespace('https://example.org/io7/uncertain-scope/')
 g=Graph()
 for x in (n.assessmentA,n.assessmentB):g.add((n.inquiry,E.industrialOrganisationInquiryAssessment,x))
 for a,source,ctx in ((n.assessmentA,n.paperA,n.regionA),(n.assessmentB,n.paperB,n.regionB)):
  g.add((a,E.industrialHypothesisAssessmentSource,source));g.add((a,E.industrialHypothesisAssessmentContext,ctx))
 assert len(set(g.objects(n.inquiry,E.industrialOrganisationInquiryAssessment)))==2
 assert len(set(g.objects(None,E.industrialHypothesisAssessmentSource)))==2
 assert len(set(g.objects(None,E.industrialHypothesisAssessmentContext)))==2
 assert not list(g.triples((None,OWL.sameAs,None)))

def test_source_and_evidence_explicit_and_regulator_citations(schema):
 base=URIRef('https://w3id.org/effo/ontology/domains/industrial-organisation-epistemic-generalisation')
 refs={str(x) for x in schema.objects(base,RDFS.seeAlso)}
 assert any('gov.uk' in x for x in refs)
 assert any('eur-lex.europa.eu' in x for x in refs)
 assert any('ftc.gov' in x for x in refs)
 assert (E.industrialHypothesisAssessmentSource,RDFS.range,E.SourceVersion) in schema
 assert (E.industrialHypothesisAssessmentEvidence,RDFS.range,E.EvidenceItem) in schema

def test_io7_schema_contains_no_unverified_example_individuals(schema):
 # A repository test must not depend on a separately delivered archive.
 assert MODULE.is_file()
 assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))
 assert not any(str(node).startswith(('https://example.org/', 'urn:io7-example:'))
                for node in schema.all_nodes() if isinstance(node, URIRef))
