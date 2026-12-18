"""E4 competency tests. All instance data are synthetic; no empirical claims."""
from pathlib import Path
from hashlib import sha1
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import SH
import pytest

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
N = Namespace('urn:effo:e4:synthetic:')
IRI = E['ontology/domains/statistical-inference']
FOUNDATION = E['ontology/effo']
MODULE = ROOT/'ontology/domains/statistics/statistical-inference.ttl'
SHAPES = ROOT/'constraints/domains/statistics/statistical-inference-structural.ttl'
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def parse(p):
    return Graph().parse(p, format='turtle')


def terms(g):
    return set().union(*(set(g.subjects(RDF.type,k)) for k in KINDS))


def test_minimal_ontology_and_epistemic_boundary():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type,OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI,OWL.imports)) == {FOUNDATION}
    assert set(g.objects(IRI,OWL.versionIRI)) == {E['ontology/domains/statistical-inference/0.1.0-alpha.1']}
    assert set(g.subjects(RDF.type,OWL.Class)) == {E.StatisticalInferenceResult}
    assert len(set(g.subjects(RDF.type,OWL.ObjectProperty))) == 9
    assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))
    assert (E.StatisticalInferenceResult,RDFS.subClassOf,E.InformationContent) in g
    assert (E.StatisticalInferenceResult,OWL.disjointWith,E.Occurrence) in g
    for term in terms(g):
        assert (term,RDFS.label,None) in g and (term,RDFS.comment,None) in g
    for p in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,
              OWL.hasKey,OWL.someValuesFrom,OWL.allValuesFrom,OWL.cardinality,
              OWL.minCardinality,OWL.maxCardinality,OWL.qualifiedCardinality):
        assert not list(g.triples((None,p,None)))
    for kind in (OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty):
        assert not list(g.subjects(RDF.type,kind))


def test_structural_profile_covers_present_links_without_closing_world():
    g,s = parse(MODULE),parse(SHAPES)
    for p in (SH.minCount,SH.maxCount,SH.closed,SH['in'],SH.rule,SH.construct,SH.select):
        assert not list(s.triples((None,p,None)))
    for p in g.subjects(RDF.type,OWL.ObjectProperty):
        d,r = g.value(p,RDFS.domain),g.value(p,RDFS.range)
        assert any((shape,SH.targetClass,d) in s and (prop,SH.path,p) in s and
                   (prop,SH['class'],r) in s and (prop,SH.nodeKind,SH.BlankNodeOrIRI) in s
                   for shape,prop in s.subject_objects(SH.property)),p


def test_live_imports_and_no_duplicate_vocabulary():
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    def select(*roots): return {x['iri'] for x in plan(modules,tuple(map(str,roots)))}
    base=select(FOUNDATION)
    assert len(base)==5 and select(IRI)==base|{str(IRI)}
    assert modules[str(IRI)]['imports']==[str(FOUNDATION)]
    new=terms(parse(MODULE))
    for iri,entry in modules.items():
        if iri!=str(IRI): assert not new & terms(parse(ROOT/entry['path'])),iri
    for other in (E['ontology/domains/statistical-data'],E['ontology/domains/statistical-estimation'],
                  E['ontology/epistemic-evaluation'],E['ontology/profiles/effo-financial-networks']):
        assert str(other) not in select(IRI)
        assert str(IRI) not in select(other)
        assert select(IRI,other)==select(IRI)|select(other)


