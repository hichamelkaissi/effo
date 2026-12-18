"""AFI5: explicit ontology contracts and evidence-aware adversarial scenarios."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
ONT=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-claims-reserving')
TTL=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-claims-reserving.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi5-claims-reserving.shacl.ttl'

def graph(): return Graph().parse(TTL,format='turtle')
def history(): return json.loads(REG.read_text())['phase_history']
def lineage(g,x):
    seen=set();todo=[x]
    while todo:
        v=todo.pop()
        if v in seen:continue
        seen.add(v);todo.extend(g.objects(v,RDFS.subClassOf))
    return seen

def test_afi5_metadata_import_and_version():
    g=graph();assert (ONT,RDF.type,OWL.Ontology) in g
    assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in g
    assert set(g.objects(ONT,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-nonlife-pricing')}
    assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-nonlife-pricing.ttl').exists()

def test_afi5_register_exact_and_disjoint():
    g=graph();h=history(); p=h['AFI5']
    for kind,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
        actual=sorted(str(x)[len(str(E)):] for x in g.subjects(RDF.type,kind) if str(x).startswith(str(E)))
        assert actual==p[key]
        for prev,previous in h.items():
            if prev!='AFI5':assert not set(actual)&set(previous[key])
    reg=json.loads(REG.read_text());assert 'AFI5' in reg['phase_history']
    assert reg['ontology_iris']['AFI5']==str(ONT)
    assert set(reg['new_classes'])==set().union(*(set(v['classes']) for v in h.values()))
    assert set(reg['new_object_properties'])==set().union(*(set(v['object_properties']) for v in h.values()))

def test_afi5_annotated_and_safe_property_signatures():
    g=graph();p=history()['AFI5']
    for name in p['classes']:
        x=E[name];assert (x,RDF.type,OWL.Class) in g
        assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
        assert len(list(g.objects(x,RDFS.subClassOf)))==1
    for name in p['object_properties']:
        x=E[name]; assert (x,RDF.type,OWL.ObjectProperty) in g
        assert len(list(g.objects(x,RDFS.domain)))==1 and len(list(g.objects(x,RDFS.range)))==1
        assert list(g.objects(x,RDFS.comment)) and list(g.objects(x,RDFS.label))
        assert (x,RDF.type,OWL.FunctionalProperty) not in g

def test_afi5_inference_categories_and_no_forced_taxonomy():
    g=graph()
    for leaf,ancestor in [('ClaimsReservingModelAccount','ActuarialModelAccount'),('ReportedUnpaidClaimEstimate','ActuarialValuationAssessment'),('UnreportedClaimEstimate','UnpaidClaimEstimate'),('ClaimsReserveAdequacyAssessment','EvidenceAssessment')]:
        assert E[ancestor] in lineage(g,E[leaf])
    assert not list(g.triples((None,OWL.equivalentClass,None)))
    assert not list(g.triples((None,OWL.hasKey,None)))
    assert not list(g.triples((None,OWL.allValuesFrom,None)))

def test_afi5_estimate_and_booking_are_not_payments():
    g=graph()
    for name in ['UnpaidClaimEstimate','ClaimDevelopmentObservationAccount','ClaimsReservePositionAccount']:
        assert (E[name],OWL.disjointWith,E.PaymentActivity) in g
    assert (E.ClaimsReservePositionAccount,RDFS.subClassOf,E.FinancialLiabilityPosition) not in g

def test_afi5_synthetic_novel_event_level_model_graph():
    g=graph();x=Namespace('urn:afi5:unseen:')
    for m in (x.neuralSparseCohortMechanism,x.causalClimateReportingMechanism):
        g.add((m,RDF.type,E.ClaimsDevelopmentMechanismAccount))
        g.add((x.reserveModel,E.claimsReservingModelAccountMechanism,m))
    g.add((x.reserveModel,RDF.type,E.ClaimsReservingModelAccount))
    g.add((x.irregularHistory,RDF.type,E.ClaimDevelopmentDataStructure))
    g.add((x.reserveModel,E.claimsReservingModelAccountData,x.irregularHistory))
    assert len(set(g.objects(x.reserveModel,E.claimsReservingModelAccountMechanism)))==2
    assert (x.reserveModel,E.claimsReservingModelAccountData,x.irregularHistory) in g
    assert (x.reserveModel,RDF.type,E.PaymentActivity) not in g

def test_afi5_missing_report_is_not_evidence_of_zero_unreported_losses():
    g=graph();x=Namespace('urn:afi5:incomplete:')
    g.add((x.claimSet,RDF.type,E.ClaimCohortAccount))
    assert not list(g.objects(x.claimSet,E.unpaidClaimEstimateAmount))
    assert (x.claimSet,RDF.type,E.UnreportedClaimEstimate) not in g

def test_afi5_hypothetical_challenged_model_not_automatically_adequate():
    g=graph();x=Namespace('urn:afi5:challenge:')
    g.add((x.challenge,RDF.type,E.ClaimsReserveModelChallenge))
    g.add((x.challenge,E.claimsReserveModelChallengeModel,x.candidate))
    g.add((x.challenge,E.claimsReserveModelChallengeProposition,x.unstableTail))
    assert (x.candidate,RDF.type,E.ClaimsReserveAdequacyAssessment) not in g
    assert (x.candidate,RDF.type,E.PaymentActivity) not in g

def test_afi5_reconciliation_without_auto_sum():
    g=graph();x=Namespace('urn:afi5:reconcile:')
    for a in (x.estimateGross,x.estimateNet):g.add((x.rec,E.claimsReserveReconciliationAccountInput,a))
    assert len(set(g.objects(x.rec,E.claimsReserveReconciliationAccountInput)))==2
    assert not list(g.objects(x.rec,E.claimsReservePositionAccountAmount))

def test_afi5_optional_shapes_are_parseable_and_nonmandatory():
    from rdflib.namespace import Namespace
    sh=Graph().parse(SH,format='turtle');SHACL=Namespace('http://www.w3.org/ns/shacl#')
    assert len(set(sh.subjects(RDF.type,SHACL.NodeShape)))==3
    assert not list(sh.triples((None,SHACL.minCount,None)))
    assert not list(sh.triples((None,SHACL.maxCount,None)))

@pytest.mark.parametrize('prop,domain,ran',[
 ('claimDevelopmentObservationAccountAmount','ClaimDevelopmentObservationAccount','MonetaryValueRecord'),
 ('ultimateClaimsEstimateModel','UltimateClaimsEstimate','ClaimsReservingModelAccount'),
 ('unpaidClaimEstimateAmount','UnpaidClaimEstimate','MonetaryValueRecord'),
 ('claimsReservePositionAccountEstimate','ClaimsReservePositionAccount','UnpaidClaimEstimate'),
 ('claimsReserveRegulatoryInterpretationContext','ClaimsReserveRegulatoryInterpretation','Context'),
 ('claimsReservingModelAccountMechanism','ClaimsReservingModelAccount','ClaimsDevelopmentMechanismAccount'),
],ids=['observation','ultimate','unpaid','carried','regulatory','novel-mechanism'])
def test_afi5_signatures(prop,domain,ran):
    g=graph();assert (E[prop],RDFS.domain,E[domain]) in g and (E[prop],RDFS.range,E[ran]) in g
