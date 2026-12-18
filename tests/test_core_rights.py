import json
import pytest
from rdflib import Namespace,RDF,RDFS,OWL,URIRef,Literal
from scripts.validate_core_rights import ROOT,E,MODULE,rights_closure,schema_graph,validate
from scripts.validate_expressions import parse
F=Namespace(str(E)+'fixture/core/rights/')
def data():return parse(ROOT/'tests/fixtures/core_rights_positive.ttl')
def test_rights_closure():assert len(rights_closure()['modules'])==8
def test_rights_registry():
    g=parse(ROOT/MODULE); rows=json.loads((ROOT/'registry/core/rights-obligations-terms.json').read_text())['terms'];ids={URIRef(r['iri']) for r in rows}
    assert len(ids)==len(rows)
    assert E.RegulatoryApplicabilityAssessment in ids
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.NamedIndividual) for s in g.subjects(RDF.type,k)}
    for v in rights_closure()['modules'].values():
        if v['path']!=MODULE:assert not ids & set(parse(ROOT/v['path']).subjects())
    for r in rows:assert str(g.value(URIRef(r['iri']),RDFS.comment))==r['definition']
def test_ecq011():
    g=data();validate(g)
    assert g.value(F.title,E.rightHolder)==F.owner and g.value(F.benefit,E.rightHolder)==F.beneficiary
    assert g.value(F.custody,E.holdingAgent)==F.custodian and g.value(F.control,E.holdingAgent)==F.controller
    assert {g.value(F.title,E.rightValidity),g.value(F.benefit,E.rightValidity),g.value(F.custody,E.holdingValidity),g.value(F.control,E.holdingValidity)}=={F.time}
def test_ecq013():
    g=data();validate(g);assert (g.value(F.agreement,E.agreementClaim),g.value(F.agreement,E.agreementObligation),g.value(F.agreement,E.agreementDocument),g.value(F.claim,E.correspondingObligation))==(F.claim,F.duty,F.document,F.duty)
def test_ecq039():
    g=data();validate(g);assert (g.value(F.applicability,E.applicableJurisdiction),g.value(F.applicability,E.legalApplicabilityValidity),g.value(F.applicability,E.legalExceptionStatus),g.value(F.rule,E.legalRuleText))==(F.jurisdiction,F.time,E.ExceptionUnknown,F.text)
@pytest.mark.parametrize('defect',['missing','literal','untyped','unknown_kind','right_document','claim_duty','rule_text','wrong_party','duplicate_context','wrong_resource','self','bad_time','fake_subclass'])
def test_reject(defect):
    g=data()
    if defect=='missing':g.remove((F.title,E.rightHolder,None))
    elif defect=='literal':g.set((F.custody,E.holdingAgent,Literal('agent')))
    elif defect=='untyped':g.remove((F.custody,RDF.type,None))
    elif defect=='unknown_kind':g.set((F.custody,E.holdingKind,F.other))
    elif defect=='right_document':g.add((F.claim,RDF.type,E.AgreementDocument))
    elif defect=='claim_duty':g.add((F.claim,RDF.type,E.EconomicObligation))
    elif defect=='rule_text':g.add((F.text,RDF.type,E.LegalRule))
    elif defect=='wrong_party':g.set((F.agreement,E.agreementParty,F.machine))
    elif defect=='duplicate_context':g.add((F.title,E.rightContext,F.time))
    elif defect=='wrong_resource':g.set((F.title,E.entitlementResource,F.document))
    elif defect=='self':g.set((F.claim,E.correspondingObligation,F.claim))
    elif defect=='bad_time':g.set((F.time,E.qualificationState,E.NotApplicable))
    elif defect=='fake_subclass':g.set((F.owner,RDF.type,F.fake));g.add((F.fake,RDFS.subClassOf,E.EconomicAgent))
    with pytest.raises(ValueError):validate(g)
@pytest.mark.parametrize('defect',['none','missing','untyped','unknown_kind','right_document'])
def test_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=data()
    if defect=='missing':g.remove((F.title,E.rightHolder,None))
    elif defect=='untyped':g.remove((F.custody,RDF.type,None))
    elif defect=='unknown_kind':g.set((F.custody,E.holdingKind,F.other))
    elif defect=='right_document':g.add((F.claim,RDF.type,E.AgreementDocument))
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/rights-obligations.ttl'),inference='none');assert conforms==(defect=='none')

AT='2025-07-01T00:00:00Z'
END='2026-01-01T00:00:00Z'
DOMAIN='OffsetInstant'

def test_same_interval_and_unknown_possession():
    from scripts.validate_core_rights import resource_relationships_at
    g=data();before=set(g)
    assert set(resource_relationships_at(g,F.machine,AT,DOMAIN))=={
        (F.title,F.owner,E.OwnershipRight,'DefiniteInside'),
        (F.benefit,F.beneficiary,E.BeneficialInterest,'DefiniteInside'),
        (F.custody,F.custodian,E.CustodyHolding,'DefiniteInside'),
        (F.control,F.controller,E.ControlHolding,'DefiniteInside'),
        (F.possession,F.user,E.PossessionHolding,'Indeterminate')}
    assert resource_relationships_at(g,F.machine,END,DOMAIN)==[(F.possession,F.user,E.PossessionHolding,'Indeterminate')]
    assert set(g)==before

