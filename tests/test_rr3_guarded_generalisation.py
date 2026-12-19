"""RR3 epistemic and adversarial tests (authored synthetic, not unseen validation)."""
from pathlib import Path

import pytest
from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.rr3_guarded_generalisation import (
    E, RR3, ROOT, MODULE, PROFILE, SHAPES, REVIEW, schema_check,
    evaluate, assess, qualified_view,
)
from scripts.rr2_scoped_referents import load_input, X
from scripts.rr1_referent_acceptance import closure

R = Namespace('urn:effo:rr3:example:')
G = Namespace('urn:effo:rr3:generic:')
GF = Namespace('urn:effo:rr2:graph:')
GENERIC = Path('tests/fixtures/representation-referent/rr3_general_pattern.ttl')
GEN_REV = Path('tests/fixtures/representation-referent/rr3_general_reviews.ttl')


def inputs():
    return load_input(ROOT), Graph().parse(ROOT/REVIEW,format='turtle')


def report():
    d,g=inputs()
    return evaluate(d,g)


def case(name, output=None):
    return next(r for r in (output or report())['assessments'] if r['assessment']==str(R[name]))


def generic():
    d=load_input(ROOT)
    review=Graph().parse(ROOT/GEN_REV,format='turtle')
    pattern=Graph().parse(ROOT/GENERIC,format='turtle')
    return d,review,pattern


def test_single_optional_rr3_extension_and_exact_import():
    g=Graph().parse(ROOT/MODULE,format='turtle')
    assert not schema_check(ROOT)
    assert set(g.subjects(RDF.type,OWL.Class))=={E.ScopedGeneralisationAssessment}
    assert (E.ScopedGeneralisationAssessment,RDFS.subClassOf,E.InformationContent) in g
    assert len(set(g.subjects(RDF.type,OWL.ObjectProperty)))==12
    assert set(g.subjects(RDF.type,OWL.DatatypeProperty))=={E.scopedGeneralisationAssessmentDiagnosticStatus}
    assert len(set(g.subjects(RDF.type,OWL.NamedIndividual)))==0


def test_no_global_epistemic_or_causal_axioms():
    g=Graph().parse(ROOT/MODULE,format='turtle')
    for p in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.inverseOf,OWL.propertyChainAxiom,OWL.hasKey):
        assert not list(g.triples((None,p,None)))
    for p in (E.representationDenotes,E.relationParticipantFrom,E.relationParticipantTo):
        assert not list(g.subjects(RDFS.subPropertyOf,p))


def test_class_properties_documented_with_conservative_ranges():
    g=Graph().parse(ROOT/MODULE,format='turtle')
    for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        for term in g.subjects(RDF.type,kind):
            assert g.value(term,RDFS.label) and g.value(term,RDFS.comment)
    assert (E.scopedGeneralisationAssessmentTargetInterpretation,RDFS.range,E.ScopedReferentInterpretationRecord) in g
    assert (E.scopedGeneralisationAssessmentCandidateConclusion,RDFS.range,E.Proposition) in g


def test_rr3_aboutness_subproperty_does_not_validate_claims():
    schema=Graph().parse(ROOT/MODULE,format='turtle')
    data=Graph();data.add((R.financeToBiology,E.scopedGeneralisationAssessmentCandidateConclusion,R.targetClaimBio))
    c=closure(schema,data)
    assert (R.financeToBiology,E.representationProposition,R.targetClaimBio) in c
    assert (R.financeToBiology,RDF.type,E.ScopedGeneralisationAssessment) in c
    assert (R.financeToBiology,RDF.type,E.PaymentActivity) not in c
    assert (R.financeToBiology,E.representationDenotes,R.targetClaimBio) not in c


def test_seven_cases_and_three_workflow_states():
    r=report()
    assert r['status']=='passed'
    assert r['review_count']==7
    assert r['states']=={'guarded_candidate':2,'structural_candidate':3,'review_required':2}
    assert r['source_unchanged']


def test_compatible_guardian_and_structural_gates_not_truth():
    r=report()
    assert r['g3_audit_status']=='passed'
    assert r['g5_structural_candidate_count']==4
    assert r['g5_adopted_conclusion_count']==0
    assert r['g7_adopted_premises']==0
    assert r['world_assertions_generated']==0
    assert r['cross_context_premises_adopted']==0
    assert r['scientific_truth']=='not_assessed'
    assert r['independent_unseen_papers']=='not_assessed'


