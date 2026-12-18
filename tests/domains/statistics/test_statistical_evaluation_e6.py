"""Method-neutral evaluation, synthetic KG competencies and opt-in SHACL."""
from hashlib import sha1
from pathlib import Path
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
IRI = E['ontology/domains/statistical-evaluation']
FOUNDATION = E['ontology/effo']
MODULE = ROOT/'ontology/domains/statistics/statistical-evaluation.ttl'
SHAPES = ROOT/'constraints/domains/statistics/statistical-evaluation-structural.ttl'
PROPS = {
    E.statisticalEvaluationCriterion: E.InformationContent,
    E.statisticalEvaluationDataset: E.StatisticalDataset,
    E.statisticalEvaluationCondition: E.Proposition,
    E.statisticalEvaluationReference: E.Entity,
    E.statisticalEvaluationConclusionRecord: E.AssertionRecord,
}
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def parse(path):
    return Graph().parse(path, format='turtle')


def terms(graph):
    return set().union(*(set(graph.subjects(RDF.type, kind)) for kind in KINDS))


def test_minimal_semantics():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {FOUNDATION}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/statistical-evaluation/0.1.0-alpha.2']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.StatisticalEvaluation}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPS)
    assert set(g.objects(E.StatisticalEvaluation, RDFS.subClassOf)) == {E.EvidenceAssessment, E.InformationContent}
    assert (E.StatisticalEvaluation, OWL.disjointWith, E.Occurrence) in g
    for p, r in PROPS.items():
        assert set(g.objects(p, RDFS.domain)) == {E.StatisticalEvaluation}
        assert set(g.objects(p, RDFS.range)) == {r}
    for t in terms(g):
        assert (t, RDFS.label, None) in g and (t, RDFS.comment, None) in g
    for k in (OWL.NamedIndividual, OWL.DatatypeProperty, OWL.FunctionalProperty, OWL.InverseFunctionalProperty):
        assert not list(g.subjects(RDF.type, k))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom,
              OWL.hasKey, OWL.someValuesFrom, OWL.allValuesFrom, OWL.cardinality,
              OWL.minCardinality, OWL.maxCardinality, OWL.qualifiedCardinality):
        assert not list(g.triples((None, p, None)))


def test_open_structural_profile():
    s = parse(SHAPES)
    for p in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.rule, SH.construct, SH.select):
        assert not list(s.triples((None, p, None)))
    for p, r in PROPS.items():
        assert any((shape, SH.targetClass, E.StatisticalEvaluation) in s and
                   (prop, SH.path, p) in s and (prop, SH['class'], r) in s and
                   (prop, SH.nodeKind, SH.BlankNodeOrIRI) in s
                   for shape, prop in s.subject_objects(SH.property)), p


def test_live_imports_and_no_duplicate_terms():
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    def select(*roots):
        return {x['iri'] for x in plan(modules, tuple(map(str, roots)))}
    base = select(FOUNDATION)
    assert len(base) == 5 and select(IRI) == base | {str(IRI)}
    new = terms(parse(MODULE))
    for iri, entry in modules.items():
        if iri != str(IRI):
            assert not new & terms(parse(ROOT/entry['path'])), iri
    for other in (E['ontology/domains/statistical-data'], E['ontology/domains/statistical-estimation'],
                  E['ontology/domains/statistical-inference'], E['ontology/domains/causal-identification'],
                  E['ontology/epistemic-evaluation'], E['ontology/profiles/effo-financial-networks']):
        assert str(other) not in select(IRI) and str(IRI) not in select(other)
        assert select(IRI, other) == select(IRI) | select(other)


