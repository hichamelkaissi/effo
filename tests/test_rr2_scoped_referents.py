"""RR2 ontology, epistemic, G5, open-world and domain-general acceptance tests."""
from rdflib import Graph, Dataset, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.rr2_scoped_referents import (
    E, X, G5P, ROOT, MODULE, RR1, PROFILE, SHAPES, DATA, load_input, inspect,
    schema_check, proposed_g5_preview, assess,
)
from scripts.rr1_referent_acceptance import closure
from scripts.g5_structural_generalisation import evaluate, G5

GR = Namespace('urn:effo:rr2:graph:')


def schema():
    return Graph().parse(ROOT / MODULE, format='turtle')


def load():
    return load_input(ROOT)


def case(name):
    return next(r for r in inspect(load())['records'] if r['interpretation'].endswith(name))


def test_ontology_has_exact_rr1_import_and_single_alpha_version():
    g = schema()
    ids = set(g.subjects(RDF.type, OWL.Ontology))
    assert ids == {E['ontology/extensions/epistemology/scoped-referent-interpretations']}
    assert len(list(g.objects(next(iter(ids)), OWL.versionIRI))) == 1
    assert list(g.objects(next(iter(ids)), OWL.imports)) == [
        E['ontology/extensions/epistemology/representation-referent-bridges']]
    assert not schema_check(ROOT)


def test_one_justified_record_class_no_domain_specific_taxonomy():
    g = schema()
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.ScopedReferentInterpretationRecord}
    assert (E.ScopedReferentInterpretationRecord, RDFS.subClassOf, E.InformationContent) in g
    assert len(set(g.subjects(RDF.type, OWL.ObjectProperty))) == 8
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))


def test_no_global_denotation_causes_real_world_fact():
    g = schema()
    assert (E.scopedReferentInterpretationRecordCandidateReferent, RDFS.subPropertyOf, E.representationAbout) in g
    assert (E.scopedReferentInterpretationRecordCandidateReferent, RDFS.subPropertyOf, E.representationDenotes) not in g
    assert not any(g.triples((None, OWL.sameAs, None)))
    assert not any(g.triples((None, OWL.propertyChainAxiom, None)))
    assert not any(g.triples((None, OWL.equivalentProperty, None)))
    assert not any(g.triples((None, RDF.type, OWL.NamedIndividual)))


def test_all_new_terms_have_labels_and_accurate_ranges():
    g = schema()
    for k in (OWL.ObjectProperty, OWL.Class):
        for t in set(g.subjects(RDF.type, k)):
            assert g.value(t, RDFS.label)
            assert g.value(t, RDFS.comment)
    assert (E.scopedReferentInterpretationRecordContext, RDFS.range, E.Context) in g
    assert (E.scopedReferentInterpretationRecordSource, RDFS.range, E.SourceVersion) in g
    assert (E.scopedReferentInterpretationRecordCandidateReferent, RDFS.range, E.Entity) in g


def test_candidate_is_about_but_does_not_denote():
    source = Graph()
    graph = load().graph(GR.finance)
    source += graph
    tbox = schema() + Graph().parse(ROOT / RR1, format='turtle')
    inferred = closure(tbox, source)
    assert (X.loanInterpretation, E.representationAbout, X.loanLink) in inferred
    assert (X.loanInterpretation, E.representationAbout, X.potentialFundingRelation) in inferred
    assert (X.loanInterpretation, E.representationSource, X.financeSourceV1) in inferred
    assert (X.loanInterpretation, E.representationProposition, X.financeHypothesis) in inferred
    assert (X.loanLink, E.representationDenotes, X.potentialFundingRelation) not in inferred
    assert (X.loanInterpretation, E.representationDenotes, X.potentialFundingRelation) not in inferred


def test_no_tbox_conversion_to_activity_relation_or_truth():
    tbox = schema() + Graph().parse(ROOT / RR1, format='turtle')
    g = Graph()
    g += load().graph(GR.finance)
    c = closure(tbox, g)
    for cls in [E.RelationOccurrence, E.PaymentActivity, E.EconomicTransaction, E.ScientificResult]:
        assert (X.loanLink, RDF.type, cls) not in c
        assert (X.loanInterpretation, RDF.type, cls) not in c
        assert (X.potentialFundingRelation, RDF.type, cls) not in c
    assert (X.loanLink, E.relationParticipantFrom, X.bank) not in c


