"""AP7: bounded cross-domain competencies and review of optional asset-pricing modules."""
from hashlib import sha1
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, SH
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
BASE = str(E) + 'ontology/'
AP = tuple(BASE+'domains/asset-pricing-'+name for name in ('payoffs','portfolio','mechanisms','intertemporal'))
NONFINANCE = (AP[-1], BASE+'domains/statistical-estimation', BASE+'domains/statistical-evaluation', BASE+'epistemic-evaluation')
FINANCE = NONFINANCE + AP[:3] + (BASE+'profiles/effo-financial-networks',)
FIXTURE = ROOT/'tests/fixtures/asset-pricing/ap7-competencies.tsv'


def rows(scenario):
    result = []
    for line in FIXTURE.read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        scope, op, subject, predicate, obj = line.split('\t')
        assert scope in {'finance','engineering'}
        assert op in {'type','link','subclass','different'}
        if scope == scenario:
            result.append((op,subject,predicate,obj))
    assert result
    return result


def fixture(scenario):
    n = Namespace('urn:effo:ap7:'+scenario+':')
    g = Graph()
    def ind(name): return E[name[2:]] if name.startswith('e:') else n[name]
    def cls(name): return n[name[6:]] if name.startswith('local:') else E[name]
    for op,s,p,o in rows(scenario):
        if op == 'link': g.add((ind(s), E[p], ind(o)))
        elif op == 'type': g.add((ind(s), RDF.type, cls(p)))
        elif op == 'different': g.add((ind(s), OWL.differentFrom, ind(o)))
        else:
            assert s.startswith('local:')
            g.add((cls(s), RDF.type, OWL.Class)); g.add((cls(s), RDFS.subClassOf, cls(p)))
    return g,n


def test_financial_network_valuation_estimation_join():
    g,n = fixture('finance')
    q = '''SELECT ?entry ?bank ?creditor ?payoff ?valuation ?estimate ?source WHERE {
      ?portfolio e:portfolioComponent/e:allocationSubject ?entry .
      ?entry e:financialNetworkLiabilityEntryDebtor ?bank ; e:financialNetworkLiabilityEntryCreditor ?creditor ; e:financialNetworkLiabilityEntryScheduledFlow ?flow ; e:financialNetworkLiabilityEntrySource ?source .
      ?payoff e:payoffSubject ?entry ; e:payoffContractualFlow ?flow .
      ?valuation e:valuationPayoff ?payoff ; e:valuationSpecification ?model .
      ?model e:specificationComponent ?temporal .
      ?temporal e:intertemporalSubject ?payoff ; e:intertemporalInformationBasis ?source .
      ?estimate e:statisticalEstimateEstimand/e:statisticalEstimandDefinition ?return .
      ?return e:returnSubject ?portfolio .
    }'''
    assert list(map(tuple,g.query(q,initNs={'e':E}))) == [(n.entry,n.bank,n.counterparty,n.payoff,n.valuation,n.estimate,n.source)]
    assert not list(g.objects(n.flow,E.cashFlowRelatedPayment))
    assert not list(g.objects(n.unknown,E.portfolioComponent))


def test_competing_attributed_evaluations_and_local_defeater():
    g,n = fixture('finance')
    q = '''SELECT ?evaluation ?report ?stance ?source WHERE {
      ?evaluation e:statisticalEvaluationConclusionRecord ?report .
      ?report e:assertsContent ?claim ; e:stance ?stance ; e:hasProvenance/e:sourceVersion ?source .
    }'''
    assert set(map(tuple,g.query(q,initNs={'e':E}))) == {
        (n.assessment,n.report,E.Affirmed,n.source),
        (n['other-assessment'],n.report2,E.Denied,n.source)}
    assert set(g.objects(n.defeater,E.defeaterTargetAssessment)) == {n.assessment}
    assert (n.NovelPricing,RDFS.subClassOf,E.PricingMechanismRecord) in g
    assert (n.report,OWL.differentFrom,n.report2) in g


def test_nonfinancial_transition_and_missing_target():
    g,n = fixture('engineering')
    assert (n.NovelTransition,RDFS.subClassOf,E.IntertemporalRelationSpecification) in g
    assert (n.relation,E.intertemporalOrigin,n['index']) in g
    assert (n.estimand,E.statisticalEstimandDefinition,n.relation) in g
    assert not list(g.objects(n.relation,E.intertemporalTarget))
    assert not list(g.objects(n.source,E.hasAvailability))
    # This is an explicit-graph check, not a proof of non-entailment.
    extended = Graph(); extended += g
    extended.add((n.relation,E.intertemporalTarget,n.later))
    assert (n.relation,E.intertemporalTarget,n.later) not in g
    assert not list(extended.objects(n.unknown,E.intertemporalTarget))