def test_archived_e5_adapters_are_exact():
    expected = {
        'tests/test_specialised_reasoning_closure.py': '8554a1f346267e4be54539871c9d4486a5a26d21',
        'scripts/plan_modular_competencies.py': 'ccfd4155b9bb8a77c28f91277f8015ed5a98c49f',
        'tests/test_causal_identification_e5.py': 'a164846d0575ea5c5cc08ba375559a5931e07a9b',
        'tests/test_unified_evidence.py': 'fd20f27163e25ed59003f3fbfecfc804e82613ed',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java': '97a5e10b0210e31fe71ef6dc7a250dc8b87979f7',
        'docs/validation/owl-pass-contract.json': '570a7fa41ac1510d774c7624516804b94e7ea24b',
    }
    for rel, h in expected.items():
        raw = (ROOT/'docs/validation/archive/statistics-e6/pre-integration'/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == h, rel
        # Archive keys are historical paths; only live source locations moved.
        current_rel = {
            'tests/test_causal_identification_e5.py':
                'tests/domains/econometrics/test_causal_identification_e5.py',
        }.get(rel, rel)
        assert raw != (ROOT/current_rel).read_bytes(), rel
    old = json.loads((ROOT/'docs/validation/archive/statistics-e6/pre-integration/docs/validation/owl-pass-contract.json.txt').read_bytes())
    new = json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_bytes())
    assert new['expected_pass_entries'][:222] == migrated_owl_pass_entries(ROOT, old['expected_pass_entries'])
    assert new['question_controls'] == old['question_controls']
    assert new['requirement_controls'] == old['requirement_controls']


def test_all_previous_competencies_preserved():
    from scripts.plan_modular_competencies import CASES, E5_CASES, STAT_EVALUATION, EPISTEMIC, STAT_INFERENCE
    assert len(E5_CASES) == 22 and len(CASES) == 25
    assert len({c.name for c in CASES}) == 25
    for a, b in zip(E5_CASES, CASES):
        assert (a.name, a.roots, a.links) == (b.name, b.roots, b.links)
        assert set(b.excluded) == set(a.excluded) | {STAT_EVALUATION}
    assert {c.roots for c in CASES[22:]} == {(STAT_EVALUATION,), (STAT_EVALUATION, EPISTEMIC), (STAT_EVALUATION, STAT_INFERENCE)}


def fixture(topic):
    """No real-world facts. Two reports, shared data and a novel method."""
    g = Graph(); n = Namespace(f'urn:effo:e6:{topic}:')
    def typ(name, cls): g.add((n[name], RDF.type, E[cls]))
    def link(s, p, o): g.add((n[s], E[p], n[o]))
    for name, cls in [('novel-method','AssessmentMethod'), ('model','ModelSpecification'),
                      ('evaluator','AssessmentMethod'), ('criterion','AssessmentMethod'),
                      ('dataset','StatisticalDataset'), ('condition','Proposition'),
                      ('benchmark','ModelSpecification'), ('claim','Proposition'),
                      ('shared-evidence','EvidenceItem'), ('shared-source','SourceVersion'),
                      ('uncertainty','UncertaintyDescription'), ('unknown','StatisticalEvaluation')]:
        typ(name, cls)
    link('shared-evidence','evidenceSource','shared-source')
    for k in ('a','b'):
        for name, cls in [('evaluation','StatisticalEvaluation'), ('assertion','AssertionRecord'),
                          ('provenance','ProvenanceRecord'), ('source','SourceVersion')]:
            typ(name+'-'+k, cls)
        for p, o in [('assessmentTarget','novel-method'), ('assessmentMethod','evaluator'),
                     ('statisticalEvaluationCriterion','criterion'), ('statisticalEvaluationDataset','dataset'),
                     ('statisticalEvaluationCondition','condition'), ('statisticalEvaluationReference','benchmark'),
                     ('statisticalEvaluationConclusionRecord','assertion-'+k), ('hasEvidence','shared-evidence')]:
            link('evaluation-'+k,p,o)
        link('assertion-'+k,'assertsContent','claim')
        link('assertion-'+k,'hasProvenance','provenance-'+k)
        link('provenance-'+k,'sourceVersion','source-'+k)
    link('assertion-a','stance','reported-support')
    link('assertion-b','stance','reported-challenge')
    link('uncertainty','uncertaintyTarget','evaluation-a')
    # The same evaluation vocabulary applies to a model as to a method.
    typ('model-evaluation','StatisticalEvaluation')
    link('model-evaluation','assessmentTarget','model')
    return g, n


