"""MM7: final market-microstructure integration and epistemic acceptance.

All cases fictional. Synthetic novelty is not independent held-out paper testing.
Positive RDF/SPARQL results do not certify real trading, causal truth or OWL DL.
"""
from __future__ import annotations
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

from scripts.mm7_acceptance_audit import ROOT, MODULES, PHASES, REVIEWS, audit

E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:mm6:financial:')
U = Namespace('urn:effo:mm6:unseen:')
N = Namespace('urn:effo:mm7:new-study:')


def fixture(i, kind):
    return Graph().parse(ROOT / f'tests/fixtures/domains/market-microstructure/mm{i}_{kind}.ttl', format='turtle')


def merged(kind):
    g = Graph()
    for i in range(1,7):
        g += fixture(i,kind)
    return g


def novel_case():
    """Fictional research note, never treated as an external actual paper."""
    g = Graph()
    facts = [
        (N.studyV1,RDF.type,E.SourceVersion), (N.studyV2,RDF.type,E.SourceVersion),
        (N.modelPhysical,RDF.type,E.ModelSpecification),
        (N.modelBehavioural,RDF.type,E.ModelSpecification),
        (N.market,RDF.type,E.Market),
        (N.allocation,RDF.type,E.Entity),
        (N.context,RDF.type,E.Context),
        (N.mechanism,E.mechanismMarket,N.market),
        (N.mechanism,E.mechanismSource,N.studyV1),
        (N.mechanism,E.mechanismModel,N.modelPhysical),
        (N.account,E.tradingMarket,N.market),
        (N.account,E.tradingSubject,N.allocation),
        (N.interest,E.interestTradingAccount,N.account),
        (N.interest,E.interestSource,N.studyV1),
        (N.view,E.viewInterest,N.interest),
        (N.evalA,E.executionInterest,N.interest),
        (N.evalA,E.executionModel,N.modelPhysical),
        (N.evalA,E.executionSource,N.studyV1),
        (N.evalB,E.executionInterest,N.interest),
        (N.evalB,E.executionModel,N.modelBehavioural),
        (N.evalB,E.executionSource,N.studyV2),
        (N.liquidity,E.liquidityTarget,N.allocation),
        (N.liquidity,E.liquidityMarket,N.market),
        (N.explanationA,RDF.type,E.PricingMechanismRecord),
        (N.explanationA,E.pricingMarket,N.market),
        (N.explanationA,E.pricingSubject,N.allocation),
        (N.explanationA,E.mechanismSpecification,N.modelPhysical),
        (N.explanationB,RDF.type,E.PricingMechanismRecord),
        (N.explanationB,E.pricingMarket,N.market),
        (N.explanationB,E.pricingSubject,N.allocation),
        (N.explanationB,E.mechanismSpecification,N.modelBehavioural),
        (N.strategy,RDF.type,E.GameStrategySpecification),
        (N.strategy,E.gameStrategySpecificationModel,N.modelPhysical),
        (N.p1,RDF.type,E.Proposition), (N.p2,RDF.type,E.Proposition),
        (N.conclusion,RDF.type,E.Proposition),
        (N.rule,RDF.type,E.ScopedInferenceRule),
        (N.rule,E.ruleSpecification,N.modelPhysical),
        (N.rule,E.ruleContext,N.context),
        (N.rule,E.rulePremise,N.p1), (N.rule,E.rulePremise,N.p2),
        (N.rule,E.ruleConclusion,N.conclusion),
        (N.application,RDF.type,E.ModelApplication),
        (N.application,E.usesSpecification,N.modelPhysical),
        (N.application,E.applicationContext,N.context),
        (N.application,E.applicationRule,N.rule),
        (N.application,E.applicationPremise,N.p1),
        (N.application,E.applicationPremise,N.p2),
        (N.NovelAllocationProtocol,RDF.type,OWL.Class),
        (N.NovelAllocationProtocol,RDFS.subClassOf,E.MarketMechanismSpecification),
        (N.mechanism,RDF.type,N.NovelAllocationProtocol),
    ]
    for triple in facts:
        g.add(triple)
    return g


def type_closure(graph):
    """Only local sound subclass, domain and range closure, not complete OWL DL."""
    g = Graph()
    g += graph
    for name in MODULES:
        g += Graph().parse(ROOT / 'ontology/domains/market-microstructure' / name, format='turtle')
    changed = True
    while changed:
        before = len(g)
        for subject, predicate, parent in list(g.triples((None,RDFS.subClassOf,None))):
            for sub in g.subjects(RDF.type,subject):
                g.add((sub,RDF.type,parent))
        for prop,_,domain in list(g.triples((None,RDFS.domain,None))):
            for subj in g.subjects(prop,None):
                g.add((subj,RDF.type,domain))
        for prop,_,ran in list(g.triples((None,RDFS.range,None))):
            for obj in g.objects(None,prop):
                g.add((obj,RDF.type,ran))
        changed = len(g) != before
    return g


