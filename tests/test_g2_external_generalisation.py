"""G2 executable pilot: paper-attributed formal scenarios, not independent scientific gold.

The publication abstracts and authored benchmark abstractions are kept separate.
Tests establish finite entailment/revision correctness and semantic safety only.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, OWL

from scripts.g2_external_generalisation import (
    E, S, ROOT, SOURCE_FIXTURE, G1_CODE, G1_SCHEMA, load_registry,
    validate_registry, case_graph, case_namespace, oracle_conclusions,
    actual_conclusions, source_fixture, assert_sources, verify_frozen_engine,
    verify_tbox_terms, evaluate,
)
from scripts.scoped_conditional_reasoning import (
    derive_model_results, derive_model_results_with_trace, compare_model_snapshots,
)

D = load_registry()
CASES = D['cases']
LOOKUP = {x['id']: x for x in CASES}
PARAMS = [pytest.param(c, id=c['id']) for c in CASES]


def clone(graph: Graph) -> Graph:
    return graph + Graph()


def test_g2_registry_frozen_to_post_g1_commit_and_digests():
    validate_registry(D)
    assert D['frozen_ontology_commit'] == 'd4f632bb3968e1500a93569c8da8bbb5dade8324'
    assert set(verify_frozen_engine(ROOT, D)) == {str(G1_CODE), str(G1_SCHEMA)}
    assert D['independence_status'].find('NOT blinded') >= 0


def test_g2_rejects_modified_frozen_engine(tmp_path):
    import shutil
    for rel in (G1_CODE, G1_SCHEMA):
        dest = tmp_path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dest)
    with (tmp_path / G1_CODE).open('a', encoding='utf-8') as stream:
        stream.write('\n# altered for adversarial freeze test\n')
    with pytest.raises(ValueError, match='baseline changed'):
        verify_frozen_engine(tmp_path, D)


def test_g2_real_published_dois_and_distinct_versioned_sources():
    assert {p['doi'] for p in D['sources']} == {
        '10.1287/mnsc.47.2.236.9835',
        '10.1093/rfs/hhn098',
        '10.1086/262072',
        '10.1038/nature08932',
        '10.1002/sd.71666',
        '10.1016/j.nhres.2025.09.003',
    }
    g = source_fixture()
    assert_sources(D, g)
    assert len(set(g.subjects(RDF.type, E.SourceVersion))) == len(D['sources'])
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_g2_source_claims_are_quoted_not_world_knowledge():
    g = source_fixture()
    quote_propositions = set(g.objects(None, E.assertsContent))
    assert quote_propositions
    assert all((p, RDF.type, E.Proposition) in g for p in quote_propositions)
    assert not set(g.objects(None, E.applicationPremise))
    assert not set(g.subjects(RDF.type, E.ScientificResult))
    assert not set(g.subjects(RDF.type, E.PaymentActivity))


def test_g2_source_provenance_mutation_is_rejected():
    g = source_fixture()
    g.remove((S.eisenberg_noe_provenance, E.sourceVersion, S.eisenberg_noe_2001))
    with pytest.raises(ValueError, match='attributed source'):
        assert_sources(D, g)


def test_g2_source_wrong_doi_is_rejected():
    g = source_fixture()
    g.remove((S.eisenberg_noe_2001, E.sourceIdentifier, Literal('doi:10.1287/mnsc.47.2.236.9835')))
    g.add((S.eisenberg_noe_2001, E.sourceIdentifier, Literal('doi:unknown')))
    with pytest.raises(ValueError, match='DOI mismatch'):
        assert_sources(D, g)


def test_g2_policy_disagreement_remains_two_attributed_propositions():
    g = source_fixture()
    a = set(g.objects(S.policy_hypothesis_A_quote, E.assertsContent))
    b = set(g.objects(S.policy_hypothesis_B_quote, E.assertsContent))
    assert len(a) == len(b) == 1 and a != b
    assert not list(g.triples((None, OWL.differentFrom, None)))
    assert not list(g.subjects(RDF.type, E.ObservedChoiceRecord))


@pytest.mark.parametrize('case', PARAMS)
def test_g2_oracle_matches_all_declared_gold_and_negative_cases(case):
    expected = set(case['expected_new_conclusions'])
    got = oracle_conclusions(case)
    assert got == expected
    assert not got.intersection(case['expected_not_entailed'])


@pytest.mark.parametrize('case', PARAMS)
def test_g2_g1_derives_nonasserted_consequences_and_proof_witnesses(case):
    g, app = case_graph(case, source_fixture())
    before = set(g)
    actual, trace = actual_conclusions(case, g)
    assert actual == oracle_conclusions(case)
    assert set(g) == before
    t = case_namespace(case['id'])
    for conclusion in case['expected_new_conclusions']:
        assert (app, E.applicationPremise, t[conclusion]) not in g
        found = list(trace.subjects(E.resultContent, t[conclusion]))
        assert found
        assert all(list(trace.objects(row, E.resultAppliedRule)) for row in found)
        assert all((row, E.resultApplication, app) in trace for row in found)
    assert not list(trace.subjects(RDF.type, E.ObservedChoiceRecord))
    assert not list(trace.subjects(RDF.type, E.AssertionRecord))


@pytest.mark.parametrize('case', PARAMS)
def test_g2_declared_critical_input_change_revokes_a_consequence(case):
    g, app = case_graph(case)
    t = case_namespace(case['id'])
    original, _ = actual_conclusions(case, g)
    modified = clone(g)
    modified.remove((app, E.applicationPremise, t[case['critical_premise']]))
    after, _ = actual_conclusions(case, modified)
    assert len(original - after) > 0
    # The underlying source and prior snapshot are left unchanged.
    assert (app, E.applicationPremise, t[case['critical_premise']]) in g
    assert not set(case['expected_not_entailed']) & after


@pytest.mark.parametrize('case', PARAMS)
def test_g2_context_mismatch_fails_closed(case):
    g, app = case_graph(case)
    t = case_namespace(case['id'])
    for rule in case['rules']:
        g.add((t[rule['id']], E.ruleContext, t['wrong_context']))
    result, _ = actual_conclusions(case, g)
    assert result == set()


@pytest.mark.parametrize('case', PARAMS)
def test_g2_model_mismatch_fails_closed(case):
    g, app = case_graph(case)
    t = case_namespace(case['id'])
    g.add((app, E.usesSpecification, t['second_model']))
    result, _ = actual_conclusions(case, g)
    assert result == set()


@pytest.mark.parametrize('case', PARAMS)
def test_g2_quoted_external_study_does_not_activate_rules(case):
    g, app = case_graph(case, source_fixture())
    t = case_namespace(case['id'])
    baseline, _ = actual_conclusions(case, g)
    g.add((t['attributed_only'], RDF.type, E.AssertionRecord))
    g.add((t['attributed_only'], E.assertsContent, t['not_adopted']))
    assert actual_conclusions(case, g)[0] == baseline
    assert (app, E.applicationPremise, t['not_adopted']) not in g


@pytest.mark.parametrize('case', PARAMS)
def test_g2_source_version_changes_do_not_activate_revise_or_retract_rules(case):
    g, app = case_graph(case, source_fixture())
    baseline, _ = actual_conclusions(case, g)
    newer = S['revised_edition_' + case['id']]
    g.add((newer, RDF.type, E.SourceVersion))
    g.add((S['revised_provenance_' + case['id']], E.sourceVersion, newer))
    assert actual_conclusions(case, g)[0] == baseline


@pytest.mark.parametrize('case', PARAMS)
def test_g2_snapshot_revisions_are_model_local_not_world_truth(case):
    g, app = case_graph(case)
    t = case_namespace(case['id'])
    newer = clone(g)
    newer.remove((app, E.applicationPremise, t[case['critical_premise']]))
    changes = compare_model_snapshots(g, newer)
    assert changes['assessment_status'] == 'not_assessed'
    assert changes['no_longer_derivable']
    assert not changes['newly_derivable']
    assert not list(newer.subjects(RDF.type, E.PaymentActivity))


def test_g2_four_paper_case_is_genuinely_multiple_sources_not_single_merged_source():
    case = LOOKUP['interdisciplinary_hypothesis']
    assert len(case['source_ids']) == 4
    assert len(case['domains']) >= 4
    assert 'hypothetical' in case['mode'] or 'hypothesis' in case['mode']
    g, app = case_graph(case, source_fixture())
    assert len(set(g.subjects(RDF.type, E.SourceVersion))) == len(D['sources'])
    assert actual_conclusions(case, g)[0] == set(case['expected_new_conclusions'])
    assert 'realised_bank_failure' not in actual_conclusions(case, g)[0]


def test_g2_cross_study_sparql_preserves_independent_sources_and_context():
    g = source_fixture()
    query = '''PREFIX e: <https://w3id.org/effo/>
PREFIX s: <urn:effo:g2:sources:>
SELECT ?network ?funding ?ns ?fs WHERE {
 s:liquidity_stability_review e:liquiditySupportNetworkAccount ?network ;
   e:liquiditySupportFundingScenario ?funding ;
   e:liquiditySupportContext s:joint_hypothetical_context .
 ?network e:financialNetworkSnapshotSource ?ns .
 ?funding e:liquidityScenarioSource ?fs ;
   e:liquidityScenarioContext s:joint_hypothetical_context .
 FILTER(?ns != ?fs)
}'''
    rows = list(g.query(query))
    assert len(rows) == 1
    assert rows[0].ns == S.eisenberg_noe_2001
    assert rows[0].fs == S.brunnermeier_pedersen_2009
    g.remove((S.liquidity_stability_review, E.liquiditySupportFundingScenario, S.funding_case))
    assert list(g.query(query)) == []


def test_g2_multi_source_graph_does_not_misclassify_physical_infrastructure_as_financial_network():
    g = source_fixture()
    assert (S.physical_network_description, RDF.type, E.InformationContent) in g
    assert (S.physical_network_description, RDF.type, E.FinancialNetworkSnapshot) not in g
    assert (S.physical_energy_input, RDF.type, E.EconomicResource) in g
    assert (S.finance_network_view, RDF.type, E.FinancialNetworkSnapshot) in g


def test_g2_competing_model_applications_do_not_imply_common_result():
    a = LOOKUP['alternative_policy_model_a']
    b = LOOKUP['alternative_policy_model_b']
    g1, a_app = case_graph(a, source_fixture())
    g2, b_app = case_graph(b, source_fixture())
    mixed = g1 + g2
    out = derive_model_results_with_trace(mixed)
    a_result, _ = actual_conclusions(a, mixed)
    b_result, _ = actual_conclusions(b, mixed)
    assert a_result == {'conditional_containment_claim'}
    assert b_result == {'conditional_amplification_claim'}
    assert all((record, E.resultApplication, a_app) in out for record in out.subjects(E.resultContent, case_namespace(a['id']).conditional_containment_claim))
    assert all((record, E.resultApplication, b_app) in out for record in out.subjects(E.resultContent, case_namespace(b['id']).conditional_amplification_claim))
    assert not list(out.subjects(RDF.type, E.GuardianEpistemicDisposition))


def test_g2_analogy_does_not_establish_nonfinancial_actual_outcome():
    c = LOOKUP['care_supply_analogy']
    actual, traces = actual_conclusions(c)
    assert 'conditional_continuity_risk' in actual
    assert 'actual_patient_harm' not in actual
    assert not list(traces.subjects(RDF.type, E.Occurrence))
    assert 'not published healthcare result' in c['mode']


def test_g2_no_ontological_tbox_modification_in_packaged_evaluation():
    assert D['gate'] == 'G2'
    assert D['scientific_truth_status'] == 'not assessed'
    assert D['expert_semantic_fidelity_status'].startswith('pending')
    for item in (ROOT / 'docs/specifications/evaluation/g2-research-challenges.json', ROOT / SOURCE_FIXTURE):
        assert item.is_file()
    assert not (ROOT / 'ontology/extensions/reasoning/g2-generalisation.ttl').exists()


def test_g2_automated_pilot_is_not_reported_as_independent_research_success():
    report = evaluate()
    assert report['status'] == 'pilot_passed'
    assert report['case_count'] == 10
    assert report['pilot_logical_cases_passed'] == 10
    assert report['independent_semantic_fidelity'] == 'unassessed'
    assert report['unseen_paper_generalisation'] == 'unassessed'
    assert report['empirical_or_causal_truth'] == 'unassessed'
    assert report['forbidden_entailment_count'] == 0
    assert report['new_ontology_terms'] == 0
    assert report['ontology_vocabulary_validation']['status'] == 'not_checked_partial_checkout'


def test_g2_full_checkout_vocab_guard_rejects_partial_staging(tmp_path):
    (tmp_path / 'ontology').mkdir()
    with pytest.raises(ValueError, match='Full-repository TBox inventory unavailable'):
        verify_tbox_terms(tmp_path, [source_fixture()])


@pytest.mark.parametrize('change,match', [
    (lambda d: d['sources'][0].update(id=d['sources'][1]['id']), 'duplicate source'),
    (lambda d: d['cases'][0].update(source_ids=['unpublished_source']), 'Unknown or duplicated'),
    (lambda d: d['cases'][0].update(expected_new_conclusions=['invented']), 'no rule'),
    (lambda d: d['cases'][0]['rules'][0].update(premises=[]), 'Empty or duplicate rule'),
    (lambda d: d['cases'][0].update(critical_premise='missing'), 'Unknown critical premise'),
    (lambda d: d['cases'][0].update(adopted_premises=[]), 'Missing adopted premise'),
    (lambda d: d.update(independence_status='independently certified unseen-paper'), 'Pilot cannot claim'),
])
def test_g2_registry_fail_closed_for_invalid_or_exaggerated_claims(change, match):
    copy = deepcopy(D)
    change(copy)
    with pytest.raises(ValueError, match=match):
        validate_registry(copy)


def test_g2_truth_table_oracle_has_enforced_size_bound():
    c = deepcopy(CASES[0])
    c['expected_not_entailed'] += ['unused_' + str(i) for i in range(20)]
    with pytest.raises(ValueError, match='enumeration bound'):
        oracle_conclusions(c)


def test_g2_engine_base_api_remains_distinct_from_proof_traced_output():
    g, app = case_graph(LOOKUP['interdisciplinary_hypothesis'])
    old = derive_model_results(g)
    traced = derive_model_results_with_trace(g)
    assert set(old) <= set(traced)
    assert not set(old.triples((None, E.resultDependency, None)))
    assert any(traced.triples((None, E.resultDependency, None)))


def test_g2_provenance_distinctions_remain_read_only():
    g = source_fixture()
    original = set(g)
    case_graph(LOOKUP['interdisciplinary_hypothesis'], g)
    evaluate()
    assert set(g) == original


def test_g2_owl_plan_stays_with_preexisting_broad_reuse_vocabulary():
    from scripts.plan_g2_competencies import ROOTS, LINKS, manifest, CASE_NAME
    assert len(ROOTS) == 3
    assert len(LINKS) == 9
    assert any(row[1] == 'usedResource' for row in LINKS)
    assert any(row[1] == 'applicationRule' for row in LINKS)
    assert any(row[1] == 'liquiditySupportNetworkAccount' for row in LINKS)
    assert all(row[3] != row[6] for row in LINKS)
    example = manifest([{'iri':ROOTS[0], 'path':'ontology/example.ttl'}])
    assert ('case\t' + CASE_NAME + '\n') in example
    assert example.count('link\t') == len(LINKS)
    assert 'false\n' in example


def test_g2_2026_health_nonassociation_not_misreported_as_universal_causality():
    c=LOOKUP['wfe_health_association_caution']
    assert c['source_ids']==['wfe_health_2026']
    out,trace=actual_conclusions(c)
    assert out == {'source_scoped_nonassociation_record'}
    assert 'no_causal_relation_in_all_populations' not in out
    assert not list(trace.subjects(RDF.type,E.CausalMechanismHypothesis))


def test_g2_2026_supply_network_case_does_not_assert_observed_damage():
    c=LOOKUP['essential_supply_chain_ripple']
    assert set(['healthcare','energy','food','digital-infrastructure']) <= set(c['domains'])
    out,trace=actual_conclusions(c)
    assert 'conditional_ripple_risk' in out
    assert 'realised_public_health_emergency' not in out
    assert not list(trace.subjects(RDF.type,E.Occurrence))


@pytest.mark.parametrize('case', PARAMS)
def test_g2_model_bibliography_is_rdf_linked_without_premise_adoption(case):
    g, app = case_graph(case, source_fixture())
    model = case_namespace(case['id'])['model']
    refs = set(g.objects(model,E.specificationComponent))
    assert refs == {S[src+'_assertion'] for src in case['source_ids']}
    assert all((r,RDF.type,E.AssertionRecord) in g for r in refs)
    assert not refs.intersection(set(g.objects(app,E.applicationPremise)))
    # There must be an explicit record -> provenance -> source-version path.
    for ref in refs:
        prov = set(g.objects(ref,E.hasProvenance))
        assert prov
        assert any((p,E.sourceVersion,source) in g for p in prov for source in
                   (S[src] for src in case['source_ids']))


def test_g2_four_studies_are_traceable_through_model_specification_not_premise_graph():
    case = LOOKUP['interdisciplinary_hypothesis']
    g, app = case_graph(case,source_fixture())
    model=case_namespace(case['id'])['model']
    query = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?source WHERE {
 ?model e:specificationComponent ?record .
 ?record e:hasProvenance ?provenance .
 ?provenance e:sourceVersion ?source .
 FILTER(?model = <urn:effo:g2:case:interdisciplinary_hypothesis:model>)
}'''
    result = {row.source for row in g.query(query)}
    assert result == {S[s] for s in case['source_ids']}
    assert not any((app,E.applicationPremise,S[s+'_assertion']) in g for s in case['source_ids'])


def test_g2_prospective_blinded_benchmark_is_explicitly_unexecuted():
    import json
    p = ROOT / 'docs/specifications/evaluation/g2-heldout-protocol.json'
    spec = json.loads(p.read_text(encoding='utf-8'))
    assert spec['status'] == 'NOT_EXECUTED'
    assert spec['results'] is None
    assert spec['frozen_ontology_commit'] == D['frozen_ontology_commit']
    assert spec['eligibility']['unseen_scientific_papers_minimum'] >= 12
    assert spec['eligibility']['genuinely_non_financial_papers_minimum'] >= 4
    assert set(x['doi'] for x in D['sources']) <= set(spec['eligibility']['pilot_sources_excluded'])
    assert spec['independent_annotation']['expert_selection_and_final_gold_required'] is True
    assert spec['no_leakage']['no_retuning_against_heldout_answer_keys'] is True


def test_g2_competency_registry_names_actual_executable_tests():
    import json
    path = ROOT / 'docs/specifications/evaluation/g2-competencies.json'
    registry = json.loads(path.read_text(encoding='utf-8'))
    assert registry['gate'] == 'G2' and registry['schema_version'] == 1
    assert registry['scientific_truth_claimed'] is False
    assert registry['independent_benchmark_claimed'] is False
    tests = set(globals())
    names = {c['test'] for c in registry['competencies']}
    assert len(registry['competencies']) >= 20
    assert names <= tests
    assert len({c['id'] for c in registry['competencies']}) == len(registry['competencies'])


def test_g2_recent_sources_have_verified_article_attributions_and_scope():
    recent = {s['id']: s for s in D['sources'] if s['year'] == 2026}
    assert recent['wfe_health_2026']['authors'] == 'Hyun Kim, Hyerim Chang and Kyle Maurice Woosnam'
    assert recent['sisc_supply_chains_2026']['authors'] == 'Abroon Qazi'
    assert 'non-association' in LOOKUP['wfe_health_association_caution']['interpretation'] or \
           'NOT a proof' in LOOKUP['wfe_health_association_caution']['interpretation']


# A2.4: paper-attributed, evaluator-authored conditional pilot.
import json
import hashlib
A24 = json.loads((ROOT / "docs/specifications/evaluation/a2-paper-benchmark.json").read_text(encoding="utf-8"))


def test_a24_frozen_release():
    assert A24["baseline_commit"] == "b808de24af9c352d7c4f01bdf3d449a732c35cca"
    # This manifest covers the ontology tree at the recorded release. Pin the
    # complete path-to-blob mapping so later modules do not alter that release.
    frozen = A24["frozen_files"]
    manifest = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(manifest).hexdigest() == (
        "f21f6cd7cd44914d321b492f2f57b26e1c469273756e805706776125ba11c851"
    )
    from scripts.ontology_consolidation_v1 import historical_bytes
    for rel, expected in frozen.items():
        raw = historical_bytes(ROOT, rel)
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == expected, rel


@pytest.mark.parametrize("paper", A24["cases"], ids=[p["id"] for p in A24["cases"]])
def test_a24_paper_scoped_inference(paper):
    # Attributed claim remains separate from evaluator-adopted premises.
    case = dict(paper, source_ids=[paper["id"]])
    d = case_namespace(case["id"])
    evidence = Graph()
    source = S[paper["id"]]
    evidence.add((source, RDF.type, E.SourceVersion))
    evidence.add((source, E.sourceIdentifier, Literal("doi:" + paper["doi"])))
    evidence.add((d.provenance, RDF.type, E.ProvenanceRecord))
    evidence.add((d.provenance, E.sourceVersion, source))
    evidence.add((S[paper["id"] + "_assertion"], RDF.type, E.AssertionRecord))
    evidence.add((S[paper["id"] + "_assertion"], E.hasProvenance, d.provenance))
    evidence.add((S[paper["id"] + "_assertion"], E.assertsContent, d.reported_claim))
    evidence.add((d.reported_claim, RDF.type, E.Proposition))
    assert_sources({"sources": [{"id": paper["id"], "doi": paper["doi"]}]}, evidence)
    graph, app = case_graph(case, evidence)
    before = set(graph)
    actual, trace = actual_conclusions(case, graph)
    assert actual == oracle_conclusions(case) == set(case["expected_new_conclusions"])
    assert not actual.intersection(case["expected_not_entailed"])
    assert set(graph) == before
    assert d.reported_claim not in set(graph.objects(app, E.applicationPremise))
    assert all(list(trace.objects(row, E.resultAppliedRule)) for row in trace.subjects(E.resultApplication, app))
    graph.remove((app, E.applicationPremise, d[case["critical_premise"]]))
    assert actual_conclusions(case, graph)[0] == set()
    graph.add((app, E.applicationPremise, d[case["critical_premise"]]))
    graph.add((d.conditional_rule, E.ruleContext, d.wrong_context))
    assert actual_conclusions(case, graph)[0] == set()
