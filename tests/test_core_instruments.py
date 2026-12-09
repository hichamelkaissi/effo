import json
import pytest
from rdflib import Namespace,RDF,RDFS,OWL,URIRef,Literal,XSD,Graph
from rdflib.compare import isomorphic
from scripts.validate_core_instruments import E,ROOT,MODULE,instruments_closure,schema_graph,validate
from scripts.validate_expressions import parse
from scripts.validate_quantities import read_quantity
F=Namespace(str(E)+'fixture/core/instruments/')
def data():return parse(ROOT/'tests/fixtures/core_instruments_positive.ttl')
def test_instruments_closure_registry():
    lock=instruments_closure();assert len(lock['modules'])==11
    g=parse(ROOT/MODULE);rows=json.loads((ROOT/'registry/core/financial-instruments-terms.json').read_text())['terms'];ids={URIRef(x['iri']) for x in rows}
    assert len(ids)==len(rows)==57
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.NamedIndividual) for s in g.subjects(RDF.type,k)}
    for x in lock['modules'].values():
        if x['path']!=MODULE:assert not ids & set(parse(ROOT/x['path']).subjects())
    for row in rows:assert str(g.value(URIRef(row['iri']),RDFS.comment))==row['definition']
def test_ecq021():
    g=data();validate(g)
    assert g.value(F.instrument,E.instrumentTerms)==F.terms and g.value(F.scheduled,E.cashFlowInstrument)==F.instrument
    assert g.value(F.scheduled,E.cashFlowRelatedPayment)==F.payment and g.value(F.valuation,E.valueSubject)==F.asset
    assert g.value(F.asset,E.positionInstrument)==g.value(F.liability,E.positionInstrument)==F.instrument
    assert read_quantity(g,g.value(F.scheduled,E.cashFlowAmount))[2]==100 and read_quantity(g,g.value(F.payment,E.paymentAmount))[2]==40
    assert len({F.instrument,F.terms,F.scheduled,F.payment,F.valuation,F.asset,F.liability})==7
    assert g.value(F.asset,E.positionClaim)==F.claim and g.value(F.liability,E.positionObligation)==F.duty

def test_ecq022():
    g=data();validate(g)
    assert set(g.subjects(RDF.type,E.PaymentActivity))=={F.payment}
    assert not list(g.objects(F.unlinkedSchedule,E.cashFlowRelatedPayment))
    assert not list(g.objects(F.contingent,E.cashFlowRelatedPayment))
    # Missing observed payment is not proof of nonpayment.
    assert (F.scheduled,RDF.type,E.PaymentActivity) not in g

def test_ecq031():
    g=data();validate(g)
    assert g.value(F.exposure,E.exposurePosition)==F.asset and g.value(F.vulnerability,E.vulnerabilityTarget)==F.asset
    assert g.value(F.event,E.lossEventPosition)==F.asset and g.value(F.risk,E.riskExposure)==F.exposure
    assert g.value(F.uncertainty,E.uncertaintyTarget)==F.risk and g.value(F.loss,E.realisedLossEvent)==F.event
    assert len({F.exposure,F.vulnerability,F.event,F.risk,F.uncertainty,F.loss,F.potential})==7

def test_ecq032():
    g=data();validate(g)
    rows=[read_quantity(g,g.value(n,p)) for n,p in [(F.exposure,E.exposureAmount),(F.potential,E.potentialLossAmount),(F.loss,E.realisedLossAmount),(F.risk,E.riskProbability)]]
    assert [x[0] for x in rows]==[E.MonetaryAmount]*3+[E.Probability]
    assert [x[2] for x in rows[:3]]==[100,60,10]
    assert rows[-1][2].numerator==1 and rows[-1][2].denominator==5

def mutate(g,defect):
    if defect=='missing_terms':g.remove((F.instrument,E.instrumentTerms,None))
    elif defect=='untyped_schedule':g.remove((F.scheduled,RDF.type,E.ScheduledCashFlow))
    elif defect=='wrong_terms':g.add((F.other,RDF.type,E.InstrumentTerms));g.set((F.scheduled,E.cashFlowTerms,F.other))
    elif defect=='schedule_payment':g.add((F.scheduled,RDF.type,E.PaymentActivity))
    elif defect=='missing_due':g.remove((F.scheduled,E.cashFlowDue,None))
    elif defect=='wrong_due':g.set((F.scheduled,E.cashFlowDue,F.horizon))
    elif defect=='unknown_position':g.remove((F.asset,E.positionBearer,None))
    elif defect=='wrong_bearer':g.set((F.asset,E.positionBearer,F.instrument))
    elif defect=='condition_missing':g.remove((F.contingent,E.cashFlowCondition,None))
    elif defect=='probability_as_exposure':g.set((F.exposure,E.exposureAmount,F.prob))
    elif defect=='amount_as_probability':g.set((F.risk,E.riskProbability,F.q100))
    elif defect=='bad_probability':g.set((F.prob,E.quantityNumber,Literal('1.2',datatype=XSD.decimal)))
    elif defect=='negative_loss':g.set((F.q10,E.quantityNumber,Literal('-1.0',datatype=XSD.decimal)))
    elif defect=='risk_loss_identity':g.add((F.risk,RDF.type,E.RealisedLossRecord))
    elif defect=='loss_event_estimate':g.add((F.event,RDF.type,E.PotentialLossEstimate))
    elif defect=='missing_method_version':g.remove((F.method,E.methodVersion,None))
    elif defect=='invalid_uncertainty':g.set((F.uncertainty,E.uncertaintyKind,F.other))
    elif defect=='wrong_payment':g.set((F.scheduled,E.cashFlowRelatedPayment,F.valuation))
    elif defect=='instrument_agreement_identity':g.add((F.instrument,RDF.type,E.EconomicAgreement))
    return g

@pytest.mark.parametrize('defect',['missing_terms','untyped_schedule','wrong_terms','schedule_payment','missing_due','wrong_due','unknown_position','wrong_bearer','condition_missing','probability_as_exposure','amount_as_probability','bad_probability','negative_loss','risk_loss_identity','loss_event_estimate','missing_method_version','invalid_uncertainty','wrong_payment','instrument_agreement_identity'])
def test_instruments_rejects(defect):
    with pytest.raises(ValueError):validate(mutate(data(),defect))

@pytest.mark.parametrize('defect',['none','missing_terms','untyped_schedule','missing_due','wrong_bearer','risk_loss_identity','wrong_payment'])
def test_instruments_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=mutate(data(),defect)
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/financial-instruments.ttl'),inference='none')
    assert conforms==(defect=='none')

@pytest.mark.parametrize('path',[MODULE,'constraints/core/financial-instruments.ttl','tests/fixtures/core_instruments_positive.ttl','tests/fixtures/core_instruments_registry.ttl'])
def test_instruments_roundtrip(path):
    g=parse(ROOT/path);assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))


def test_instruments_quoted_conditions():
    from scripts.validate_expressions import validate as expressions
    from scripts.validate_provenance import validate as provenance
    g=data(); before=set(g); validate(g)
    assert expressions(parse(ROOT/'tests/fixtures/core_instruments_registry.ttl'),g,schema_graph())==1
    provenance(g)
    assert g.value(F.contingent,E.cashFlowCondition)==F.adverse
    assert not list(g.triples((None,F.subjectToAdverseCondition,None)))
    assert set(g)==before
