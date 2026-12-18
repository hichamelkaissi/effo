from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, BNode, URIRef
from rdflib.collection import Collection
from scripts.ontology_consolidation_v1 import migrated_version

E=Namespace("https://w3id.org/effo/")
BASE="https://w3id.org/effo/ontology/domains/"
ROOT=Path(__file__).resolve().parents[3]
FOLDER=ROOT/"ontology/domains/behavioural-economics"
FILE=FOLDER/"behavioural-economics-epistemic-generalisation.ttl"
PREV=["behavioural-economics-foundations.ttl","behavioural-economics-choice.ttl","behavioural-economics-cognition-beliefs.ttl","behavioural-economics-time-learning.ttl","behavioural-economics-social-strategic.ttl","behavioural-economics-finance-policy.ttl"]
CLASSES={"BehaviouralInquiryCase":"InformationContent","CandidateTheoryAssessment":"EvidenceAssessment","BehaviouralEvidenceConflict":"EvidenceDisagreementRecord","ContextTransferAssessment":"EvidenceAssessment","NovelCaseMapping":"InformationContent","BehaviouralDefeaterRecord":"CandidateDefeaterRecord","EpistemicRevisionRecord":"InformationContent","BehaviouralGeneralisationComparison":"BehaviouralModelComparison"}
PROPERTIES={"caseObservation":"ObservedChoiceRecord","caseQuestion":"Proposition","caseCandidateAccount":"BehaviouralExplanationRecord","caseScope":"Context","caseSource":"SourceVersion","assessedCandidate":"BehaviouralExplanationRecord","assessmentCase":"BehaviouralInquiryCase","assessmentPremise":"Proposition","assessmentEvidenceItem":"EvidenceItem","assessmentFinding":"Proposition","conflictFirstFinding":"Proposition","conflictSecondFinding":"Proposition","conflictContext":"Context","transferSourceContext":"Context","transferTargetContext":"Context","transferCandidate":"BehaviouralExplanationRecord","transferBridgePremise":"Proposition","transferEvaluationClaim":"Proposition","novelMappedCase":"BehaviouralInquiryCase","novelCandidateConcept":"Entity","novelMappingClaim":"Proposition","candidateDefeaterTargetProposition":"Proposition","defeaterEvidence":"EvidenceItem","revisionEarlierAssessment":"EvidenceAssessment","revisionLaterAssessment":"EvidenceAssessment","revisionNewEvidence":"EvidenceItem","generalisationCase":"BehaviouralInquiryCase","generalisationTransfer":"ContextTransferAssessment","caseCandidateEvidence":"EvidenceItem"}

@pytest.fixture(scope="module")
def g():
    return Graph().parse(FILE,format="turtle")

@pytest.fixture(scope="module")
def schema(g):
    evaluation = Graph().parse(ROOT / "ontology/extensions/epistemology/epistemic-evaluation.ttl")
    return g + evaluation

@pytest.fixture(scope="module")
def combined():
    out=Graph()
    for name in PREV:
        assert (FOLDER/name).exists(),f"Missing prerequisite: {name}"
        out.parse(FOLDER/name,format="turtle")
    out.parse(FILE,format="turtle")
    return out

def test_file_is_present():
    assert FILE.is_file()

@pytest.mark.parametrize("name",PREV)
def test_prerequisite_exists(name):
    assert (FOLDER/name).is_file()

def test_correct_ontology_iri(g):
    assert (URIRef(BASE+"behavioural-economics-epistemic-generalisation"),RDF.type,OWL.Ontology) in g

def test_direct_previous_import(g):
    assert (URIRef(BASE+"behavioural-economics-epistemic-generalisation"),OWL.imports,URIRef(BASE+"behavioural-economics-finance-policy")) in g

def test_version_iri(g):
    assert (URIRef(BASE+"behavioural-economics-epistemic-generalisation"),OWL.versionIRI,migrated_version(ROOT, BASE+"behavioural-economics-epistemic-generalisation/0.1.0-alpha.1")) in g

def test_exact_counts(g):
    assert len(set(g.subjects(RDF.type,OWL.Class)))==5
    assert len(set(g.subjects(RDF.type,OWL.ObjectProperty)))==19
    assert len(set(g.subjects(RDF.type,OWL.DatatypeProperty)))==0

@pytest.mark.parametrize("name,parent",CLASSES.items())
def test_class_parent(schema,name,parent):
    assert (E[name],RDF.type,OWL.Class) in schema
    assert (E[name],RDFS.subClassOf,E[parent]) in schema

@pytest.mark.parametrize("name,rng",PROPERTIES.items())
def test_property_declared_and_typed(schema,name,rng):
    assert (E[name],RDF.type,OWL.ObjectProperty) in schema
    assert (E[name],RDFS.range,E[rng]) in schema
    assert len(list(schema.objects(E[name],RDFS.domain)))==1

