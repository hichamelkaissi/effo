"""AP6: cross-module empirical evaluation; no new ontology vocabulary."""
from hashlib import sha1
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, Literal
from rdflib.collection import Collection

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
BASE = str(E) + 'ontology/'
ROOTS = (BASE+'domains/statistical-evaluation', BASE+'domains/statistical-inference',
         BASE+'domains/asset-pricing-intertemporal', BASE+'epistemic-evaluation')
PRICING = BASE+'domains/asset-pricing-mechanisms'


def fixture(finance):
    n = Namespace('urn:effo:ap6:' + ('market:' if finance else 'engineering:'))
    g = Graph()
    def t(s, c): g.add((s, RDF.type, c))
    def l(s, p, o): g.add((s, p, o))
    def label(s, text): l(s, RDFS.label, Literal(text, lang='en'))
    for model in (n.model_a, n.model_b): t(model, E.ModelSpecification)
    for proposition in (n.joint, n.component_a, n.component_b, n.quoted_claim): t(proposition, E.Proposition)
    label(n.component_a, 'Market efficiency under stated information' if finance else 'Sensor calibration valid')
    label(n.component_b, 'Benchmark expected-return model valid' if finance else 'Fatigue prediction model valid')
    for proposition, atom, subject, pred, obj in (
        (n.component_a, n.atom_a, n.subject, n.applicationPredicateA, n.condition_a),
        (n.component_b, n.atom_b, n.model_a, n.applicationPredicateB, n.condition_b),
        (n.quoted_claim, n.atom_quote, n.result, E.statisticalInferenceResultApplication, n.reported_run),
    ):
        t(atom, E.AtomicContent); l(proposition, E.hasExpression, atom)
        des = n[str(atom).rsplit(':',1)[-1]+'_designator']; t(des, E.RelationDesignator)
        l(atom,E.subjectResource,subject); l(atom,E.objectResource,obj); l(atom,E.predicateDesignator,des)
        l(des,E.predicateIRI,Literal(str(pred),datatype=XSD.anyURI)); l(des,E.predicateMode,E.ObjectMode); l(des,E.direction,E.Forward)
    t(n.conjunction, E.AndExpression); l(n.joint,E.hasExpression,n.conjunction)
    Collection(g,n.operand_list,[n.atom_a,n.atom_b]); l(n.conjunction,E.operands,n.operand_list)
    for role, component in ((n.role_a,n.component_a),(n.role_b,n.component_b)):
        t(role,E.ScientificRoleAssignment); l(role,E.roleContent,component); l(role,E.roleContext,n.model_a); l(role,E.scientificRole,E.AssumptionRole)
    t(n.procedure,E.StatisticalInference); l(n.procedure,E.statisticalInferenceHypothesis,n.joint)
    t(n.result,E.StatisticalInferenceResult); l(n.result,E.statisticalInferenceResultProcedure,n.procedure); l(n.result,E.statisticalInferenceResultAssertion,n.report_a)
    t(n.unknown_result,E.StatisticalInferenceResult)
    for report, claim, stance, provenance in ((n.report_a,n.joint,E.Denied,n.provenance_a),
            (n.report_b,n.joint,E.Affirmed,n.provenance_b),(n.quoted_report,n.quoted_claim,E.Denied,n.provenance_q)):
        t(report,E.AssertionRecord); l(report,E.assertsContent,claim); l(report,E.stance,stance)
        t(provenance,E.ProvenanceRecord); l(report,E.hasProvenance,provenance); l(provenance,E.sourceVersion,n.source)
    l(n.report_a,OWL.differentFrom,n.report_b)
    t(n.source,E.SourceVersion); t(n.shared,E.EvidenceItem); l(n.shared,E.evidenceSource,n.source)
    for evaluation, report, model, context in ((n.evaluation_a,n.report_a,n.model_a,n.context_a),
            (n.evaluation_b,n.report_b,n.model_b,n.context_b)):
        t(evaluation,E.StatisticalEvaluation); l(evaluation,E.assessmentTarget,n.joint)
        l(evaluation,E.statisticalEvaluationConclusionRecord,report); l(evaluation,E.hasEvidence,n.shared)
        t(context,E.EpistemicEvaluationContext); l(evaluation,E.epistemicContext,context); l(context,E.evaluationModel,model)
    for c in (n.component_a,n.component_b): l(n.evaluation_a,E.statisticalEvaluationCondition,c)
    t(n.dataset,E.StatisticalDataset); l(n.evaluation_a,E.statisticalEvaluationDataset,n.dataset)
    t(n.criterion,E.InformationContent); l(n.evaluation_a,E.statisticalEvaluationCriterion,n.criterion)
    t(n.defeater,E.DefeaterAssessment); l(n.defeater,E.defeaterTargetAssessment,n.evaluation_a)
    l(n.defeater,E.assessmentCaveat,Literal('Possible measurement or benchmark misspecification'))
    t(n.NovelMethod,OWL.Class); l(n.NovelMethod,RDFS.subClassOf,E.AssessmentMethod); t(n.method,n.NovelMethod)
    l(n.evaluation_a,E.assessmentMethod,n.method)
    t(n.relation,E.IntertemporalRelationSpecification); l(n.model_a,E.specificationComponent,n.relation)
    l(n.relation,E.intertemporalInformationBasis,n.source)
    if finance:
        t(n.market,E.Market); t(n.pricing_a,E.PricingMechanismRecord); t(n.pricing_b,E.PricingMechanismRecord)
        l(n.pricing_a,E.pricingMarket,n.market); l(n.pricing_a,E.mechanismSpecification,n.model_a)
        l(n.pricing_b,E.mechanismSpecification,n.model_b); l(n.pricing_a,E.competingMechanism,n.pricing_b)
        l(n.pricing_a,E.pricingAssessment,n.evaluation_a)
        for role in (n.role_a,n.role_b): l(n.pricing_a,E.mechanismAssumption,role)
    else:
        t(n.other_dataset,E.StatisticalDataset); l(n.evaluation_b,E.statisticalEvaluationDataset,n.other_dataset)
        t(n.benchmark,E.InformationContent); l(n.evaluation_b,E.statisticalEvaluationReference,n.benchmark)
    return g,n


