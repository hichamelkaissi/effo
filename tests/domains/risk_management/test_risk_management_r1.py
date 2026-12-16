"""R1 risk-situation foundations: positive RDFS, cross-domain joins and non-entailment.

Tests operate on declared RDF facts and the small R1 schema; no claims of complete
OWL DL reasoning, independent empirical verification or actual loss causation.
"""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:r1:financial:')
U = Namespace('urn:effo:r1:unseen:')
MODULE = Path('ontology/domains/risk-management/risk-situations.ttl')
POLICY = Path('constraints/domains/risk-management/risk-situation-review.ttl')
FIN = Path('tests/fixtures/domains/risk-management/r1_financial.ttl')
UNSEEN = Path('tests/fixtures/domains/risk-management/r1_unseen.ttl')
SPEC = Path('docs/specifications/domains/risk-management-r1-competencies.json')
PROPS = ['riskSubject', 'riskDriver', 'riskSituationOutcome', 'riskScenario',
         'riskSituationHorizon', 'riskModel', 'riskCondition', 'riskUncertainty',
         'riskAssessment', 'riskResponse', 'riskSource']
RANGES = ['Entity','Entity','Proposition','InformationContent','TemporalContext',
          'ModelSpecification','Proposition','UncertaintyDescription',
          'EvidenceAssessment','Entity','SourceVersion']


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def infer_types(schema, data):
    result = set(data.subject_objects(RDF.type))
    for subj, pred, obj in data:
        for kind in schema.objects(pred, RDFS.domain):
            result.add((subj, kind))
        if isinstance(obj, URIRef):
            for kind in schema.objects(pred, RDFS.range):
                result.add((obj, kind))
    pending = list(result)
    while pending:
        subj, kind = pending.pop()
        for superclass in schema.objects(kind, RDFS.subClassOf):
            pair = (subj, superclass)
            if pair not in result:
                result.add(pair)
                pending.append(pair)
    return result


@pytest.fixture(scope='module')
def schema(): return load(MODULE)


@pytest.fixture(scope='module')
def finance(): return load(FIN)


@pytest.fixture(scope='module')
def unseen(): return load(UNSEEN)


def test_ontology_header(schema):
    iri = URIRef('https://w3id.org/effo/ontology/domains/risk-management/risk-situations')
    assert (iri, RDF.type, OWL.Ontology) in schema
    assert (iri, OWL.imports, URIRef('https://w3id.org/effo/ontology/effo')) in schema
    assert len(list(schema.subjects(RDF.type, OWL.Ontology))) == 1


def test_exact_minimal_vocabulary(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.RiskSituationSpecification}
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[x] for x in PROPS}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))
    assert (E.RiskSituationSpecification, RDFS.subClassOf, E.InformationContent) in schema


@pytest.mark.parametrize('name,target',zip(PROPS,RANGES))
def test_open_property_contract(schema,name,target):
    prop = E[name]
    assert (prop,RDF.type,OWL.ObjectProperty) in schema
    assert set(schema.objects(prop,RDFS.domain)) == {E.RiskSituationSpecification}
    assert set(schema.objects(prop,RDFS.range)) == {E[target]}
    assert (prop, RDF.type, OWL.FunctionalProperty) not in schema


@pytest.mark.parametrize('absent', ['owl:disjointWith','owl:equivalentClass', 'owl:cardinality',
                                    'owl:minCardinality','owl:maxCardinality'])
def test_no_closed_world_or_exclusive_taxonomy(schema,absent):
    local = absent.split(':')[-1]
    assert not list(schema.triples((None, OWL[local], None)))


