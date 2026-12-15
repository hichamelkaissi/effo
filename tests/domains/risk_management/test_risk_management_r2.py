"""R2 risk measurement semantics: scoped retrieval, bounded RDFS and epistemic non-entailment.

No numerical risk superiority, causal truth, actual loss, market event, or model
calibration is inferred. These are synthetic competence tests, not market evidence.
"""
from pathlib import Path
import json
import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:r2:finance:')
U = Namespace('urn:effo:r2:unseen:')
M = Path('ontology/domains/risk-management/risk-measurement.ttl')
R1 = Path('ontology/domains/risk-management/risk-situations.ttl')
POLICY = Path('constraints/domains/risk-management/risk-measurement-review.ttl')
FIN = Path('tests/fixtures/domains/risk-management/r2_financial.ttl')
UNSEEN = Path('tests/fixtures/domains/risk-management/r2_unseen.ttl')
REGISTER = Path('docs/specifications/domains/risk-management-r2-competencies.json')
PROPERTIES = {
    'riskMeasurementSituation': 'RiskSituationSpecification',
    'riskMeasurementTarget': 'Entity',
    'riskMeasurementCriterion': 'InformationContent',
    'riskMeasurementMethod': 'InformationContent',
    'riskMeasurementModel': 'ModelSpecification',
    'riskMeasurementHorizon': 'TemporalContext',
    'riskMeasurementCondition': 'Proposition',
    'riskMeasurementInput': 'Entity',
    'riskMeasurementEstimate': 'InformationContent',
    'riskMeasurementEvaluation': 'EvidenceAssessment',
    'riskMeasurementUncertainty': 'UncertaintyDescription',
    'riskMeasurementSource': 'SourceVersion',
}


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def bounded_types(schema, data):
    """Only positive RDFS class, property-domain and property-range consequences."""
    out = set(data.subject_objects(RDF.type))
    for s, p, o in data:
        for d in schema.objects(p, RDFS.domain):
            out.add((s, d))
        if isinstance(o, (URIRef, BNode)):
            for r in schema.objects(p, RDFS.range):
                out.add((o, r))
    agenda = list(out)
    while agenda:
        s, cl = agenda.pop()
        for parent in schema.objects(cl, RDFS.subClassOf):
            if (s, parent) not in out:
                out.add((s, parent))
                agenda.append((s, parent))
    return out


@pytest.fixture(scope='module')
def schema():
    return load(M) + load(R1)


@pytest.fixture(scope='module')
def financial():
    return load(FIN)


@pytest.fixture(scope='module')
def unseen():
    return load(UNSEEN)


def test_ontology_identity_and_reuse(schema):
    uri = URIRef('https://w3id.org/effo/ontology/domains/risk-management/risk-measurement')
    assert (uri, RDF.type, OWL.Ontology) in schema
    assert (uri, OWL.imports, URIRef('https://w3id.org/effo/ontology/domains/risk-management/risk-situations')) in schema
    # R2 imports R1, not every specialised probability or banking ontology.
    assert len(list(load(M).subjects(RDF.type, OWL.Ontology))) == 1


def test_exact_minimal_vocabulary():
    g = load(M)
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.RiskMeasurementSpecification}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == {E[k] for k in PROPERTIES}
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))
    assert (E.RiskMeasurementSpecification, RDFS.subClassOf, E.InformationContent) in g


@pytest.mark.parametrize('name,rng', PROPERTIES.items())
def test_property_contracts(schema,name,rng):
    p=E[name]
    assert (p,RDF.type,OWL.ObjectProperty) in schema
    assert set(schema.objects(p,RDFS.domain))=={E.RiskMeasurementSpecification}
    assert set(schema.objects(p,RDFS.range))=={E[rng]}
    assert (p,RDF.type,OWL.FunctionalProperty) not in schema


@pytest.mark.parametrize('forbidden',[OWL.disjointWith,OWL.equivalentClass,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.oneOf,OWL.hasKey])
def test_no_closed_taxonomy(forbidden):
    assert not list(load(M).triples((None,forbidden,None)))


def test_cross_domain_measurement_join(financial):
    q='''PREFIX e: <https://w3id.org/effo/>
       SELECT ?measure ?exposure ?scenario ?response ?estimate WHERE {
         ?measure a e:RiskMeasurementSpecification ;
           e:riskMeasurementSituation ?risk ; e:riskMeasurementEstimate ?estimate .
         ?risk e:riskDriver ?exposure ; e:riskScenario ?scenario ; e:riskResponse ?response .
         ?exposure a e:FinancialExposureRecord .
         ?scenario a e:FundingLiquidityScenarioSpecification .
         ?response a e:RiskResponseSpecification .
       }'''
    rows=set(financial.query(q))
    assert (F.measureVaR,F.creditExposure,F.stressScenario,F.hedgeProposal,F.reportedVaR) in rows
    assert (F.measureES,F.creditExposure,F.stressScenario,F.hedgeProposal,F.reportedES) in rows


def test_competing_criteria_preserved(financial):
    assert set(financial.objects(F.measureVaR,E.riskMeasurementCriterion))=={F.VaRCriterion}
    assert set(financial.objects(F.measureES,E.riskMeasurementCriterion))=={F.ESCriterion}
    assert set(financial.objects(F.measureVaR,E.riskMeasurementSituation))==set(financial.objects(F.measureES,E.riskMeasurementSituation))
    assert (E.VaRCriterion,RDF.type,OWL.Class) not in load(M)
    assert (E.ESCriterion,RDF.type,OWL.Class) not in load(M)