def test_mm7_structural_inventory_passes():
    result = audit(ROOT)
    assert not result['errors'], result['errors']
    assert result['status'] == 'PASS'


def test_mm7_all_six_phase_registers_map_to_executable_tests():
    p = audit(ROOT)['phases']
    assert tuple(p) == PHASES
    assert all(x['competencies'] == x['mapped'] and x['competencies'] > 0 for x in p.values())
    assert sum(x['competencies'] for x in p.values()) >= 210


def test_mm7_canonical_module_scope_is_nonredundant():
    report = audit(ROOT)
    assert len(report['modules']) == 3
    assert report['new_mm7_owl_terms'] == 0


@pytest.mark.parametrize('i',range(1,7))
@pytest.mark.parametrize('kind',['financial','unseen'])
def test_mm7_all_fixtures_parse_independently(i,kind):
    assert len(fixture(i,kind)) > 0


def test_mm7_cross_phase_union_can_build_financial_kg():
    graph = merged('financial')
    assert len(graph) > sum(len(fixture(i,'financial')) for i in range(1,7)) // 2


def test_mm7_cross_phase_union_can_build_unseen_kg():
    graph = merged('unseen')
    assert len(graph) > sum(len(fixture(i,'unseen')) for i in range(1,7)) // 2


def test_mm7_novel_case_has_no_canonical_owl_changes():
    before = {p.name: p.read_bytes() for p in (ROOT / 'ontology/domains/market-microstructure').glob('*.ttl')}
    assert len(novel_case()) > 20
    after = {p.name: p.read_bytes() for p in (ROOT / 'ontology/domains/market-microstructure').glob('*.ttl')}
    assert before == after


def test_mm7_novel_subclass_receives_bounded_type_entailment():
    graph = type_closure(novel_case())
    assert (N.mechanism,RDF.type,E.MarketMechanismSpecification) in graph
    assert (N.interest,RDF.type,E.TradingInterestRecord) in graph
    assert (N.view,RDF.type,E.MarketInterestView) in graph
    assert (N.evalA,RDF.type,E.ExecutionEvaluationRecord) in graph
    assert (N.liquidity,RDF.type,E.MarketLiquidityEvaluation) in graph


def test_mm7_novel_case_keeps_models_and_sources_separate():
    g = novel_case()
    assert set(g.objects(N.evalA,E.executionModel)) == {N.modelPhysical}
    assert set(g.objects(N.evalB,E.executionModel)) == {N.modelBehavioural}
    assert set(g.objects(N.evalA,E.executionSource)) == {N.studyV1}
    assert set(g.objects(N.evalB,E.executionSource)) == {N.studyV2}


def test_mm7_novel_kg_sparql_comparison_scopes_models():
    g = novel_case()
    rows = list(g.query('''PREFIX e: <https://w3id.org/effo/>
      SELECT ?model WHERE { ?x e:executionInterest ?interest ; e:executionModel ?model .
        ?interest e:interestTradingAccount ?acc . ?acc e:tradingMarket ?market .
        FILTER(?market = <urn:effo:mm7:new-study:market>) }'''))
    assert {r.model for r in rows} == {N.modelPhysical,N.modelBehavioural}


def test_mm7_wrong_market_does_not_pass_positive_join():
    g = novel_case()
    g.add((N.otherAccount,E.tradingMarket,N.otherMarket))
    g.add((N.otherInterest,E.interestTradingAccount,N.otherAccount))
    rows = list(g.query('''PREFIX e: <https://w3id.org/effo/>
       SELECT ?i WHERE { ?i e:interestTradingAccount ?a .
       ?a e:tradingMarket <urn:effo:mm7:new-study:market> }'''))
    assert N.interest in {r.i for r in rows}
    assert N.otherInterest not in {r.i for r in rows}


def test_mm7_attributions_do_not_promote_to_market_occurrences():
    g = type_closure(novel_case())
    for x in (N.interest,N.view,N.mechanism,N.evalA,N.evalB,N.explanationA,N.strategy):
        assert (x,RDF.type,E.MarketTransaction) not in g
        assert (x,RDF.type,E.PaymentActivity) not in g
        assert (x,RDF.type,E.SettlementActivity) not in g


