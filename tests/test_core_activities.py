import json
import pytest
from rdflib import Namespace,RDF,RDFS,OWL,URIRef,Literal,XSD
from scripts.validate_core_activities import E,ROOT,MODULE,activities_closure,schema_graph,validate
from scripts.validate_expressions import parse
F=Namespace(str(E)+'fixture/core/activities/')
def data():return parse(ROOT/'tests/fixtures/core_activities_positive.ttl')
def test_activities_closure_registry():
    lock=activities_closure();assert len(lock['modules'])==10
    g=parse(ROOT/MODULE);rows=json.loads((ROOT/'registry/core/activities-terms.json').read_text())['terms'];ids={URIRef(x['iri']) for x in rows}
    assert len(ids)==len(rows)==43
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.NamedIndividual) for s in g.subjects(RDF.type,k)}
    for x in lock['modules'].values():
        if x['path']!=MODULE:assert not ids & set(parse(ROOT/x['path']).subjects())
    for row in rows:assert str(g.value(URIRef(row['iri']),RDFS.comment))==row['definition']
def test_ecq015():
    g=data();validate(g);assert g.value(F.obs,E.outputActivity)==F.production and g.value(F.obs,E.outputMagnitude)==F.q100
    assert len({F.obs,F.production,F.q100})==3
def test_ecq016():
    g=data();validate(g);assert g.value(F.revision,E.revisesOutputObservation)==F.obs
    assert set(g.subjects(RDF.type,E.ProductionActivity))=={F.production}
    assert g.value(F.revision,E.outputActivity)==F.production
def test_ecq033():
    g=data();validate(g);assert g.value(F.solution,E.equilibriumSpecification)==F.spec and g.value(F.trade,E.transactionMarket)==F.market
    assert not list(g.objects(F.market,E.marketClearingAssessment))
def test_ecq034():
    g=data();validate(g)
    for p in (E.marketClearingAssessment,E.marketEfficiencyAssessment,E.marketNoArbitrageAssessment):assert not list(g.objects(F.market,p))
def test_payment_plan():
    g=data();validate(g);assert g.value(F.payment,E.realisesActivityPlan)==F.plan and (F.plan,RDF.type,E.EconomicActivity) not in g
    assert g.value(F.payment,E.paymentRelatedObligation)==F.duty and g.value(F.settlement,E.settlementPayment)==F.payment
    assert g.value(F.transfer,E.transferResource)==F.good and not list(g.subjects(RDF.type,E.OwnershipRight))
@pytest.mark.parametrize('defect',['missing_context','missing_participant','missing_quantity','plan_execution','observation_execution','revision_cycle','revision_identity','untyped','wrong_payment_kind','negative_payment','nonparticipant','unknown_outcome','wrong_market'])
def test_activity_rejects(defect):
    g=data()
    if defect=='missing_context':g.remove((F.trade,E.activityContext,None))
    elif defect=='missing_participant':g.remove((F.trade,E.activityParticipant,None))
    elif defect=='missing_quantity':g.remove((F.obs,E.outputMagnitude,None))
    elif defect=='plan_execution':g.add((F.production,RDF.type,E.ActivityPlan))
    elif defect=='observation_execution':g.add((F.production,RDF.type,E.OutputObservation))
    elif defect=='revision_cycle':g.add((F.obs,E.revisesOutputObservation,F.revision))
    elif defect=='revision_identity':
        for p,o in list(g.predicate_objects(F.production)):g.add((F.other,p,o))
        g.set((F.revision,E.outputActivity,F.other))
    elif defect=='untyped':g.remove((F.obs,RDF.type,None))
    elif defect=='wrong_payment_kind':g.set((F.q95,E.quantityKind,E.Probability));g.set((F.q95,E.quantityUnit,E.PureRatio));g.set((F.q95,E.quantityNumber,Literal('0.5',datatype=XSD.decimal)))
    elif defect=='negative_payment':g.set((F.q95,E.quantityNumber,Literal('-1.0',datatype=XSD.decimal)))
    elif defect=='nonparticipant':g.remove((F.payment,E.activityParticipant,F.buyer))
    elif defect=='unknown_outcome':g.set((F.outcome,E.activityOutcomeKind,F.fake));g.add((F.fake,RDF.type,E.ActivityOutcomeKind))
    elif defect=='wrong_market':g.set((F.trade,E.transactionMarket,F.solution))
    with pytest.raises(ValueError):validate(g)
@pytest.mark.parametrize('defect',['none','missing_context','missing_quantity','wrong_market','plan_execution'])
def test_activity_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=data()
    if defect=='missing_context':g.remove((F.trade,E.activityContext,None))
    elif defect=='missing_quantity':g.remove((F.obs,E.outputMagnitude,None))
    elif defect=='wrong_market':g.set((F.trade,E.transactionMarket,F.solution))
    elif defect=='plan_execution':g.add((F.production,RDF.type,E.ActivityPlan))
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/activities.ttl'),inference='none')
    assert conforms==(defect=='none')