@pytest.mark.parametrize('finance',[True,False])
def test_joint_hypothesis_structure_and_scope(finance):
    g,n=fixture(finance)
    rows=list(g.query('''SELECT ?joint ?component ?operand WHERE {
        ?procedure e:statisticalInferenceHypothesis ?joint . ?joint e:hasExpression ?conjunction .
        ?conjunction a e:AndExpression ; e:operands/rdf:rest*/rdf:first ?operand .
        ?component e:hasExpression ?operand .
        ?evaluation e:assessmentTarget ?joint ; e:statisticalEvaluationCondition ?component .
    }''',initNs={'e':E,'rdf':RDF}))
    assert set(map(tuple,rows))=={(n.joint,n.component_a,n.atom_a),(n.joint,n.component_b,n.atom_b)}
    assert list(Collection(g,n.operand_list))==[n.atom_a,n.atom_b]
    assert set(g.objects(n.report_a,E.assertsContent))=={n.joint}
    assert set(g.objects(n.report_b,E.assertsContent))=={n.joint}
    assert (n.report_a,E.stance,E.Denied) in g and (n.report_b,E.stance,E.Affirmed) in g
    assert set(g.objects(n.role_a,E.roleContext))=={n.model_a}
    assert set(g.objects(n.role_b,E.roleContext))=={n.model_a}


@pytest.mark.parametrize('finance',[True,False])
def test_attribution_evidence_and_defeater_retrieval(finance):
    g,n=fixture(finance)
    rows=list(g.query('''SELECT ?evaluation ?report ?stance ?source ?model WHERE {
      ?evaluation e:statisticalEvaluationConclusionRecord ?report ; e:hasEvidence ?item ; e:epistemicContext/e:evaluationModel ?model .
      ?report e:stance ?stance ; e:hasProvenance/e:sourceVersion ?source . ?item e:evidenceSource ?source .
    }''',initNs={'e':E}))
    assert set(map(tuple,rows))=={(n.evaluation_a,n.report_a,E.Denied,n.source,n.model_a),
                                 (n.evaluation_b,n.report_b,E.Affirmed,n.source,n.model_b)}
    assert set(g.objects(n.defeater,E.defeaterTargetAssessment))=={n.evaluation_a}
    assert set(g.objects(n.evaluation_a,E.assessmentMethod))=={n.method}
    assert (n.NovelMethod,RDFS.subClassOf,E.AssessmentMethod) in g
    if finance:
        assert (n.pricing_a,E.competingMechanism,n.pricing_b) in g
        assert set(g.objects(n.pricing_a,E.pricingAssessment))=={n.evaluation_a}
    else:
        assert not list(g.triples((None,RDF.type,E.Market)))
        assert set(g.objects(n.evaluation_b,E.statisticalEvaluationDataset))=={n.other_dataset}