@pytest.mark.parametrize('scenario',['finance','engineering'])
def test_fixture_roundtrip_and_application_local_extensions(scenario):
    g,n = fixture(scenario)
    assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))
    for c in g.subjects(RDF.type,OWL.Class):
        assert str(c).startswith(str(n))
    assert not list(g.triples((None,RDF.type,OWL.Ontology)))


@pytest.mark.parametrize('name',['payoffs','portfolio','mechanisms','intertemporal'])
def test_optional_asset_pricing_semantics(name):
    stem='asset-pricing-'+name
    g=Graph().parse(ROOT/'ontology/domains/asset-pricing'/f'{stem}.ttl',format='turtle')
    shapes=Graph().parse(ROOT/'constraints/domains/asset-pricing'/f'{stem}-structural.ttl',format='turtle')
    # Scope these checks to the current optional modules, not every EFFO domain.
    assert not list(g.subjects(RDF.type,OWL.Restriction))
    for predicate in (OWL.hasKey,OWL.propertyChainAxiom,OWL.oneOf):
        assert not list(g.triples((None,predicate,None)))
    for kind in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty):
        assert not list(g.subjects(RDF.type,kind))
    for predicate in (SH.minCount,SH.maxCount,SH.closed,SH['in'],SH.hasValue):
        assert not list(shapes.triples((None,predicate,None)))
    for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        for term in g.subjects(RDF.type,kind):
            assert list(g.objects(term,RDFS.label)) and list(g.objects(term,RDFS.comment))


def test_live_module_selection_and_shared_fixture_declarations():
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    for root in AP:
        assert not (set(AP)-{root}) & {x['iri'] for x in plan(modules,(root,))}
    for scenario,roots in [('finance',FINANCE),('engineering',NONFINANCE)]:
        entries=plan(modules,roots)
        expected={x['iri'] for root in roots for x in plan(modules,(root,))}
        assert len(entries)==len(expected) and {x['iri'] for x in entries}==expected
        schema=Graph()
        for entry in entries: schema.parse(ROOT/entry['path'],format='turtle')
        for op,s,p,o in rows(scenario):
            if op=='link':
                assert (E[p],RDF.type,OWL.ObjectProperty) in schema,p
                if o.startswith('e:'): assert (E[o[2:]],RDF.type,OWL.NamedIndividual) in schema,o
            elif op in {'type','subclass'} and not p.startswith('local:'):
                assert (E[p],RDF.type,OWL.Class) in schema,p
        for c in (E.Market,E.FinancialInstrument):
            assert ((c,RDF.type,OWL.Class) in schema)==(scenario=='finance')
        if scenario=='engineering':
            assert not any('/ontology/core/' in x['iri'] for x in entries)


def test_ap7_preserves_ap6_evidence_and_records_adapter_baselines():
    archive=ROOT/'docs/validation/archive/asset-pricing-ap7/pre-integration'
    expected={
        'tools/owl-validation/src/main/java/org/effo/validation/AssetPricingAP6Checks.java':'899035804489cc7a419a27e49962178b2a67de2c',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'cc9482c703c03f3b4bee12c2da85795b1532af44',
        'tests/test_unified_evidence.py':'1c85528d1ea6fbb50f88f8fa700c4e19b99dd769',
        'docs/validation/owl-pass-contract.json':'44081cf457897369ac2dbf959cf536002a0e4910',
    }
    for path,digest in expected.items():
        raw=(archive/(path+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==digest,path
    old=json.loads((archive/'docs/validation/owl-pass-contract.json.txt').read_text())
    new=json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    entries=new['expected_pass_entries']
    assert entries[:262]==migrated_owl_pass_entries(ROOT, old['expected_pass_entries']) and len(entries)==len(set(entries))>=266
    assert new['question_controls']==old['question_controls']
    assert new['requirement_controls']==old['requirement_controls']
    java=ROOT/'tools/owl-validation/src/main/java/org/effo/validation'
    source=(java/'AssetPricingAP7Checks.java').read_text()
    for label in entries[262:266]:
        assert label.startswith('AP7: ') and source.count('"PASS: '+label+'"')==1
    adapter=(java/'SpecialisedProfileChecks.java').read_text()
    assert adapter.count('AssetPricingAP6Checks.run(')==1
    assert adapter.count('AssetPricingAP7Checks.run(')==1
