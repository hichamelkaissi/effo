"""R4: Contextual stress analysis and model risk acceptance.

This tests descriptive representation and bounded model-local reasoning, not real-world
stress losses, scientific truth, legal compliance or full OWL DL semantics.
"""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:r4:finance:')
U=Namespace('urn:effo:r4:unseen:')
MODULE=Path('ontology/domains/risk-management/stress-analysis.ttl')
SHAPES=Path('constraints/domains/risk-management/stress-analysis-review.ttl')
REG=Path('docs/specifications/domains/risk-management-r4-competencies.json')
FIX=Path('tests/fixtures/domains/risk-management')
PROPS=['stressAnalysisSubject', 'stressAnalysisRisk', 'stressAnalysisScenario', 'stressAnalysisShock', 'stressAnalysisModel', 'stressAnalysisCondition', 'stressAnalysisHorizon', 'stressAnalysisMethod', 'stressAnalysisResult', 'stressAnalysisEvaluation', 'stressAnalysisUncertainty', 'stressAnalysisSource']

def load(rel): return Graph().parse(ROOT/rel,format='turtle')

def infer_types(tbox,data):
    out=set(data.subject_objects(RDF.type))
    for s,p,o in data:
        for c in tbox.objects(p,RDFS.domain): out.add((s,c))
        if isinstance(o,URIRef):
            for c in tbox.objects(p,RDFS.range): out.add((o,c))
    parents={}
    for s,o in tbox.subject_objects(RDFS.subClassOf): parents.setdefault(s,set()).add(o)
    queue=list(out)
    while queue:
        s,c=queue.pop()
        for sup in parents.get(c,()):
            if (s,sup) not in out: out.add((s,sup));queue.append((s,sup))
    return out

@pytest.fixture(scope='module')
def schema():return load(MODULE)
@pytest.fixture(scope='module')
def finance():return load(FIX/'r4_financial.ttl')
@pytest.fixture(scope='module')
def marine():return load(FIX/'r4_unseen.ttl')
@pytest.fixture(scope='module')
def policy():return load(SHAPES)

@pytest.mark.parametrize('path',[MODULE,SHAPES,FIX/'r4_financial.ttl',FIX/'r4_unseen.ttl'])
def test_rdf_parses(path):assert len(load(path))>0

def test_one_class(schema): assert set(schema.subjects(RDF.type,OWL.Class))=={E.StressAnalysisSpecification}

def test_class_general(schema): assert (E.StressAnalysisSpecification,RDFS.subClassOf,E.InformationContent) in schema

def test_properties_exact(schema):assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}

@pytest.mark.parametrize('p',PROPS)
def test_property_contract(schema,p):
    assert (E[p],RDFS.domain,E.StressAnalysisSpecification) in schema
    assert len(set(schema.objects(E[p],RDFS.range)))==1
    assert (E[p],RDFS.label,None) in schema

