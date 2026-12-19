"""BE8 domain acceptance: OWL vocabulary, imports, epistemic safety and novel cases.

The local entailment checker deliberately implements ONLY the BE7 OWL property-chain
instance rule. It is not a replacement for a complete OWL 2 DL reasoner.
"""
from pathlib import Path
from collections import Counter
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, BNode
import pytest

E = Namespace("https://w3id.org/effo/")
ONT = "https://w3id.org/effo/ontology/domains/"
MODULES = [
    "behavioural-economics-foundations",
    "behavioural-economics-choice",
    "behavioural-economics-cognition-beliefs",
    "behavioural-economics-time-learning",
    "behavioural-economics-social-strategic",
    "behavioural-economics-finance-policy",
    "behavioural-economics-epistemic-generalisation",
    "behavioural-economics",
]
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "ontology/domains/behavioural-economics"
FILES = [DIR / f"{name}.ttl" for name in MODULES]
EXPECTED_CLASSES = [3, 8, 8, 10, 10, 11, 3, 0]
EXPECTED_PROPS = [6, 19, 23, 34, 32, 38, 19, 0]

@pytest.fixture(scope="module")
def modules():
    graphs=[]
    for file in FILES:
        assert file.is_file(), f"Missing BE module: {file}"
        graphs.append(Graph().parse(str(file), format="turtle"))
    return graphs

@pytest.fixture(scope="module")
def union(modules):
    out=Graph()
    for g in modules:
        out += g
    return out

@pytest.mark.parametrize("index", range(8))
def test_namespace_and_ontology_identity(modules,index):
    g=modules[index]
    o=URIRef(ONT+MODULES[index])
    assert (o,RDF.type,OWL.Ontology) in g
    assert len(list(g.objects(o,OWL.versionIRI)))==1
    assert len(list(g.objects(o,RDFS.comment)))>=1

@pytest.mark.parametrize("index", range(8))
def test_ontology_term_counts(modules,index):
    g=modules[index]
    assert len(set(g.subjects(RDF.type,OWL.Class)))==EXPECTED_CLASSES[index]
    assert len(set(g.subjects(RDF.type,OWL.ObjectProperty)))==EXPECTED_PROPS[index]
    assert not set(g.subjects(RDF.type,OWL.DatatypeProperty))

@pytest.mark.parametrize("index",range(1,8))
def test_import_chain_reaches_previous_module(modules,index):
    g=modules[index]
    uri=URIRef(ONT+MODULES[index]); previous=URIRef(ONT+MODULES[index-1])
    assert (uri,OWL.imports,previous) in g

@pytest.mark.parametrize("index",range(7))
def test_classes_and_properties_are_described(modules,index):
    g=modules[index]
    for t in (OWL.Class,OWL.ObjectProperty):
        for s in set(g.subjects(RDF.type,t)):
            assert list(g.objects(s,RDFS.comment)), f"Missing definition: {s}"
            assert list(g.objects(s,RDFS.label)), f"Missing label: {s}"

@pytest.mark.parametrize("index",range(7))
def test_properties_have_explicit_domain_and_range(modules,index):
    g=modules[index]
    for s in set(g.subjects(RDF.type,OWL.ObjectProperty)):
        assert len(list(g.objects(s,RDFS.domain)))==1, s
        assert len(list(g.objects(s,RDFS.range)))==1, s


def test_no_duplicate_defined_classes_or_properties(modules):
    for kind in [OWL.Class,OWL.ObjectProperty]:
        names=[str(s) for g in modules for s in set(g.subjects(RDF.type,kind))]
        assert len(names)==len(set(names)), Counter(names)


def test_no_cross_kind_punning_between_classes_and_properties(union):
    assert set(union.subjects(RDF.type,OWL.Class)).isdisjoint(
        set(union.subjects(RDF.type,OWL.ObjectProperty))
    )


def test_owl_chain_is_explicit_and_well_formed(union):
    chain=union.value(E.caseCandidateEvidence, OWL.propertyChainAxiom)
    assert chain is not None
    assert list(union.items(chain))==[E.caseCandidateAccount,E.mechanismEvidence]
    assert (E.caseCandidateEvidence,RDF.type,OWL.ObjectProperty) in union


def derive_case_evidence(data):
    """Minimal extensional evaluation of the one BE7 property chain; no CWA."""
    return {(case,E.caseCandidateEvidence,evidence)
            for case,_,candidate in data.triples((None,E.caseCandidateAccount,None))
            for _,_,evidence in data.triples((candidate,E.mechanismEvidence,None))}