def test_schema_no_subproperty_to_real_world_relation_fields():
    g = schema()
    for p in (E.relationParticipantFrom, E.relationParticipantTo,
              E.relationScopeContext, E.representsActualAgent):
        assert not list(g.subjects(RDFS.subPropertyOf, p))
    for p in (E.scopedReferentInterpretationRecordRepresentation, E.scopedReferentInterpretationRecordCandidateReferent):
        assert (p, RDFS.subPropertyOf, E.representationAbout) in g


def test_g5_scope_candidates_and_no_adoption():
    d = load()
    before = {str(g.identifier): set(g) for g in d.graphs()}
    report = inspect(d)
    preview = proposed_g5_preview(d, report)
    before_preview = set(preview)
    result = evaluate(preview)
    assert len(result['candidate_conclusions']) == 4
    assert result['conditional_results'] == []
    assert not result['rejected_applications']
    assert all(x['predicate'] == 'urn:effo:rr2:g5:describedDirectionCandidate'
               for x in result['candidate_conclusions'])
    assert len({x['application'] for x in result['candidate_conclusions']}) == 4
    assert set(preview) == before_preview
    assert {str(g.identifier): set(g) for g in d.graphs()} == before


def test_multiple_competing_referents_not_same_as_or_collapsed():
    r = inspect(load())['records']
    contested = [x for x in r if x['graph'] == str(GR.contested)]
    assert len(contested) == 2
    assert {x['fields']['candidate_referent'] for x in contested} == {
        str(X.alternativeRelationOne), str(X.alternativeRelationTwo)}
    assert all(x['status'] == 'candidate' for x in contested)
    assert len({x['candidate_id'] for x in contested}) == 2
    assert not set(schema().subjects(OWL.sameAs, None))


def test_three_subject_domains_same_semantic_interface():
    rows = inspect(load())['records']
    by_graph = {r['graph'].split(':')[-1]: r for r in rows if r['graph'].split(':')[-1]
                in ('finance', 'healthcare', 'biology')}
    assert len(by_graph) == 3
    assert all(r['status'] == 'candidate' and r['described_direction'] for r in by_graph.values())
    assert len({r['fields']['source'] for r in by_graph.values()}) == 3
    for r in rows:
        if r['graph'] in (str(GR.healthcare), str(GR.biology)):
            assert 'candidate' in r['status']


def test_context_mismatch_review_not_inequality_or_falsehood():
    row = case('mismatchedInterpretation')
    assert row['status'] == 'review_required'
    assert any('context' in s for s in row['review_reasons'])
    assert row['fields']['candidate_referent'] == str(X.mismatchedRef)


def test_missing_source_open_world_not_negation():
    row = case('missingSourceInterpretation')
    assert row['status'] == 'incomplete'
    assert row['fields']['source'] is None
    assert 'not_performed' == inspect(load())['scientific_truth_evaluation']


def test_ambiguous_sources_fail_closed_for_preview():
    d = load()
    d.graph(GR.finance).add((X.loanInterpretation, E.scopedReferentInterpretationRecordSource, X.sourceB))
    r = inspect(d)
    row = next(x for x in r['records'] if x['interpretation'] == str(X.loanInterpretation))
    assert row['status'] == 'incomplete'
    assert 'ambiguous' in row['review_reasons'][0]
    out = evaluate(proposed_g5_preview(d, r))
    assert len(out['candidate_conclusions']) == 3


def test_premise_withdrawal_blocks_one_scoped_g5_candidate_only():
    d = load()
    d.graph(GR.healthcare).remove((X.careLink, E.scopedNetworkLinkDescriptionTo, X.medicalSupplier))
    report = inspect(d)
    assert next(x for x in report['records'] if x['interpretation'] == str(X.careInterpretation))['status'] == 'incomplete'
    result = evaluate(proposed_g5_preview(d, report))
    assert len(result['candidate_conclusions']) == 3
    assert result['conditional_results'] == []


def test_revised_graph_snapshot_does_not_negate_original_claim():
    d = load()
    base = inspect(d)
    original = {x['candidate_id'] for x in base['records'] if x['status'] == 'candidate'}
    d.graph(GR.finance).remove((X.loanInterpretation, E.scopedReferentInterpretationRecordSource, X.financeSourceV1))
    revised = inspect(d)
    revised_ids = {x['candidate_id'] for x in revised['records'] if x['status'] == 'candidate'}
    assert len(original) == 5
    assert len(revised_ids) == 4
    assert revised_ids < original
    # Re-evaluation after revised input, not non-monotonic OWL negation.