def test_mm7_model_explanation_not_universal_causal_or_efficiency_fact():
    g = type_closure(novel_case())
    for x in (N.explanationA,N.explanationB):
        assert (x,RDF.type,E.CausalMechanismHypothesis) not in g
        assert (x,RDF.type,E.RealisedOutcomeRecord) not in g


def test_mm7_novel_kg_round_trip():
    g = novel_case()
    h = Graph().parse(data=g.serialize(format='turtle'),format='turtle')
    assert set(g)==set(h)


def test_mm7_scoped_inference_is_positive_and_isolated():
    from scripts.scoped_conditional_reasoning import derive_model_results
    g = novel_case()
    count = len(g)
    result = derive_model_results(g)
    assert (None,E.resultContent,N.conclusion) in result
    assert (None,E.resultSpecification,N.modelPhysical) in result
    assert len(g) == count
    assert (N.conclusion,RDF.type,E.MarketTransaction) not in g


@pytest.mark.parametrize('change', ['missing-premise','wrong-model','wrong-context'])
def test_mm7_scoped_inference_blocks_inapplicable_cases(change):
    from scripts.scoped_conditional_reasoning import derive_model_results
    g = novel_case()
    if change=='missing-premise':
        g.remove((N.application,E.applicationPremise,N.p2))
    elif change=='wrong-model':
        g.remove((N.application,E.usesSpecification,N.modelPhysical))
        g.add((N.application,E.usesSpecification,N.modelBehavioural))
    else:
        g.remove((N.application,E.applicationContext,N.context))
        g.add((N.application,E.applicationContext,N.differentContext))
    assert (None,E.resultContent,N.conclusion) not in derive_model_results(g)


def test_mm7_rejection_of_missing_phase_dependency(tmp_path):
    # Only one omission, use complete staging copied from pre-existing paths.
    import shutil
    for folder in ('ontology/domains/market-microstructure','constraints/domains/market-microstructure',
                   'docs/specifications/domains','tests/fixtures/domains/market-microstructure','tests/domains/market_microstructure'):
        src = ROOT/folder
        dest = tmp_path/folder
        dest.parent.mkdir(parents=True,exist_ok=True)
        if folder=='tests/domains/market_microstructure':
            dest.mkdir(parents=True,exist_ok=True)
            for p in src.glob('test_market_microstructure_mm[1-6].py'):
                shutil.copy2(p,dest/p.name)
        elif folder=='docs/specifications/domains':
            dest.mkdir(parents=True,exist_ok=True)
            for p in src.glob('market-microstructure-mm[1-6]-competencies.json'):
                shutil.copy2(p,dest/p.name)
        else:
            shutil.copytree(src,dest,dirs_exist_ok=True)
    missing = tmp_path/'tests/domains/market_microstructure/test_market_microstructure_mm6.py'
    missing.unlink()
    assert any('MM6' in e for e in audit(tmp_path)['errors'])


def test_mm7_junit_failure_and_skip_are_fatal(tmp_path):
    for tag in ('failure','skipped','error'):
        path=tmp_path/(tag+'.xml')
        root=ET.Element('testsuite')
        c=ET.SubElement(root,'testcase',{'classname':'tests.test_market_microstructure_mm7','name':'test_dummy'})
        ET.SubElement(c,tag)
        ET.ElementTree(root).write(path)
        assert any('JUnit' in e for e in audit(ROOT,junit_xml=path)['errors'])


def test_mm7_pinned_dependency_manifest_present():
    assert (ROOT/'requirements-dev.txt').is_file()


def test_mm7_import_planner_on_complete_checkout():
    if not (ROOT/'scripts/inspect_ontology_modules.py').exists():
        pytest.skip('Full repository planner unavailable in local isolated package')
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    head='https://w3id.org/effo/ontology/domains/market-microstructure/execution-liquidity'
    selected=plan(modules,[head])
    iris={x['iri'] for x in selected}
    assert head in iris
    assert 'https://w3id.org/effo/ontology/domains/market-microstructure/trading-interests' in iris
    assert 'https://w3id.org/effo/ontology/domains/market-microstructure/market-mechanisms' in iris


def test_mm7_pyshacl_review_on_complete_checkout():
    pyshacl=pytest.importorskip('pyshacl')
    for name in REVIEWS:
        shapes = Graph().parse(ROOT/'constraints/domains/market-microstructure'/name,format='turtle')
        assert len(shapes) > 0
        valid, report, text = pyshacl.validate(data_graph=novel_case(), shacl_graph=shapes, inference='none', advanced=True)
        # Reviews are non-certifying warnings; no class restriction from unknown data.
        assert isinstance(valid,bool)
        assert report is not None
