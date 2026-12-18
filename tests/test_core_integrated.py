import json
import shutil
from decimal import Decimal
import pytest
from rdflib import RDF, RDFS, OWL, Namespace, URIRef, Literal, XSD
from rdflib.compare import isomorphic
from scripts.validate_core_integrated import (ROOT, MODULE, LOCK, MANIFEST, ENTRY, MODULES, E, integrated_closure, registry_inventory, fixture_graph, schema_graph, project_types, validate, requirement_summary)
from scripts.validate_expressions import parse
from scripts.dependency_lock import verify
from scripts.validate_core_decisions import decisions_closure
F=Namespace(str(E)+'fixture/core/integrated/')
I=Namespace(str(E)+'fixture/core/instruments/')
M=Namespace(str(E)+'fixture/core/measurement/')


def test_integrated_closure():
    full=integrated_closure();base=decisions_closure();foundation=verify(ROOT)
    assert len(full['modules'])==14 and len(foundation['modules'])==5
    assert set(full['modules'])-set(base['modules'])=={ENTRY}
    assert all(full['modules'][k]==v for k,v in base['modules'].items())
    assert set(full['modules'][ENTRY]['imports'])=={str(E['ontology/core/'+m]) for m in MODULES}
    assert all(ENTRY not in v['imports'] for v in base['modules'].values())


def test_integrated_registry():
    owners=registry_inventory()
    # registry_inventory already verifies exact declaration coverage, ownership,
    # kind, label and definition against the live import closure.
    assert set(MODULES) <= set(owners.values())
    assert not any(m=='economic-financial-core' for m in owners.values())


def test_integrated_lock_drift(tmp_path):
    for f in [x['path'] for x in integrated_closure()['modules'].values()]+[LOCK,MANIFEST,'docs/validation/dependency-lock-alpha11.json']+['docs/specifications/core/'+m+'-dependency-lock-alpha1.json' for m in MODULES]:
        dest=tmp_path/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/f,dest)
    integrated_closure(tmp_path)
    with (tmp_path/MODULE).open('a') as f:f.write('\n# changed bytes\n')
    with pytest.raises(ValueError,match='Integrated dependency lock mismatch'):integrated_closure(tmp_path)


def test_integrated_record_validation():
    g=fixture_graph();before=fixture_graph()
    validate(g)
    assert isomorphic(g,before)


def test_integrated_financial_chain():
    g=fixture_graph();validate(g)
    assert g.value(I.asset,E.positionClaim)==I.claim
    assert g.value(I.claim,E.correspondingObligation)==I.duty
    assert g.value(I.payment,E.paymentRelatedObligation)==I.duty
    assert g.value(I.scheduled,E.cashFlowRelatedPayment)==I.payment
    assert g.value(I.valuation,E.valueSubject)==g.value(F.stock,E.measurementSubject)==g.value(F.recognition,E.recognitionSubject)==I.asset
    for record,p,q in [(I.scheduled,E.cashFlowAmount,'100'),(I.payment,E.paymentAmount,'40'),(I.valuation,E.monetaryValue,'95'),(F.stock,E.measurementAmount,'100')]:
        assert Decimal(str(g.value(g.value(record,p),E.quantityNumber)))==Decimal(q)
    assert g.value(F.choice,E.choiceOccurrence)==I.payment
    assert g.value(F.situation,E.decisionMaker)==g.value(I.payment,E.paymentFrom)==I.borrower
    assert (F.recognition,RDF.type,E.OwnershipRight) not in g
    assert (I.scheduled,RDF.type,E.PaymentActivity) not in g


@pytest.mark.parametrize('defect', ['measurement_target','choice_target','payment_target','recognition_target','fake_subclass','missing_explicit_role'])
def test_integrated_invalid_links(defect):
    g=fixture_graph()
    if defect=='measurement_target':g.set((F.stock,E.measurementSubject,Literal('not an entity')))
    elif defect=='choice_target':g.set((F.choice,E.choiceOccurrence,I.scheduled))
    elif defect=='payment_target':g.set((I.scheduled,E.cashFlowRelatedPayment,F.stock))
    elif defect=='recognition_target':g.add((F.recognition,RDF.type,E.OwnershipRight))
    elif defect=='missing_explicit_role':g.remove((E['fixture/core/agents/borrow'],RDF.type,E.RoleAssignment))
    else:
        g.add((F.fake,RDFS.subClassOf,E.Occurrence));g.add((F.fakeNode,RDF.type,F.fake));g.set((F.choice,E.choiceOccurrence,F.fakeNode))
    with pytest.raises(ValueError):validate(g)


def contracts():
    return [dict(id=r['id'],requirement=r['requirement'],status='bounded_controls_passed',release_certified=False) for r in json.loads((ROOT/MANIFEST).read_text())['competency_contracts']]


def test_integrated_requirement_reconciliation():
    rows=contracts();out=requirement_summary(ROOT,rows)
    assert len(out)==20 and all(r['status']=='bounded_controls_passed' and not r['release_certified'] for r in out)
    rows[0]['status']='partial_or_unavailable'
    out=requirement_summary(ROOT,rows)
    assert sum(r['status']=='partial_or_unavailable' for r in out)==1


@pytest.mark.parametrize('defect',['missing','duplicate','wrong_requirement','certified','bad_status'])
def test_integrated_requirement_rejects(defect):
    rows=contracts()
    if defect=='missing':rows.pop()
    elif defect=='duplicate':rows[-1]=rows[0]
    elif defect=='wrong_requirement':rows[0]['requirement']='CORE-99'
    elif defect=='certified':rows[0]['release_certified']=True
    else:rows[0]['status']='approved'
    with pytest.raises(ValueError):requirement_summary(ROOT,rows)