def test_explicit_hypothetical_payment_type_is_not_external_observation():
    d = load()
    f = d.graph(GR.finance)
    f.add((X.potentialFundingRelation, RDF.type, E.PaymentActivity))
    before = set(f)
    result = inspect(d)
    assert result['candidate_count'] == 5
    assert result['real_world_fact_assertions_generated'] == 0
    assert set(f) == before


def test_structural_new_domain_without_special_ontology_terms():
    d = load()
    ctx = URIRef('urn:effo:rr2:graph:unknown-research-domain')
    g = d.graph(ctx)
    rep = URIRef('urn:effo:rr2:novel:description')
    rec = URIRef('urn:effo:rr2:novel:interpretation')
    c = URIRef('urn:effo:rr2:novel:context')
    g.add((rep, RDF.type, E.ScopedNetworkLinkDescription))
    g.add((rep, E.scopedNetworkLinkDescriptionFrom, URIRef('urn:effo:rr2:novel:source')))
    g.add((rep, E.scopedNetworkLinkDescriptionTo, URIRef('urn:effo:rr2:novel:destination')))
    g.add((rep, E.scopedNetworkLinkDescriptionContext, c))
    g.add((rec, RDF.type, E.ScopedReferentInterpretationRecord))
    for p,o in ((E.scopedReferentInterpretationRecordRepresentation, rep),
                (E.scopedReferentInterpretationRecordCandidateReferent, URIRef('urn:effo:rr2:novel:ref')),
                (E.scopedReferentInterpretationRecordContext, c),
                (E.scopedReferentInterpretationRecordSource, URIRef('urn:effo:rr2:novel:source-version')),
                (E.scopedReferentInterpretationRecordProposition, URIRef('urn:effo:rr2:novel:proposition'))):
        g.add((rec,p,o))
    report = inspect(d)
    assert report['candidate_count'] == 6
    assert len(evaluate(proposed_g5_preview(d, report))['candidate_conclusions']) == 5


def test_soft_shacl_required_properties_are_all_warnings():
    s = Graph().parse(ROOT / SHAPES, format='turtle')
    shape = E.RR2ScopedReferentReview
    assert (shape, RDF.type, SH.NodeShape) in s
    assert (shape, SH.severity, SH.Warning) in s
    nested = set(s.objects(shape, SH.property))
    assert len(nested) == 5
    assert all((item, SH.severity, SH.Warning) in s for item in nested)
    assert {s.value(item, SH.path) for item in nested} == {
        pred for _, pred in (
            ('representation', E.scopedReferentInterpretationRecordRepresentation),
            ('candidate', E.scopedReferentInterpretationRecordCandidateReferent),
            ('context', E.scopedReferentInterpretationRecordContext),
            ('source', E.scopedReferentInterpretationRecordSource),
            ('proposition', E.scopedReferentInterpretationRecordProposition))}


def test_cli_contract_and_no_independent_truth_claims():
    r = assess(ROOT)
    assert r['status'] == 'passed' and r['source_unchanged']
    assert r['candidate_count'] == 5 and r['review_count'] == 1 and r['incomplete_count'] == 1
    assert len(r['g5_proposed_candidates']) == 4
    assert r['g5_adopted_conclusions'] == 0
    assert r['independent_unseen_paper_evaluation'] == 'not_performed'


def test_adversarial_cardinality_bound():
    d = load()
    try:
        inspect(d, max_records=2)
    except ValueError as ex:
        assert 'bound' in str(ex)
    else:
        assert False, 'expected bounded resource safety failure'


def test_competing_candidate_facts_preserve_both_interpretation_provenances():
    d = load()
    preview = proposed_g5_preview(d, inspect(d))
    sources = set(preview.subjects(G5P.interpretationRecord, X.firstInterpretation))
    assert len(sources) == 2
    for fact in sources:
        assert (fact, G5P.interpretationRecord, X.secondInterpretation) in preview
        assert (fact, G5P.sourceVersion, X.disputedSource) in preview
        assert (fact, G5P.applicationGraph, GR.contested) in preview
    out = evaluate(preview)
    assert len(out['candidate_conclusions']) == 4
    assert not out['conditional_results']