def test_no_datatype_properties(schema):assert not set(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_no_canonical_individuals(schema):assert not set(schema.subjects(RDF.type,OWL.NamedIndividual))

def test_module_identity_and_import(schema):
    iri=URIRef('https://w3id.org/effo/ontology/domains/risk-management/stress-analysis')
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={iri}
    assert set(schema.objects(iri,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/risk-management/risk-aggregation')}

def test_source_map_and_competencies():
    obj=json.loads((ROOT/REG).read_text())
    assert obj['phase']=='R4' and len(obj['source_map'])==7
    ids=[c['id'] for c in obj['competency_questions']]
    assert len(ids)>=25 and len(ids)==len(set(ids))
    assert all(r['sections_examined'] and r['does_not_justify'] for r in obj['source_map'])

def test_financial_multidomain(finance):
    q="""SELECT ?stress ?risk ?liability ?funding WHERE {
     ?stress <https://w3id.org/effo/stressAnalysisSubject> ?bank ; <https://w3id.org/effo/stressAnalysisRisk> ?risk .
     ?risk <https://w3id.org/effo/riskScenario> ?funding .
     ?liability <https://w3id.org/effo/financialNetworkLiabilityEntryDebtor> ?bank . }"""
    rows=list(finance.query(q))
    assert (F.stressA,F.risk,F.liability,F.funding) in rows

def test_competing_models_and_sources(finance):
    assert set(finance.objects(F.stressA,E.stressAnalysisModel))=={F.modelA}
    assert set(finance.objects(F.stressB,E.stressAnalysisModel))=={F.modelB}
    assert set(finance.objects(F.stressA,E.stressAnalysisSource))=={F.sourceV1}
    assert set(finance.objects(F.stressB,E.stressAnalysisSource))=={F.sourceV2}

def test_historical_and_hypothetical_are_distinct(finance):
    assert set(finance.objects(F.stressHistorical,E.stressAnalysisScenario))=={F.scenarioHistoricalReconstruction}
    assert set(finance.objects(F.stressA,E.stressAnalysisScenario))=={F.scenarioHypothetical}

def test_unseen_domain(marine):
    assert (U.analysis,E.stressAnalysisSubject,U.reef) in marine
    assert (U.analysis,E.stressAnalysisUncertainty,U.uncertainty) in marine
    assert not any(marine.triples((U.reef,RDF.type,E.EconomicAgent)))

def test_rdfs_positive(schema,finance):
    d=Graph();d.add((F.untyped,E.stressAnalysisScenario,F.scenarioHypothetical))
    ty=infer_types(schema,d)
    assert (F.untyped,E.StressAnalysisSpecification) in ty
    assert (F.scenarioHypothetical,E.InformationContent) in ty

def test_no_actual_event_entailment(schema,finance):
    ty=infer_types(schema,finance)
    for c in [E.EconomicActivity,E.Payment,E.FinancialNetworkSettlementRecord]:
        assert (F.stressA,c) not in ty and (F.lossEstimate,c) not in ty

def test_roundtrip(finance):
    out=Graph().parse(data=finance.serialize(format='turtle'),format='turtle')
    assert set(finance)==set(out)

def test_review_sparql_warning_queries(policy,finance):
    from rdflib import Literal
    shapes=list(policy.subjects(RDF.type,SH.NodeShape))
    assert len(shapes)==1
    queries=[]
    for s in policy.objects(shapes[0],SH.sparql):
        assert (s,SH.severity,SH.Warning) in policy
        queries.extend(str(x) for x in policy.objects(s,SH.select))
    assert len(queries)==3
    hits=[set(r[0] for r in finance.query(q.replace('$this','?this'))) for q in queries]
    assert F.incomplete in hits[0] and F.stressA not in hits[0]
    assert F.scenarioOnly in hits[1] and F.stressA not in hits[1]
    assert F.multipleModels in hits[2] and F.stressA not in hits[2]

def test_weak_records_not_invalidated(finance):
    assert (F.incomplete,RDF.type,E.StressAnalysisSpecification) in finance
    assert (F.incomplete,E.stressAnalysisSource,None) not in finance

def reasoner():
    target=ROOT/'scripts/scoped_conditional_reasoning.py'
    if not target.exists():pytest.skip('Requires full repository scoped reasoner')
    spec=importlib.util.spec_from_file_location('effo_scoped_reasoner',target)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.derive_model_results

def test_positive_model_scoped_conditional(finance):
    result=reasoner()(finance)
    assert list(result.subjects(E.resultContent,F.conditionalLiquidityImpact))
    assert all(result.value(x,E.resultApplication)==F.application for x in result.subjects(E.resultContent,F.conditionalLiquidityImpact))

def test_missing_premise_blocks_deduction(finance):
    altered=Graph();altered+=finance
    altered.remove((F.application,E.applicationPremise,F.premiseFunding))
    result=reasoner()(altered)
    assert not list(result.subjects(E.resultContent,F.conditionalLiquidityImpact))

def test_model_mismatch_blocks_deduction(finance):
    altered=Graph();altered+=finance
    for p,o in list(altered.predicate_objects(F.application)):altered.remove((F.application,p,o))
    result=reasoner()(altered)
    assert not list(result.subjects(E.resultContent,F.conditionalLiquidityImpact))

def test_full_repository_import_planner():
    path=ROOT/'scripts/inspect_ontology_modules.py'
    if not path.exists():pytest.skip('Requires full repository planner')
    spec=importlib.util.spec_from_file_location('effo_module_planner',path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    modules=m.inventory(ROOT)
    target='https://w3id.org/effo/ontology/domains/risk-management/stress-analysis'
    plan=m.plan(modules,[target])
    assert plan[-1]['iri']==target
    assert 'https://w3id.org/effo/ontology/domains/risk-management/risk-aggregation' in [x['iri'] for x in plan]

def test_pyshacl_review(finance):
    pkg=pytest.importorskip('pyshacl')
    schema=Graph()
    for rel in (MODULE,Path('ontology/domains/risk-management/risk-situations.ttl'),Path('ontology/domains/risk-management/risk-measurement.ttl'),Path('ontology/domains/risk-management/risk-aggregation.ttl')):
        p=ROOT/rel
        if p.exists():schema+=load(rel)
    ok,report,_=pkg.validate(finance,shacl_graph=load(SHAPES),ont_graph=schema,advanced=True,allow_warnings=True)
    assert ok,report.serialize(format='turtle')