def test_financial_cross_domain_join(finance):
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?risk ?exposure ?liquidity ?response WHERE {
      ?risk a e:RiskSituationSpecification ; e:riskDriver ?exposure ;
            e:riskScenario ?liquidity ; e:riskResponse ?response .
      ?exposure a e:FinancialExposureRecord .
      ?liquidity a e:FundingLiquidityScenarioSpecification .
      ?response a e:RiskResponseSpecification .
    }'''
    assert (F.example, F.position, F.scenario, F.action) in set(finance.query(q))


def test_competing_models_preserved(finance):
    assert set(finance.objects(F.example,E.riskModel)) != set(finance.objects(F.alternative,E.riskModel))
    assert set(finance.objects(F.example,E.riskSituationOutcome)) != set(finance.objects(F.alternative,E.riskSituationOutcome))
    assert len(list(finance.subjects(E.riskSubject,F.bankA))) == 2


def test_model_and_situation_are_information_not_events(schema,finance):
    inferred = infer_types(schema,finance)
    assert (F.example,E.InformationContent) in inferred
    assert (F.example,E.Occurrence) not in inferred
    assert (F.example,E.FinancialLossEvent) not in inferred
    assert (F.example,E.PaymentActivity) not in inferred
    assert (F.example,E.EconomicActivity) not in inferred
    assert (F.possibleFundingGap,E.Proposition) in inferred
    assert (F.possibleFundingGap,E.FinancialLossEvent) not in inferred
    assert (F.action,E.Occurrence) not in inferred


def test_unseen_reasoning_from_properties(schema,unseen):
    inferred = infer_types(schema,unseen)
    assert (U.marineRisk,E.RiskSituationSpecification) in inferred
    assert (U.marineRisk,E.InformationContent) in inferred
    assert (U.reef,E.Entity) in inferred
    assert (U.coralDamageHypothesis,E.Proposition) in inferred
    assert (U.marineRisk,E.FinancialLossEvent) not in inferred
    assert (U.marineRisk,E.EconomicActivity) not in inferred


def test_unseen_partial_is_valid(schema,unseen):
    assert (U.unknownFutureRisk,RDF.type,E.RiskSituationSpecification) in unseen
    assert (U.unknownFutureRisk,E.riskSituationOutcome,None) not in unseen
    assert not list(schema.objects(E.RiskSituationSpecification,OWL.equivalentClass))


def test_unknown_method_and_driver_allowed(schema,unseen):
    assert (U.marineRisk,E.riskDriver,U.oceanCurrent) in unseen
    assert (U.marineRisk,E.riskModel,U.habitatModel) in unseen
    assert not (E.RiskSituationSpecification,OWL.disjointWith,E.ModelSpecification) in schema


def test_review_shapes_nonblocking():
    policy=load(POLICY)
    shape=URIRef('urn:effo:r1:review:RiskDocumentationReview')
    assert (shape, RDF.type, SH.NodeShape) in policy
    assert (shape, SH.severity, SH.Warning) in policy
    queries=list(policy.objects(None,SH.select))
    assert len(queries) == 2
    for query in queries:
        Graph().query(str(query).replace('$this','?this'))


def test_warning_queries_select_only_incomplete_cases(unseen,finance):
    policy=load(POLICY)
    review = list(policy.subjects(RDF.type,SH.NodeShape))[0]
    selects=[]
    for node in policy.objects(review,SH.sparql):
        selects.append(str(next(policy.objects(node, SH.select))).replace('$this','?this'))
    graph=Graph()
    graph += finance
    graph += unseen
    # The genuinely partial case should not be forcibly rejected, only noted if
    # it has a proposed response or an assessment with neither model nor source.
    assert not any(x[0]==U.unknownFutureRisk for query in selects for x in graph.query(query))
    graph.add((U.unknownFutureRisk,E.riskResponse,U.proposedAction))
    assert any(x[0]==U.unknownFutureRisk for x in graph.query(selects[0]))
    graph.add((U.unknownFutureRisk,E.riskScenario,U.scenario))
    assert not any(x[0]==U.unknownFutureRisk for x in graph.query(selects[0]))
    graph.add((U.unknownFutureRisk,E.riskAssessment,U.assessment))
    assert any(x[0]==U.unknownFutureRisk for x in graph.query(selects[1]))


def test_registry_is_grounded_and_complete():
    reg=json.loads((ROOT/SPEC).read_text(encoding='utf-8'))
    assert reg['phase']=='R1'
    assert len(reg['references'])==7
    assert {item['title'] for item in reg['references']} == {
      'Quantitative Risk Management: Concepts, Techniques and Tools',
      'Stochastic Finance: An Introduction in Discrete Time',
      'Value at Risk: The New Benchmark for Managing Financial Risk',
      'Risk Management and Financial Institutions',
      'The Essentials of Risk Management',
      'Knowledge: A Very Short Introduction',
      'Theory and Reality: An Introduction to the Philosophy of Science'}
    assert len(reg['competency_questions'])>=20


def test_full_repo_import_resolution_if_available():
    path=ROOT/'scripts/inspect_ontology_modules.py'
    if not path.exists():
        pytest.skip('full repository planner unavailable in partial staging')
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    iri='https://w3id.org/effo/ontology/domains/risk-management/risk-situations'
    result={x['iri'] for x in plan(modules,(iri,))}
    assert iri in result and 'https://w3id.org/effo/ontology/effo' in result


def test_pyshacl_warning_only_when_available():
    pyshacl=pytest.importorskip('pyshacl')
    data=load(FIN)+load(UNSEEN)
    conforms,report,_=pyshacl.validate(data_graph=data,shacl_graph=load(POLICY),
        advanced=True,allow_warnings=True,inference='none')
    assert conforms,report
