import json
import pytest
from rdflib import Namespace,RDF,RDFS,OWL,URIRef,Literal,XSD,Graph
from rdflib.compare import isomorphic
from scripts.validate_core_measurement import E,ROOT,MODULE,measurement_closure,schema_graph,validate
from scripts.validate_expressions import parse
from scripts.validate_quantities import read_quantity
F=Namespace(str(E)+'fixture/core/measurement/')
def data():return parse(ROOT/'tests/fixtures/core_measurement_positive.ttl')
def test_measurement_closure_registry():
    lock=measurement_closure();assert len(lock['modules'])==12
    g=parse(ROOT/MODULE);rows=json.loads((ROOT/'registry/core/measurement-terms.json').read_text())['terms'];ids={URIRef(x['iri']) for x in rows}
    assert len(ids)==len(rows)==44
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,k)}
    for x in lock['modules'].values():
        if x['path']!=MODULE:assert not ids & set(parse(ROOT/x['path']).subjects())
    for row in rows:assert str(g.value(URIRef(row['iri']),RDFS.comment))==row['definition']
def test_ecq023():
    g=data();validate(g)
    assert read_quantity(g,g.value(F.stock,E.measurementAmount))[2]==100
    assert read_quantity(g,g.value(F.flow,E.measurementAmount))[2]==20
    assert float(g.value(F.rate,E.rateMagnitude))==5
    assert float(g.value(F.ratio,E.ratioMagnitude))==.2
    assert len({F.stock,F.flow,F.rate,F.ratio})==4

def test_ecq024():
    g=data();g.add((F.consolidation,E.aggregationComponent,F.flow))
    with pytest.raises(ValueError,match='temporal measurement categories'):validate(g)
def test_ecq025():
    g=data();validate(g)
    assert set(g.objects(F.consolidation,E.aggregationComponent))=={F.stock,F.stockB}
    assert read_quantity(g,g.value(F.total,E.measurementAmount))[2]==130
    assert g.value(F.consolidation,E.aggregationScope)==F.scope
    assert g.value(F.consolidation,E.aggregationMethod)==F.method
    assert read_quantity(g,g.value(F.elimination,E.eliminationAmount))[2]==20

def test_ecq026():
    g=data();g.set((F.q50,E.quantityUnit,E.USD))
    with pytest.raises(ValueError,match='currencies'):validate(g)
    g=data();g.remove((F.consolidation,None,None));g.remove((F.total,None,None));validate(g)
    assert not list(g.subjects(RDF.type,E.AggregationRecord))
    assert not list(g.subjects(E.aggregationResult,None))
def test_ecq037():
    g=data();validate(g)
    assert g.value(F.recognitionA,E.recognitionSubject)==g.value(F.recognitionB,E.recognitionSubject)==F.resource
    assert g.value(F.recognitionA,E.recognitionFramework)!=g.value(F.recognitionB,E.recognitionFramework)
def test_ecq038():
    g=data();validate(g);assert not list(g.subjects(RDF.type,E.OwnershipRight))
    g.add((F.recognitionA,RDF.type,E.OwnershipRight))
    with pytest.raises(ValueError,match='categories'):validate(g)
def test_reconciliation():
    g=data();validate(g);assert read_quantity(g,g.value(F.closing,E.measurementAmount))[2]==115

def mutate(g,defect):
    if defect=='missing_basis':g.remove((F.stock,E.measurementBasis,None))
    elif defect=='untyped_stock':g.remove((F.stock,RDF.type,E.StockMeasurement))
    elif defect=='mixed_category':g.add((F.stock,RDF.type,E.FlowMeasurement))
    elif defect=='wrong_stock_time':g.set((F.stock,E.measurementTime,F.period))
    elif defect=='wrong_rate':g.set((F.rate,E.rateMagnitude,Literal('6.0',datatype=XSD.decimal)))
    elif defect=='wrong_months':g.set((F.rate,E.rateCalendarMonths,Literal(5,datatype=XSD.positiveInteger)))
    elif defect=='wrong_ratio':g.set((F.ratio,E.ratioMagnitude,Literal('0.3',datatype=XSD.decimal)))
    elif defect=='zero_denominator':g.set((F.q100,E.quantityNumber,Literal('0.0',datatype=XSD.decimal)))
    elif defect=='wrong_total':g.set((F.q130,E.quantityNumber,Literal('150.0',datatype=XSD.decimal)))
    elif defect=='repeat_subject':g.set((F.stockB,E.measurementSubject,F.a))
    elif defect=='missing_elimination':g.remove((F.consolidation,E.consolidationElimination,None))
    elif defect=='wrong_elimination':g.set((F.elimination,E.eliminationComponent,F.ratioNum))
    elif defect=='wrong_closing':g.set((F.q115,E.quantityNumber,Literal('120.0',datatype=XSD.decimal)))
    elif defect=='double_adjustment':g.add((F.reconciliation,E.reconciliationFlow,F.adjustment))
    elif defect=='wrong_period':g.set((F.closing,E.measurementTime,F.t0))
    elif defect=='missing_framework':g.remove((F.recognitionA,E.recognitionFramework,None))
    elif defect=='ownership':g.add((F.recognitionA,RDF.type,E.OwnershipRight))
    elif defect=='nominal_real':g.add((F.stock,RDF.type,E.NominalMeasurement));g.add((F.stock,RDF.type,E.RealMeasurement))
    return g
@pytest.mark.parametrize('defect',['missing_basis','untyped_stock','mixed_category','wrong_stock_time','wrong_rate','wrong_months','wrong_ratio','zero_denominator','wrong_total','repeat_subject','missing_elimination','wrong_elimination','wrong_closing','double_adjustment','wrong_period','missing_framework','ownership','nominal_real'])
def test_measurement_rejects(defect):
    with pytest.raises(ValueError):validate(mutate(data(),defect))
@pytest.mark.parametrize('defect',['none','missing_basis','untyped_stock','mixed_category','missing_elimination','missing_framework','ownership'])
def test_measurement_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=mutate(data(),defect)
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/measurement.ttl'),inference='none')
    assert conforms==(defect=='none')
@pytest.mark.parametrize('path',[MODULE,'constraints/core/measurement.ttl','tests/fixtures/core_measurement_positive.ttl'])
def test_measurement_roundtrip(path):
    g=parse(ROOT/path);assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))