def test_archived_e3_sources_are_exact():
    expected={
      'scripts/plan_modular_competencies.py':'d94c0e5c31f2ad31e0a45880ef697e195393be6b',
      'tests/test_unified_evidence.py':'80e55ad032d7c4f5725182fa65ce69a582578394',
      'docs/validation/owl-pass-contract.json':'32455ed4fda2d230c06e2356a17d7d406ede5c5b',
      'tests/test_statistical_estimation_e3.py':'89b8f7cd139f7dc107a9d1bd4f2bda39b057f6ba',
      'tests/test_specialised_reasoning_closure.py':'1e801c80852fac351cafdc45f9f14091813eafa9',
      'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'34170780f7aa8a87cc343646f17dd6bf90b2d299',
    }
    for rel,h in expected.items():
        raw=(ROOT/'docs/validation/archive/statistics-e4/pre-integration'/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==h,rel
        # Keep immutable archive keys and digests, resolving only live paths.
        current_rel = {
            'tests/test_statistical_estimation_e3.py':
                'tests/domains/statistics/test_statistical_estimation_e3.py',
        }.get(rel, rel)
        assert raw!=(ROOT/current_rel).read_bytes()


def test_existing_competencies_retained_and_new_cases_optional():
    from scripts.plan_modular_competencies import E4_CASES as CASES,E3_CASES,STAT_INFERENCE,STAT_ESTIMATION,EPISTEMIC
    assert len(E3_CASES)==16 and len(CASES)==19
    assert len({c.name for c in CASES})==19
    for old,new in zip(E3_CASES,CASES):
        assert (old.name,old.roots,old.links)==(new.name,new.roots,new.links)
        assert set(new.excluded)==set(old.excluded)|{STAT_INFERENCE}
    assert {c.roots for c in CASES[16:]}=={(STAT_INFERENCE,), (STAT_INFERENCE,STAT_ESTIMATION), (STAT_INFERENCE,EPISTEMIC)}


def fixture(topic):
    g=Graph(); n=lambda name:N[f'{topic}:{name}']
    def typ(name,cls):g.add((n(name),RDF.type,E[cls]))
    def link(s,p,o):g.add((n(s),E[p],n(o)))
    for name,cls in [('hypothesis','Proposition'),('dataset','StatisticalDataset'),
                     ('source-a','SourceVersion'),('source-b','SourceVersion'),
                     ('run-a','ModelApplication'),('new-method','AssessmentMethod'),
                     ('unknown','StatisticalInferenceResult')]:typ(name,cls)
    # An unregistered method is a resource, not a new ontology class.
    for k in ('a','b'):
        for name,cls in [('procedure','StatisticalInference'),('result','StatisticalInferenceResult'),
                         ('assertion','AssertionRecord'),('output','InformationContent'),
                         ('uncertainty','UncertaintyDescription'),('uncertainty-output','InformationContent'),
                         ('assessment','EvidenceAssessment'),('evidence','EvidenceItem')]:typ(name+'-'+k,cls)
        for s,p,o in [('procedure-'+k,'statisticalInferenceHypothesis','hypothesis'),
                      ('procedure-'+k,'inferenceDataset','dataset'),('procedure-'+k,'inferenceMethod','new-method'),
                      ('result-'+k,'statisticalInferenceResultProcedure','procedure-'+k),('result-'+k,'statisticalInferenceResultAssertion','assertion-'+k),
                      ('assertion-'+k,'assertsContent','hypothesis'),('result-'+k,'statisticalInferenceResultRepresentation','output-'+k),
                      ('result-'+k,'statisticalInferenceResultSource','source-'+k),('uncertainty-'+k,'uncertaintyTarget','result-'+k),
                      ('uncertainty-'+k,'uncertaintyDescriptionProcedure','procedure-'+k),
                      ('uncertainty-'+k,'uncertaintyDescriptionRepresentation','uncertainty-output-'+k),
                      ('uncertainty-'+k,'uncertaintyDescriptionSource','source-'+k),
                      ('assessment-'+k,'assessmentTarget','result-'+k),('assessment-'+k,'hasEvidence','evidence-'+k),
                      ('evidence-'+k,'evidenceSource','source-a')]:link(s,p,o)
    # Open, source-local result designations; no universal truth or method enumeration.
    link('assertion-a','stance','reported-support');link('assertion-b','stance','reported-challenge')
    link('result-a','statisticalInferenceResultApplication','run-a')
    return g,n


@pytest.mark.parametrize('topic',['unseen-liquidity-forecast','unseen-material-fatigue-study','unseen-labour-market-survey'])
def test_unseen_method_competing_reports_and_shared_evidence(topic):
    g,n=fixture(topic);before=set(g)
    rows=list(g.query('''PREFIX e: <https://w3id.org/effo/>
      SELECT ?result ?stance ?source ?uncertainty ?run ?evidenceSource WHERE {
        ?result e:statisticalInferenceResultProcedure ?procedure ; e:statisticalInferenceResultAssertion ?assertion ; e:statisticalInferenceResultSource ?source .
        ?procedure e:statisticalInferenceHypothesis ?hypothesis ; e:inferenceMethod ?method .
        ?assertion e:assertsContent ?hypothesis ; e:stance ?stance .
        ?uncertainty e:uncertaintyTarget ?result ; e:uncertaintyDescriptionProcedure ?procedure .
        ?assessment e:assessmentTarget ?result ; e:hasEvidence/e:evidenceSource ?evidenceSource .
        OPTIONAL { ?result e:statisticalInferenceResultApplication ?run }
      }''',initBindings={'hypothesis':n('hypothesis'),'method':n('new-method')}))
    assert set(map(tuple,rows))=={
        (n('result-a'),n('reported-support'),n('source-a'),n('uncertainty-a'),n('run-a'),n('source-a')),
        (n('result-b'),n('reported-challenge'),n('source-b'),n('uncertainty-b'),None,n('source-a'))}
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.subjects(RDF.type,OWL.Class))
    assert not list(g.objects(n('unknown'),E.statisticalInferenceResultProcedure))
    assert set(g)==before
    # Retrieval of recorded claims is not truth verification or formal non-entailment.


@pytest.mark.parametrize('case',['complete','partial','wrong-hypothesis','wrong-source','wrong-uncertainty','result-as-occurrence','wrong-application'])
def test_pyshacl_optional_profile(case):
    from pyshacl import validate
    g,n=fixture('shacl')
    if case=='partial':
        g=Graph();g.add((n('unknown'),RDF.type,E.StatisticalInferenceResult))
        g.add((n('u'),RDF.type,E.UncertaintyDescription))
    elif case=='wrong-hypothesis':g.set((n('procedure-a'),E.statisticalInferenceHypothesis,n('dataset')))
    elif case=='wrong-source':g.set((n('result-a'),E.statisticalInferenceResultSource,Literal('publisher')))
    elif case=='wrong-uncertainty':g.set((n('uncertainty-a'),E.uncertaintyDescriptionRepresentation,n('run-a')))
    elif case=='result-as-occurrence':g.add((n('result-a'),RDF.type,E.Occurrence))
    elif case=='wrong-application':g.set((n('result-a'),E.statisticalInferenceResultApplication,n('procedure-a')))
    before=set(g)
    ok,_,report=validate(g,shacl_graph=parse(SHAPES),inference='none',advanced=False)
    assert bool(ok)==(case in ('complete','partial')),str(report)
    assert set(g)==before