def test_two_guarded_candidates_not_adopted():
    for name in ('financeToBiology','careToFinance'):
        x=case(name)
        assert x['status']=='guarded_candidate'
        assert x['warrant'] and x['source_g5_witness'] and x['target_g5_witness']
        assert x['epistemic_meaning']=='guarded_candidate_is_not_scientific_truth_or_adopted_premise'


def test_source_target_conclusions_keep_separate_applications():
    x=case('financeToBiology')
    assert x['source_rr2_graph']!=x['target_rr2_graph']
    assert x['source_g5_witness']['application']!=x['target_g5_witness']['application']
    assert x['source_g5_witness']['rule_application']!=x['target_g5_witness']['rule_application']


def test_unwarranted_analogy_remains_candidate_only():
    x=case('financeToHealthcare')
    assert x['status']=='structural_candidate'
    assert 'missing review warrant' in x['review_reasons']


def test_recorded_alternative_cannot_disappear():
    x=case('competingModels')
    assert x['status']=='structural_candidate'
    assert str(R.otherMechanism) in x['alternatives']


def test_context_mismatch_blocks_qualified_candidate():
    x=case('sourceContextMismatch')
    assert x['status']=='review_required'
    assert any('source context' in q for q in x['review_reasons'])


def test_incomplete_rr2_interpretation_blocks_transfer():
    x=case('incompleteInterpretation')
    assert x['status']=='review_required'
    assert any('incomplete' in q for q in x['review_reasons'])


def test_challenged_guardian_warrant_does_not_support_candidate():
    x=case('challengedWarrant')
    assert x['status']=='structural_candidate'
    assert any('challenge' in q for q in x['review_reasons'])


def test_missing_warrant_evidence_downgrades_and_audits():
    d,g=inputs();g.remove((R.warrantBio,E.guardianWarrantEvidence,R.evidenceA))
    r=evaluate(d,g)
    assert case('financeToBiology',r)['status']=='structural_candidate'
    assert any('eviden' in q for q in case('financeToBiology',r)['review_reasons'])
    assert any('evidence' in q for q in r['g3_warnings'])


def test_missing_assumption_in_warrant_downgrades():
    d,g=inputs();g.add((R.financeToBiology,E.scopedGeneralisationAssessmentProposedPremise,R.newAssumption))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='structural_candidate'
    assert any('assumptions' in q for q in x['review_reasons'])


def test_mismatched_warrant_context_downgrades():
    d,g=inputs();g.set((R.warrantBio,E.guardianWarrantContext,R.otherReviewContext))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='structural_candidate'
    assert any('evaluation context' in q for q in x['review_reasons'])


def test_mismatched_warrant_conclusion_downgrades():
    d,g=inputs();g.set((R.warrantBio,E.guardianWarrantConclusion,R.otherConclusion))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='structural_candidate'
    assert any('conclusion' in q for q in x['review_reasons'])


def test_multiple_warrant_selections_do_not_choose_one():
    d,g=inputs();g.add((R.financeToBiology,E.scopedGeneralisationAssessmentReviewWarrant,R.warrantFinance))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='review_required'
    assert 'ambiguous warrant selection' in x['review_reasons']


def test_missing_required_field_does_not_assume_falsehood():
    d,g=inputs();g.remove((R.financeToBiology,E.scopedGeneralisationAssessmentTargetContext,X.bioContext))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='review_required'
    assert 'target_context missing, ambiguous or non-IRI' in x['review_reasons']


def test_unknown_interpretation_iri_cannot_be_transferred():
    d,g=inputs();g.set((R.financeToBiology,E.scopedGeneralisationAssessmentTargetInterpretation,R.unknownInterpretation))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='review_required'
    assert any('not uniquely identified' in q for q in x['review_reasons'])


def test_duplicate_interpretation_identifier_across_graphs_is_ambiguous():
    d,g=inputs()
    for triple in d.graph(GF.biology).triples((X.bioInterpretation,None,None)):
        d.graph(URIRef('urn:effo:rr2:graph:duplicated')).add(triple)
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='review_required'
    assert any('not uniquely identified' in q for q in x['review_reasons'])


def test_premise_withdrawal_recomputes_not_owl_negation():
    d,g=inputs()
    d.graph(GF.biology).remove((X.bioLink,E.scopedNetworkLinkDescriptionTo,X.proteinB))
    x=case('financeToBiology',evaluate(d,g))
    assert x['status']=='review_required'
    assert any('structural match' in q or 'incomplete' in q for q in x['review_reasons'])


