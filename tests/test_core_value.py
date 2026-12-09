import json
import pytest
from rdflib import Namespace,RDF,RDFS,OWL,URIRef,Literal,XSD
from scripts.validate_core_value import E,ROOT,MODULE,value_closure,schema_graph,validate
from scripts.validate_expressions import parse
from scripts.validate_quantities import read_quantity,add
from scripts.validate_core_rights import rights_closure
F=Namespace(str(E)+'fixture/core/value/')
def data():return parse(ROOT/'tests/fixtures/core_value_positive.ttl')
def test_value_closure_registry():
    lock=value_closure();assert len(lock['modules'])==8
    g=parse(ROOT/MODULE);rows=json.loads((ROOT/'registry/core/value-money-terms.json').read_text())['terms'];ids={URIRef(x['iri']) for x in rows}
    assert len(ids)==len(rows)==21
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,k)}
    for x in rights_closure()['modules'].values():assert not ids & set(parse(ROOT/x['path']).subjects())
    for row in rows:assert str(g.value(URIRef(row['iri']),RDFS.comment))==row['definition']
def test_ecq017():
    g=data();validate(g)
    for n,c,v in [(F.quote,E.QuotedPriceRecord,105),(F.trade,E.TransactionPriceRecord,100),(F.cost,E.IncurredCostRecord,80)]:
        assert (n,RDF.type,c) in g and read_quantity(g,g.value(n,E.monetaryValue))[2]==v
    assert g.value(F.utility,E.utilityScore).toPython()==3.5 and g.value(F.utility,E.monetaryValue) is None
    assert g.value(F.trade,E.priceExchangeOccurrence)==F.exchange

def test_ecq019():
    g=data();validate(g)
    rows=g.query('PREFIX e: <https://w3id.org/effo/> SELECT ?record ?method ?amount WHERE { ?record a e:ValuationRecord ; e:valueSubject <https://w3id.org/effo/fixture/core/value/asset> ; e:valueTime <https://w3id.org/effo/fixture/core/value/time> ; e:valuationMethod ?method ; e:monetaryValue ?q . ?q e:quantityNumber ?amount . }')
    assert {(a,b,c.toPython()) for a,b,c in rows}=={(F.v1,F.method1,110),(F.v2,F.method2,95)}
def test_currency_boundary():
    g=data();g.set((F.q95,E.quantityUnit,E.USD));validate(g)
    with pytest.raises(ValueError):add(g,F.q110,F.q95,E.GBP)
def test_signed_amount():
    g=data();g.set((F.q105,E.quantityNumber,Literal('-5',datatype=XSD.decimal)));validate(g)
@pytest.mark.parametrize('defect',['currency','basis','date','unknown_date','method','method_version','wrong_kind','utility_money','cost_price','quote_trade','missing_exchange','missing_alternative','untyped','duplicate','fake_subclass','self','bad_utility'])
def test_value_rejects(defect):
    g=data()
    if defect=='currency':g.remove((F.q110,E.quantityUnit,None))
    elif defect=='basis':g.remove((F.v1,E.valueBasis,None))
    elif defect=='date':g.remove((F.v1,E.valueTime,None))
    elif defect=='unknown_date':g.remove((F.time,None,None));g.add((F.time,RDF.type,E.TemporalContext));g.add((F.time,E.qualificationState,E.Unknown))
    elif defect=='method':g.remove((F.v1,E.valuationMethod,None))
    elif defect=='method_version':g.remove((F.method1,E.methodVersion,None))
    elif defect=='wrong_kind':g.set((F.q110,E.quantityKind,E.Probability));g.set((F.q110,E.quantityUnit,E.PureRatio))
    elif defect=='utility_money':g.add((F.utility,E.monetaryValue,F.q105))
    elif defect=='cost_price':g.add((F.cost,RDF.type,E.PriceRecord))
    elif defect=='quote_trade':g.add((F.quote,RDF.type,E.TransactionPriceRecord))
    elif defect=='missing_exchange':g.remove((F.trade,E.priceExchangeOccurrence,None))
    elif defect=='missing_alternative':g.remove((F.opportunity,E.forgoneAlternative,None))
    elif defect=='untyped':g.remove((F.v1,RDF.type,None))
    elif defect=='duplicate':g.add((F.v1,E.monetaryValue,F.q95))
    elif defect=='fake_subclass':g.set((F.v1,RDF.type,F.fake));g.add((F.fake,RDFS.subClassOf,E.ValuationRecord))
    elif defect=='self':g.set((F.v1,E.valueSubject,F.v1))
    elif defect=='bad_utility':g.set((F.utility,E.utilityScore,Literal('3.5')))
    with pytest.raises(ValueError):validate(g)
@pytest.mark.parametrize('defect',['none','currency','basis','date','utility_money','cost_price'])
def test_value_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=data()
    if defect=='currency':g.remove((F.q110,E.quantityUnit,None))
    elif defect=='basis':g.remove((F.v1,E.valueBasis,None))
    elif defect=='date':g.remove((F.v1,E.valueTime,None))
    elif defect=='utility_money':g.add((F.utility,E.monetaryValue,F.q105))
    elif defect=='cost_price':g.add((F.cost,RDF.type,E.PriceRecord))
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/value-money.ttl'),inference='none')
    assert conforms==(defect=='none')