def test_scoped_comparison(financial):
    # A comparison is permitted only when BOTH the model and horizon are explicitly equal.
    q='''PREFIX e: <https://w3id.org/effo/>
       SELECT ?other WHERE {
         <urn:effo:r2:finance:measureVaR> e:riskMeasurementSituation ?risk ;
           e:riskMeasurementModel ?model ; e:riskMeasurementHorizon ?horizon .
         ?other e:riskMeasurementSituation ?risk ;
           e:riskMeasurementModel ?model ; e:riskMeasurementHorizon ?horizon .
         FILTER (?other != <urn:effo:r2:finance:measureVaR>)
       }'''
    assert set(x[0] for x in financial.query(q)) == {F.measureES}
    # Same horizon, different model and same model, different horizon both excluded.
    assert F.measureDifferentModel not in set(x[0] for x in financial.query(q))
    assert F.measureDifferentHorizon not in set(x[0] for x in financial.query(q))


def test_model_non_entailment(schema,financial):
    types=bounded_types(schema,financial)
    assert (F.measureVaR,E.InformationContent) in types
    assert (F.measureVaR,E.RiskMeasurementSpecification) in types
    assert (F.reportedVaR,E.StatisticalEstimate) in types
    assert (F.reportedVaR,E.InformationContent) in types
    assert (F.reportedVaR,E.FinancialLossEvent) not in types
    assert (F.measureVaR,E.Occurrence) not in types
    assert (F.measureVaR,E.PaymentActivity) not in types
    assert (F.possibleLoss,E.FinancialLossEvent) not in types
    assert (F.hedgeProposal,E.Occurrence) not in types
    assert (F.assumption,E.Proposition) in types
    assert (F.assessment,E.EvidenceAssessment) in types


def test_unseen_reasoning(schema,unseen):
    types=bounded_types(schema,unseen)
    assert (U.marineMeasure,E.RiskMeasurementSpecification) in types
    assert (U.marineMeasure,E.InformationContent) in types
    assert (U.marineRisk,E.RiskSituationSpecification) in types
    assert (U.marineRisk,E.InformationContent) in types
    assert (U.reef,E.Entity) in types
    assert (U.habitatHorizon,E.TemporalContext) in types
    assert (U.marineMeasure,E.Occurrence) not in types
    assert (U.marineMeasure,E.EconomicActivity) not in types


def test_unseen_partial_permitted(unseen):
    assert (U.unclassified,RDF.type,E.RiskMeasurementSpecification) in unseen
    assert not list(unseen.objects(U.unclassified,E.riskMeasurementCriterion))
    assert not list(unseen.objects(U.marineMeasure,E.riskMeasurementEvaluation))
    assert not list(unseen.objects(U.marineMeasure,E.riskMeasurementUncertainty))
    assert not list(unseen.subjects(RDF.type,E.ProbabilitySpace))


def queries():
    g=load(POLICY)
    shape=URIRef('urn:effo:r2:review:RiskMeasurementDocumentReview')
    assert (shape,RDF.type,SH.NodeShape) in g
    assert (shape,SH.severity,SH.Warning) in g
    return [str(g.value(node,SH.select)).replace('$this','?this') for node in g.objects(shape,SH.sparql)]


def test_review_policy():
    q=queries()
    assert len(q)==3
    for query in q:
        Graph().query(query)
    g=load(POLICY)
    assert len(list(g.objects(None,SH.property)))==2


def test_warning_queries(financial,unseen):
    q=queries()
    joined=financial+unseen
    assert not any(x[0]==F.measureVaR for query in q for x in joined.query(query))
    assert any(x[0]==F.measureDifferentHorizon for x in joined.query(q[2]))
    assert not any(x[0]==U.unclassified for query in q for x in joined.query(query))
    joined.add((U.unclassified,E.riskMeasurementEstimate,U.newEstimate))
    assert any(x[0]==U.unclassified for x in joined.query(q[0]))
    assert any(x[0]==U.unclassified for x in joined.query(q[2]))
    joined.add((U.unclassified,E.riskMeasurementHorizon,U.habitatHorizon))
    joined.add((U.unclassified,E.riskMeasurementHorizon,U.secondHorizon))
    assert any(x[0]==U.unclassified for x in joined.query(q[1]))


def test_kg_round_trip(financial,unseen):
    combined=financial+unseen
    rt=Graph().parse(data=combined.serialize(format='turtle'),format='turtle')
    assert len(rt)==len(combined)
    assert (U.marineMeasure,E.riskMeasurementSituation,U.marineRisk) in rt
    assert (F.measureVaR,E.riskMeasurementSituation,F.case) in rt


def test_registry_grounded_and_complete():
    registry=json.loads((ROOT/REGISTER).read_text(encoding='utf-8'))
    assert registry['phase']=='R2'
    assert len(registry['source_map'])==7
    questions=registry['competency_questions']
    assert len(questions)==24
    assert len({q['id'] for q in questions})==24
    globals_here=globals()
    for q in questions:
        assert q['test'] in globals_here and callable(globals_here[q['test']]), q
    assert set(registry['added_vocabulary']['object_properties'])==set(PROPERTIES)


def test_local_import_resolves_with_r1():
    try:
        from scripts.inspect_ontology_modules import inventory,plan
    except ModuleNotFoundError:
        pytest.skip("Full repository planner unavailable in local staging")
    modules=inventory(ROOT)
    iri='https://w3id.org/effo/ontology/domains/risk-management/risk-measurement'
    assert iri in modules
    closure={m['iri'] for m in plan(modules,(iri,))}
    assert 'https://w3id.org/effo/ontology/domains/risk-management/risk-situations' in closure
    assert 'https://w3id.org/effo/ontology/effo' in closure


def test_opt_in_shacl_if_installed(financial):
    shacl=pytest.importorskip('pyshacl')
    conforms,report,_=shacl.validate(data_graph=financial, shacl_graph=load(POLICY), inference='none', advanced=True, allow_warnings=True)
    assert conforms,report