@pytest.mark.parametrize("unknown_name",[
    "unfamiliar-liquidity-reaction", "new-cross-cultural-reciprocity",
    "novel-institutional-commitment", "unexpected-household-saving-pattern",
    "uncatalogued-agent-planning", "unknown-scientific-theory",
])
def test_unseen_cases_can_reuse_generic_evidence_chain(unknown_name):
    v=Namespace("urn:effo:be8:"+unknown_name+":")
    data=Graph()
    data.add((v.case,E.caseCandidateAccount,v.new_hypothesis))
    data.add((v.new_hypothesis,E.mechanismEvidence,v.report))
    data.add((v.other,E.caseCandidateAccount,v.competing_hypothesis))
    data.add((v.competing_hypothesis,E.mechanismEvidence,v.other_report))
    got=derive_case_evidence(data)
    assert (v.case,E.caseCandidateEvidence,v.report) in got
    assert (v.other,E.caseCandidateEvidence,v.other_report) in got
    assert (v.case,E.caseCandidateEvidence,v.other_report) not in got
    assert not any(p in (E.knownToBeTrue,E.causes,E.isIrrational,E.isCompliant)
                   for _,p,_ in got)


def test_no_inference_without_explicit_candidate_evidence():
    v=Namespace("urn:effo:be8:absent:"); data=Graph()
    data.add((v.case,E.caseCandidateAccount,v.candidate))
    data.add((v.other_cause,E.mechanismEvidence,v.unrelated_evidence))
    assert not derive_case_evidence(data)


def test_evidence_association_does_not_assert_support_or_truth():
    v=Namespace("urn:effo:be8:epistemic:"); data=Graph()
    data.add((v.case,E.caseCandidateAccount,v.candidate))
    data.add((v.candidate,E.mechanismEvidence,v.report))
    closure=derive_case_evidence(data)
    assert (v.case,E.caseCandidateEvidence,v.report) in closure
    assert (v.candidate,E.isConfirmed,v.report) not in closure
    assert (v.case,E.hasProvedExplanation,v.candidate) not in closure


def test_competing_explanations_can_share_observation():
    v=Namespace("urn:effo:be8:competition:"); data=Graph()
    for c,e in [(v.model_a,v.evidence_a),(v.model_b,v.evidence_b)]:
        data.add((v.case,E.caseCandidateAccount,c))
        data.add((c,E.mechanismEvidence,e))
    got=derive_case_evidence(data)
    assert {o for s,p,o in got if s==v.case}=={v.evidence_a,v.evidence_b}


def test_transfer_premise_is_not_equated_with_empirical_success():
    v=Namespace("urn:effo:be8:transfer:"); data=Graph()
    data.add((v.transfer,RDF.type,E.ContextTransferAssessment))
    data.add((v.transfer,E.transferBridgePremise,v.hypothesis))
    data.add((v.transfer,E.transferSourceContext,v.source))
    data.add((v.transfer,E.transferTargetContext,v.target))
    assert not list(data.triples((v.transfer,E.transferSucceeded,None)))
    assert not list(data.triples((v.hypothesis,RDF.type,E.EstablishedTruth)))


def test_regulatory_applicability_is_not_compliance_finding():
    v=Namespace("urn:effo:be8:regulatory:"); data=Graph()
    data.add((v.review,RDF.type,E.RegulatoryApplicabilityAssessment))
    assert not list(data.triples((v.review,E.isNonCompliant,None)))


def test_no_blanket_irrationality_or_normative_subclass_axioms(union):
    dangerous={E.IrrationalAgent,E.Knowledge,E.EstablishedCausalEffect,
               E.RegulatoryNonCompliance,E.WelfareImprovement}
    for c in set(union.subjects(RDF.type,OWL.Class)):
        assert not any((c,RDFS.subClassOf,x) in union for x in dangerous)


def test_no_global_disjointness_between_theories_and_observations(union):
    # Valid local distinctions remain, but multiple model accounts must coexist.
    for c in (E.BehaviouralChoiceTheorySpecification,E.SocialPreferenceAccount,
              E.LearningProcessSpecification,E.BehaviouralMarketMechanismAccount):
        assert (c,OWL.disjointWith,E.BehaviouralInquiryCase) not in union


def test_domain_ontology_has_no_new_domain_classes_or_properties(modules):
    entry=modules[-1]
    assert not list(entry.subjects(RDF.type,OWL.Class))
    assert not list(entry.subjects(RDF.type,OWL.ObjectProperty))
    assert (URIRef(ONT+'behavioural-economics'),OWL.imports,
            URIRef(ONT+'behavioural-economics-epistemic-generalisation')) in entry
