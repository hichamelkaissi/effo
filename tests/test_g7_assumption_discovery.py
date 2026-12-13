"""G7 adversarial structural abduction: no closed-world assumption or auto-adoption."""
import pytest
from rdflib import Literal, URIRef
from rdflib.namespace import RDF
from scripts.g5_structural_generalisation import E, G5, evaluate
from scripts.g7_assumption_discovery import discover, G7
from scripts.g6_unseen_evaluation import make_case


def case(variant='missing', adopted='proposed'):
    g,meta=make_case('unknown_domain',199,variant,adoption=adopted)
    return with_target(g,meta),meta


def with_target(g, meta):
    ns = meta['namespace']
    q=URIRef(ns+'target_question')
    use=URIRef(ns+'use')
    variable_x=URIRef(ns+'variable_x')
    variable_z=URIRef(ns+'variable_z')
    # Query about a *known* endpoint, not a fabricated entity.
    source=next(iter(g.objects(URIRef(ns+'fact_0'),G5.subject)))
    destination=next(iter(g.objects(URIRef(ns+'fact_2'),G5.object)))
    g.add((q,RDF.type,G7.TargetQuestion))
    g.add((q,G7.forRuleApplication,use))
    for name,var,value in [('x',variable_x,source),('z',variable_z,destination)]:
        b=URIRef(ns+'bind_'+name)
        g.add((q,G7.variableBinding,b))
        g.add((b,G7.variable,var))
        g.add((b,G7.value,value))
    return g


def test_missing_premise_proposed_not_adopted():
    g,_=case(); old=set(g)
    r=discover(g)
    assert r['hypotheses'] and r['premises_adopted']==0
    assert all(x['status']=='proposed_for_investigation' for x in r['hypotheses'])
    assert not evaluate(g)['conditional_results']
    assert set(g)==old


def test_ground_hypotheses_have_both_supported_and_missing_edges():
    g,_=case();r=discover(g)
    for h in r['hypotheses']:
        assert len(h['observed_premises'])>=1
        assert len(h['missing_premises'])==1
        assert h['matched_premise_count']+h['missing_premise_count']==2
        assert all('iri' in row[0] and 'iri' in row[2] for row in h['missing_premises'])


def test_full_matches_not_reinterpreted_as_missing():
    g,_=case('baseline'); r=discover(g)
    full={str(row['subject']['iri'])+str(row['object']['iri']) for row in evaluate(g)['candidate_conclusions']}
    assert all(str(h['hypothetical_conclusion'][0]['iri'])+str(h['hypothetical_conclusion'][2]['iri']) not in full for h in r['hypotheses'])


def test_unknown_does_not_mean_false():
    g,_=case();r=discover(g)
    assert all(h['interpretation']=='neither entailment nor finding of truth' for h in r['hypotheses'])


def test_context_mismatch_fails_closed():
    g,_=case('cross_context'); assert discover(g)['hypotheses']==[]


def test_ambiguous_model_fails_closed():
    g,meta=case();ns=meta['namespace'];from rdflib import URIRef
    app=URIRef(meta['application']);g.add((app,E.usesSpecification,URIRef(ns+'other_model')))
    assert discover(g)['hypotheses']==[]


def test_renaming_invariance():
    a,ma=make_case('unknown_domain',200,'missing')
    b,mb=make_case('banking',200,'missing')
    a=with_target(a,ma);b=with_target(b,mb)
    aa=discover(a)['hypotheses'];bb=discover(b)['hypotheses']
    assert len(aa)==len(bb)>0
    assert sorted((h['matched_premise_count'],h['missing_premise_count']) for h in aa)==sorted((h['matched_premise_count'],h['missing_premise_count']) for h in bb)


def test_adoption_does_not_license_new_missing_premise():
    g,_=case(adopted='adopted');r=discover(g)
    assert r['hypotheses']
    assert r['premises_adopted']==0


def test_negative_wrong_predicate_no_unapproved_mapping():
    g,_=case('unmapped');r=discover(g)
    assert r['hypotheses']==[]


def test_exclude_unobserved_unbound_variable_inference():
    g,_=case();
    # Existing head variables must be grounded via observed premise paths.
    assert all(all(v is not None for v in h['hypothetical_conclusion']) for h in discover(g)['hypotheses'])


@pytest.mark.parametrize('value', [0,-2])
def test_invalid_limits(value):
    g,_=case()
    with pytest.raises(ValueError):discover(g,max_missing=value)


def test_deterministic():
    g,_=case();assert discover(g)==discover(g)


def test_bounded_work():
    g,_=case()
    with pytest.raises(ValueError): discover(g,max_states=1)


def test_read_only_cross_domain():
    for domain in ['banking','clinical_cold_chain','coastal_ecology','power_distribution','unknown_domain']:
        g,meta=make_case(domain,300,'missing')
        g=with_target(g,meta)
        old=set(g)
        r=discover(g)
        assert set(g)==old and r['new_ontology_terms']==0


def test_complete_gap_absence_is_not_a_failure():
    g,_=case('baseline');r=discover(g)
    assert r['status']=='candidate_gap_diagnostics'


def test_counterfactual_completion_is_conditional_not_fact_promotion():
    from rdflib import BNode, Graph
    g,_=case()
    before=set(g)
    candidate=discover(g)['hypotheses'][0]
    added=Graph()
    added+=g
    m=candidate['missing_premises'][0]
    n=BNode()
    added.add((n,RDF.type,G5.ApplicationFact))
    added.add((n,G5.factApplication,URIRef(candidate['application'])))
    added.add((n,G5.subject,URIRef(m[0]['iri'])))
    added.add((n,G5.predicate,URIRef(m[1])))
    added.add((n,G5.object,URIRef(m[2]['iri'])))
    out=evaluate(added)
    assert any([row['subject'],row['predicate'],row['object']] == candidate['hypothetical_conclusion']
               for row in out['candidate_conclusions'])
    assert not out['conditional_results']
    assert set(g)==before


def test_serialised_example_fixture():
    from pathlib import Path
    from rdflib import Graph
    path=Path(__file__).parent/'fixtures/evaluation/g7_target_question.ttl'
    g=Graph().parse(path,format='turtle')
    r=discover(g)
    assert r['hypotheses']
    assert any(h['question'] for h in r['hypotheses'])


def test_malformed_explicit_target_does_not_fall_back_to_unconstrained_search():
    g,meta=case()
    question=URIRef(meta['namespace']+'target_question')
    for record in list(g.objects(question,G7.variableBinding)):
        g.remove((record,G7.variable,None))
    assert discover(g)['hypotheses']==[]