def test_generic_g5_no_ief5_predicate_dependency():
    d,g,pattern=generic()
    assert not any(p in (E.scopedNetworkLinkDescriptionFrom,E.scopedNetworkLinkDescriptionTo) for _,_,p in pattern.triples((None,Namespace('urn:effo:g5:').predicate,None)))
    r=evaluate(d,g,pattern_graph=pattern)
    assert r['status']=='passed'
    assert r['g5_pattern_mode']=='independently_authored_G5'
    assert r['g5_structural_candidate_count']==2
    assert r['states']['guarded_candidate']==1
    item=r['assessments'][0]
    assert item['source_g5_witness']['application']!=item['target_g5_witness']['application']


def test_generic_g5_missing_target_premise_blocks_review():
    d,g,pattern=generic()
    pattern.remove((G.factB2,Namespace('urn:effo:g5:').object,G.biologicalConsequent))
    r=evaluate(d,g,pattern_graph=pattern)
    assert r['states']['guarded_candidate']==0
    assert r['states']['review_required']==1


def test_generic_g5_wrong_context_blocks_review():
    d,g,pattern=generic()
    pattern.set((G.bioApp,E.applicationContext,X.financeContext))
    assert evaluate(d,g,pattern_graph=pattern)['states']['guarded_candidate']==0


def test_generic_g5_wrong_nominated_rule_application_blocks():
    d,g,pattern=generic()
    g.set((G.genericReview,E.scopedGeneralisationAssessmentSourceStructuralApplication,G.bioUse))
    x=evaluate(d,g,pattern_graph=pattern)['assessments'][0]
    assert x['status']=='review_required'


def test_qualified_export_contains_only_assessment_records():
    r=report()
    output=qualified_view(r)
    graphs=list(output.graphs())
    populated=[g for g in graphs if len(g)]
    assert len(populated)==1
    graph=populated[0]
    assert len(set(graph.subjects(RDF.type,E.ScopedGeneralisationAssessment)))==7
    assert not list(graph.triples((None,E.representationDenotes,None)))
    assert not list(graph.triples((None,E.relationParticipantFrom,None)))
    assert not list(graph.triples((None,RDF.type,E.PaymentActivity)))
    assert not list(graph.triples((None,RDF.type,E.ScientificResult)))
    assert (R.financeToBiology,E.scopedGeneralisationAssessmentDiagnosticStatus,Literal('guarded_candidate')) in graph


def test_optional_shacl_is_advisory_even_nested():
    shape=Graph().parse(ROOT/SHAPES,format='turtle')
    nodes=list(shape.subjects(RDF.type,SH.NodeShape))
    assert len(nodes)==1
    assert shape.value(nodes[0],SH.severity)==SH.Warning
    ps=list(shape.objects(nodes[0],SH.property))
    assert len(ps)==7
    assert all(shape.value(s,SH.severity)==SH.Warning for s in ps)


def test_strict_mode_and_explicit_boundedness():
    assert assess(ROOT)['status']=='passed'
    d,g=inputs()
    with pytest.raises(ValueError,match='positive'):
        evaluate(d,g,max_reviews=0)
    with pytest.raises(ValueError,match='bound'):
        evaluate(d,g,max_reviews=2)


def test_local_input_is_never_modified():
    d,g=inputs()
    before={str(x.identifier):set(x) for x in d.graphs()}
    before_r=set(g)
    evaluate(d,g)
    assert before=={str(x.identifier):set(x) for x in d.graphs()}
    assert before_r==set(g)


def test_guardian_contract_failure_fails_strict_engineering_gate():
    d,g=inputs()
    g.remove((R.warrantBio,E.guardianWarrantContext,R.contextBio))
    r=evaluate(d,g)
    assert r['status']=='failed'
    assert r['g3_audit_status']=='issues_found'
    assert case('financeToBiology',r)['status']!='guarded_candidate'

def test_qualified_json_export_never_contains_asserted_mechanism():
    r=report()
    data=qualified_view(r)
    for graph in data.graphs():
        assert not list(graph.triples((None,E.scopedNetworkLinkDescriptionFrom,None)))
        assert not list(graph.triples((None,E.applicationPremise,None)))
        assert not list(graph.triples((None,E.guardianWarrantDisposition,None)))