def test_resource_use_not_ownership_records():
    from scripts.validate_core_rights import resource_relationships_at
    g=data();validate(g)
    query='''PREFIX e: <https://w3id.org/effo/> SELECT ?agent ?resource WHERE {
      ?use e:usedResource ?resource ; e:resourceUseOccurrence ?occ .
      ?role a e:EconomicRoleAssignment ; e:assignmentContext ?occ ; e:roleBearer ?agent ; e:roleType e:ProducerRole . }'''
    assert set(map(tuple,g.query(query)))=={(F.user,F.machine)}
    rows=resource_relationships_at(g,F.machine,AT,DOMAIN)
    assert {a for _,a,k,_ in rows if k==E.OwnershipRight}=={F.owner}
    assert {a for _,a,k,_ in rows if k==E.BeneficialInterest}=={F.beneficiary}

def test_agreement_multiple_parties_and_claim_links():
    g=data();g.add((F.agreement,E.agreementParty,F.controller));g.add((F.claim,E.claimCounterparty,F.controller));g.add((F.duty,E.obligor,F.controller));validate(g)
    assert set(g.objects(F.agreement,E.agreementParty))=={F.owner,F.custodian,F.controller}
    assert set(g.objects(F.claim,E.claimCounterparty))=={F.custodian,F.controller}
    assert set(g.objects(F.duty,E.obligor))=={F.custodian,F.controller}

def test_no_mandatory_claim_obligation_correspondence():
    g=data();g.remove((F.claim,E.correspondingObligation,None));validate(g)
    assert not list(g.objects(F.claim,E.correspondingObligation))

def test_legal_scope_and_exception_status():
    from scripts.validate_core_rights import legal_applicability_at
    g=data();before=set(g)
    assert legal_applicability_at(g,F.rule,F.jurisdiction,AT,DOMAIN)==[(F.applicability,E.ExceptionUnknown,'DefiniteInside')]
    assert legal_applicability_at(g,F.rule,F.otherJurisdiction,AT,DOMAIN)==[]
    assert legal_applicability_at(g,F.rule,F.jurisdiction,END,DOMAIN)==[]
    assert set(g)==before

def test_enforceability_not_projected():
    from scripts.validate_core_rights import enforceability_at
    g=data()
    assert enforceability_at(g,F.agreement,F.jurisdiction,AT,DOMAIN)==[(F.assessment,E.RecordedEnforceable,'DefiniteInside')]
    assert enforceability_at(g,F.agreement,F.otherJurisdiction,AT,DOMAIN)==[]
    assert enforceability_at(g,F.agreement,F.jurisdiction,END,DOMAIN)==[]
    assert g.value(F.anotherAgreement,E.agreementDocument)==F.anotherDocument and (F.anotherDocument,RDF.type,E.SignedAgreementDocument) in g
    assert enforceability_at(g,F.anotherAgreement,F.jurisdiction,AT,DOMAIN)==[]

def test_missing_obligation_terms():
    g=data();g.remove((F.duty,E.obligationTerms,None))
    with pytest.raises(ValueError):validate(g)

@pytest.mark.parametrize('field',['legalExceptionStatus','applicableJurisdiction','legalApplicabilityValidity'])
def test_missing_legal_field(field):
    g=data();g.remove((F.applicability,E[field],None))
    with pytest.raises(ValueError):validate(g)

@pytest.mark.parametrize('defect',['status','jurisdiction','two_statuses','untyped'])
def test_invalid_enforceability_record(defect):
    g=data()
    if defect=='status':g.set((F.assessment,E.enforceabilityStatus,E.ExceptionUnknown))
    elif defect=='jurisdiction':g.set((F.assessment,E.assessmentJurisdiction,F.owner))
    elif defect=='two_statuses':g.add((F.assessment,E.enforceabilityStatus,E.RecordedNotEnforceable))
    elif defect=='untyped':g.remove((F.assessment,RDF.type,E.LegalEnforceabilityAssessment))
    with pytest.raises(ValueError):validate(g)


def test_rights_evidence_mapping():
    from scripts.core_evidence import rights_evidence,resources_evidence
    manifest=json.loads((ROOT/'docs/specifications/core/rights-obligations-evidence-contract.json').read_text())
    cases={tuple(i.split('::')):'passed' for row in manifest['contracts'] for i in row['python_cases']}
    controls={c for row in manifest['contracts'] for c in row['owl_controls']}
    assert all(row['status']=='partial_or_unavailable' for row in rights_evidence(ROOT,cases))
    result=rights_evidence(ROOT,cases,controls)
    assert {row['id'] for row in result}=={'ECQ-011','ECQ-012','ECQ-013','ECQ-014','ECQ-039','ECQ-040'}
    assert all(row['status']=='bounded_controls_passed' and not row['release_certified'] for row in result)
    # Simulated input tests the mapper, not actual formal execution.
    res=resources_evidence(ROOT,cases,controls)
    ecq10=next(x for x in res if x['id']=='ECQ-010')
    assert any(x['case']=='OWL::CORE rights ECQ-010 resource use and possession not canonical ownership' for x in ecq10['evidence'])
    assert ecq10['status']=='partial_or_unavailable'