@pytest.mark.parametrize('topic', ['unseen-credit-risk-method','unseen-climate-model','unseen-labour-market-estimator'])
def test_kg_retrieval_retains_conflicting_reports_and_provenance(topic):
    g,n = fixture(topic)
    rows = g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?evaluation ?stance ?source ?evidence WHERE {
          ?evaluation e:assessmentTarget ?target ; e:hasEvidence ?evidence ;
                      e:statisticalEvaluationConclusionRecord ?record .
          ?record e:assertsContent ?claim ; e:stance ?stance ;
                  e:hasProvenance/e:sourceVersion ?source .
        }''', initBindings={'target':n['novel-method'],'claim':n.claim})
    assert set(map(tuple,rows)) == {
        (n['evaluation-a'],n['reported-support'],n['source-a'],n['shared-evidence']),
        (n['evaluation-b'],n['reported-challenge'],n['source-b'],n['shared-evidence']),
    }
    assert (n['evaluation-a'], E.assessmentMethod, n.evaluator) in g
    assert (n['model-evaluation'], E.assessmentTarget, n.model) in g
    assert (n.uncertainty, E.uncertaintyTarget, n['evaluation-a']) in g
    assert not list(g.objects(n.unknown, E.statisticalEvaluationConclusionRecord))
    # These are explicit RDF retrieval checks; HermiT handles logical entailment separately.
    assert (n['evaluation-a'], RDF.type, E.Proposition) not in g
    assert not list(g.triples((None, OWL.sameAs, None)))


def schema_for_shacl():
    """Load actual named subclass axioms, not a hand-written substitute or RDFS closure."""
    g = Graph()
    for rel in ('ontology/foundations/entity.ttl','ontology/foundations/epistemology.ttl',
                'ontology/foundations/context.ttl'):
        for a,p,b in parse(ROOT/rel).triples((None,RDFS.subClassOf,None)):
            if isinstance(a,URIRef) and isinstance(b,URIRef): g.add((a,p,b))
    for a,p,b in parse(MODULE).triples((None,RDFS.subClassOf,None)):
        g.add((a,p,b))
    return g


def test_shacl_fixture_has_real_subclass_paths():
    g,n = fixture('schema')
    g += schema_for_shacl()
    assert (n.criterion,RDF.type,E.InformationContent) not in g
    assert E.InformationContent in set(g.objects(n.criterion,RDF.type/(RDFS.subClassOf*'*')))
    assert E.Entity in set(g.objects(n['novel-method'],RDF.type/(RDFS.subClassOf*'*')))


def validation_case(case):
    g,n = fixture('shacl')
    if case == 'partial':
        g = Graph(); g.add((n.unknown,RDF.type,E.StatisticalEvaluation))
    elif case == 'wrong-criterion':
        g.add((n.event,RDF.type,E.Occurrence)); g.set((n['evaluation-a'],E.statisticalEvaluationCriterion,n.event))
    elif case == 'wrong-dataset':
        g.set((n['evaluation-a'],E.statisticalEvaluationDataset,n.model))
    elif case == 'literal-reference':
        g.set((n['evaluation-a'],E.statisticalEvaluationReference,Literal('not a resource')))
    elif case == 'occurrence':
        g.add((n['evaluation-a'],RDF.type,E.Occurrence))
    elif case == 'wrong-conclusion':
        g.set((n['evaluation-a'],E.statisticalEvaluationConclusionRecord,n.claim))
    g += schema_for_shacl()
    return g


@pytest.mark.parametrize('case', ['complete','partial','wrong-criterion','wrong-dataset','literal-reference','occurrence','wrong-conclusion'])
def test_opt_in_shacl(case):
    from pyshacl import validate
    g = validation_case(case)
    before = set(g)
    ok,_,report = validate(g,shacl_graph=parse(SHAPES),inference='none',advanced=False)
    assert bool(ok) == (case in ('complete','partial')), str(report)
    assert set(g) == before