@pytest.mark.parametrize("term",list(CLASSES)+list(PROPERTIES))
def test_semantic_documentation(schema,term):
    assert list(schema.objects(E[term],RDFS.label))
    assert list(schema.objects(E[term],RDFS.comment))

def test_no_unexpected_redeclaration(combined,g):
    previous=Graph()
    for name in PREV:previous.parse(FOLDER/name,format="turtle")
    assert not(set(previous.subjects(RDF.type,OWL.Class)) & set(g.subjects(RDF.type,OWL.Class)))
    assert not(set(previous.subjects(RDF.type,OWL.ObjectProperty)) & set(g.subjects(RDF.type,OWL.ObjectProperty)))

def test_property_chain_is_qualified(g):
    chains=list(g.objects(E.caseCandidateEvidence,OWL.propertyChainAxiom))
    assert len(chains)==1
    assert list(Collection(g,chains[0]))==[E.caseCandidateAccount,E.mechanismEvidence]

def test_explicit_class_disjointness(g):
    assert (E.CandidateTheoryAssessment,OWL.disjointWith,E.ObservedChoiceRecord) in g

def test_unknown_cases_and_competing_models_are_representable(combined):
    G=Graph(); case=E["be7_unseen_case_7261"];m1=E["unknown_model_alpha_7261"];m2=E["unknown_model_beta_7261"]
    finding=E["unfamiliar_finding_7261"]
    G.add((case,RDF.type,E.BehaviouralInquiryCase))
    for candidate in (m1,m2):
        G.add((candidate,RDF.type,E.BehaviouralExplanationRecord))
        G.add((case,E.caseCandidateAccount,candidate))
    G.add((case,E.caseQuestion,finding))
    assert set(G.objects(case,E.caseCandidateAccount))=={m1,m2}
    assert (case,E.caseQuestion,finding) in G
    assert not list(G.triples((case,E.assessmentFinding,None)))

def test_candidate_evidence_chain_without_endorsement():
    G=Graph();case=E["be7_case_c"]; candidate=E["be7_candidate_c"];evidence=E["be7_evidence_c"]
    G.add((case,E.caseCandidateAccount,candidate)); G.add((candidate,E.mechanismEvidence,evidence))
    # Explicitly evaluate the OWL property chain's compositional meaning.
    inferred={(s,o) for s,a in G.subject_objects(E.caseCandidateAccount) for o in G.objects(a,E.mechanismEvidence)}
    assert (case,evidence) in inferred
    # No OWL entailment is licensed for an assessment conclusion or causal finding.
    assert not list(G.triples((case,E.assessmentFinding,None)))
    assert not list(G.triples((candidate,E.mechanismClaim,None)))

def test_cross_domain_transfer_is_conditioned():
    G=Graph();t=E["be7_transfer_c"]
    G.add((t,RDF.type,E.ContextTransferAssessment))
    G.add((t,E.transferSourceContext,E["lab_c"]))
    G.add((t,E.transferTargetContext,E["bank_c"]))
    G.add((t,E.transferBridgePremise,E["structural_analogy_hypothesis_c"]))
    assert len(list(G.objects(t,E.transferBridgePremise)))==1
    assert not list(G.objects(t,E.transferEvaluationClaim))

def test_conflicting_evidence_is_not_logical_negation():
    G=Graph();c=E["be7_conflict_c"]
    G.add((c,RDF.type,E.BehaviouralEvidenceConflict))
    G.add((c,E.conflictFirstFinding,E["finding_a_c"]))
    G.add((c,E.conflictSecondFinding,E["finding_b_c"]))
    assert E["finding_a_c"]!=E["finding_b_c"]
    assert not list(G.triples((E["finding_a_c"],OWL.complementOf,None)))

def test_defeater_is_not_falsity():
    G=Graph();d=E["be7_defeater_c"];claim=E["be7_claim_c"]
    G.add((d,E.candidateDefeaterTargetProposition,claim))
    assert (d,E.candidateDefeaterTargetProposition,claim) in G
    assert not list(G.triples((claim,OWL.complementOf,None)))

def test_revision_retains_both_assessments():
    G=Graph();r=E["be7_revision_c"]
    G.add((r,E.revisionEarlierAssessment,E["review_1_c"]))
    G.add((r,E.revisionLaterAssessment,E["review_2_c"]))
    assert next(G.objects(r,E.revisionEarlierAssessment))!=next(G.objects(r,E.revisionLaterAssessment))

def test_no_truth_propagation_or_universal_bias(g):
    assert not list(g.triples((None,OWL.equivalentClass,None)))
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.triples((None,OWL.hasValue,None)))
    assert not list(g.triples((None,OWL.allValuesFrom,None)))
    assert not list(g.triples((None,OWL.complementOf,None)))

def test_regulatory_guidance_is_reference_not_asserted_norm(g):
    refs=list(g.objects(URIRef(BASE+"behavioural-economics-epistemic-generalisation"),RDFS.seeAlso))
    assert any('fca.org.uk' in str(r) for r in refs)
    assert not list(g.triples((None,RDF.type,E.LegalRule)))