@pytest.mark.parametrize('finance',[True,False])
def test_quoted_application_and_incomplete_graph_roundtrip(finance):
    g,n=fixture(finance)
    assert (n.result,E.statisticalInferenceResultApplication,n.reported_run) not in g
    assert (n.reported_run,RDF.type,E.ModelApplication) not in g
    assert not list(g.objects(n.unknown_result,E.statisticalInferenceResultApplication))
    assert (n.atom_quote,E.subjectResource,n.result) in g
    assert (n.atom_quote,E.objectResource,n.reported_run) in g
    des=g.value(n.atom_quote,E.predicateDesignator)
    assert g.value(des,E.predicateIRI)==Literal(str(E.statisticalInferenceResultApplication),datatype=XSD.anyURI)
    restored=Graph().parse(data=g.serialize(format='turtle'),format='turtle')
    from rdflib.compare import isomorphic
    assert isomorphic(g,restored)
    restored.add((n.result,E.statisticalInferenceResultApplication,n.reported_run))
    assert (n.result,E.statisticalInferenceResultApplication,n.reported_run) in restored
    assert (n.result,E.statisticalInferenceResultApplication,n.reported_run) not in g


def test_live_module_selection_and_vocabulary():
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    for finance in (True,False):
        roots=ROOTS+((PRICING,) if finance else ())
        entries=plan(modules,roots)
        expected={entry['iri'] for root in roots for entry in plan(modules,(root,))}
        assert {entry['iri'] for entry in entries}==expected
        assert len(entries)==len(expected)
        schema=Graph()
        for entry in entries: schema.parse(ROOT/entry['path'],format='turtle')
        assert ((E.Market,RDF.type,OWL.Class) in schema)==finance
        g,_=fixture(finance)
        for c in set(g.objects(None,RDF.type)):
            if str(c).startswith(str(E)): assert (c,RDF.type,OWL.Class) in schema,c
        for p in set(g.predicates()):
            if str(p).startswith(str(E)):
                assert any((p,RDF.type,k) in schema for k in (OWL.ObjectProperty,OWL.DatatypeProperty)),p
        assert (E.StatisticalEvaluation,RDFS.subClassOf,E.EvidenceAssessment) in schema
        assert (E.statisticalInferenceResultApplication,RDFS.range,E.ModelApplication) in schema
        assert (E.statisticalEvaluationCondition,RDFS.range,E.Proposition) in schema
        assert (E.defeaterTargetAssessment,RDFS.range,E.EvidenceAssessment) in schema
        assert (E.statisticalEvaluationConclusionRecord,RDFS.range,E.AssertionRecord) in schema
    for root in ROOTS:
        assert PRICING not in {entry['iri'] for entry in plan(modules,(root,))}
    assert not set(ROOTS)&{entry['iri'] for entry in plan(modules,(PRICING,))}


def test_ap6_preserves_previous_evidence_and_adapters():
    archive=ROOT/'docs/validation/archive/asset-pricing-ap6/pre-integration'
    expected={
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'2d5a47c034509717cf48820632efb91681a88c8e',
        'tests/test_unified_evidence.py':'5813b13a200d3d5576a7d6bd66fafbbd7dc42a56',
        'docs/validation/owl-pass-contract.json':'ea0c29d45a97e5d572b9034608a1e5da04a6a72b',
    }
    for path,digest in expected.items():
        raw=(archive/(path+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==digest,path
    old=json.loads((archive/'docs/validation/owl-pass-contract.json.txt').read_text())
    new=json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    entries=new['expected_pass_entries']
    assert entries[:258]==migrated_owl_pass_entries(ROOT, old['expected_pass_entries']) and len(entries)==len(set(entries))>=262
    assert new['question_controls']==old['question_controls']
    assert new['requirement_controls']==old['requirement_controls']
    java=(ROOT/'tools/owl-validation/src/main/java/org/effo/validation/AssetPricingAP6Checks.java').read_text()
    for label in entries[258:262]:
        assert label.startswith('AP6: ') and java.count('"PASS: '+label+'"')==1
    adapter=(ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text()
    assert adapter.count('AssetPricingAP6Checks.run(')==1
