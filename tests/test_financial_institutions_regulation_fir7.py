"""FIR7: cross-domain acceptance; no legal/empirical truth inference from attributed accounts."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:fir7:financial:')
U=Namespace('urn:effo:fir7:unseen:')
BASE='financial-institutions-regulation'
IRI=URIRef('https://w3id.org/effo/ontology/domains/'+BASE+'/fir-integration-profile')
ONT=f'ontology/domains/{BASE}/fir-integration-profile.ttl'
REV=f'constraints/domains/{BASE}/fir-integration-review.ttl'
FIN=f'tests/fixtures/domains/{BASE}/fir7_financial.ttl'
UN=f'tests/fixtures/domains/{BASE}/fir7_unseen.ttl'
REG=f'docs/specifications/domains/{BASE}-fir7-competencies.json'
NAMES=['institutional-functions','institutional-intermediation-functions','regulatory-perimeter-assessment','supervisory-review','prudential-assessment','institutional-information-exchange']
PREFIX='https://w3id.org/effo/ontology/domains/'+BASE+'/'

def graph(path): return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def profile(): return graph(ONT)
@pytest.fixture(scope='module')
def fin(): return graph(FIN)
@pytest.fixture(scope='module')
def unseen(): return graph(UN)
@pytest.fixture(scope='module')
def reg(): return json.loads((ROOT/REG).read_text(encoding='utf8'))

def bounded_closure(schema,data):
 out=schema+data
 for _ in range(7):
  prior=len(out)
  for p,_,parent in list(out.triples((None,RDFS.subPropertyOf,None))):
   for s,_,o in list(out.triples((None,p,None))):out.add((s,parent,o))
  for p,_,cls in list(out.triples((None,RDFS.domain,None))):
   for s in list(out.subjects(p,None)):out.add((s,RDF.type,cls))
  for p,_,cls in list(out.triples((None,RDFS.range,None))):
   for o in list(out.objects(None,p)):
    if isinstance(o,URIRef):out.add((o,RDF.type,cls))
  for sub,_,sup in list(out.triples((None,RDFS.subClassOf,None))):
   for s in list(out.subjects(RDF.type,sub)):out.add((s,RDF.type,sup))
  if len(out)==prior:break
 return out

def join(graph_,subject,ctx):
 query="""PREFIX e: <https://w3id.org/effo/>
 SELECT ?fun ?per ?sup ?pru ?ex WHERE {
 ?fun a e:InstitutionalFunctionSpecification ; e:functionSubject ?who ; e:functionContext ?where .
 ?per a e:RegulatoryPerimeterAssessment ; e:perimeterSubject ?who ; e:perimeterFunctionAccount ?fun ; e:perimeterContext ?where .
 ?sup a e:SupervisoryReviewSpecification ; e:supervisionSubject ?who ; e:supervisionPerimeterAccount ?per ; e:supervisionContext ?where .
 ?pru a e:PrudentialAssessmentSpecification ; e:prudentialSubject ?who ; e:prudentialSupervisoryAccount ?sup ; e:prudentialContext ?where .
 ?sup e:supervisionOversightAccount ?ov .
 ?per e:perimeterOversightAccount ?ov .
 ?ov a e:InstitutionalOversightSpecification ; e:oversightSubject ?who ; e:oversightContext ?where .
 ?ex a e:InstitutionalInformationExchangeSpecification ; e:exchangeSender ?who ;
     e:exchangeSupervisoryAccount ?sup ; e:exchangeOversightAccount ?ov ;
     e:exchangeContext ?where .
 }"""
 return [row for row in graph_.query(query,initBindings={'who':subject,'where':ctx})]

def test_fir7_identity(profile):
 assert list(profile.subjects(RDF.type,OWL.Ontology))==[IRI]
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in profile

def test_fir7_imports_all_phases(profile):
 assert {str(i) for i in profile.objects(IRI,OWL.imports)}=={PREFIX+n for n in NAMES}

def test_fir7_zero_new_vocabulary(profile):
 assert not list(profile.subjects(RDF.type,OWL.Class))
 assert not list(profile.subjects(RDF.type,OWL.ObjectProperty))
 assert not list(profile.subjects(RDF.type,OWL.DatatypeProperty))
 assert not list(profile.subjects(RDF.type,OWL.NamedIndividual))

def test_fir7_no_ontology_restrictions(profile):
 assert not list(profile.subjects(RDF.type,OWL.Restriction))
 assert not any(p in {OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality} for _,p,_ in profile)

def test_fir7_profile_metadata(profile):
 assert list(profile.objects(IRI,RDFS.comment))
 assert all(not str(s).startswith('urn:effo:fir7:') for s in profile.subjects())

def test_fir7_join_financial(fin):
 rows=join(fin,F.institution_alpha,F.uk_2026)
 assert len(rows)==1
 assert tuple(rows[0])==(F.function_alpha,F.perimeter_alpha,F.supervision_alpha,F.prudential_alpha,F.exchange_alpha)

def test_fir7_join_unseen(unseen):
 rows=join(unseen,U.resource_collective,U.drought_v3)
 assert len(rows)==1
 assert tuple(rows[0])==(U.function_habitat,U.perimeter_habitat,U.review_habitat,U.resilience_habitat,U.exchange_habitat)

def test_fir7_financial_old_context_isolated(fin):
 assert not join(fin,F.institution_alpha,F.uk_2024)

def test_fir7_financial_other_institution_isolated(fin):
 assert not join(fin,F.institution_beta,F.uk_2026)

def test_fir7_financial_crossborder_not_firm_report(fin):
 assert (F.exchange_cross_border,E.exchangeSender,F.supervisor_alpha) in fin
 assert (F.exchange_cross_border,E.exchangeSender,F.institution_alpha) not in fin

def test_fir7_financial_different_source_versions(fin):
 assert (F.perimeter_alpha,E.perimeterSource,F.source_perimeter) in fin
 assert (F.perimeter_old,E.perimeterSource,F.source_old) in fin
 assert F.source_perimeter != F.source_old

def test_fir7_financial_same_subject_not_same_perimeter(fin):
 assert (F.perimeter_alpha,E.perimeterSubject,F.institution_alpha) in fin
 assert (F.perimeter_old,E.perimeterSubject,F.institution_alpha) in fin
 assert (F.prudential_alpha,E.prudentialPerimeterAccount,F.perimeter_old) not in fin

def test_fir7_financial_competing_perimeter_claims(fin):
 assert set(fin.objects(F.perimeter_alpha,E.perimeterClaim))=={F.claim_authorised,F.claim_unlicensed}

def test_fir7_financial_competing_risk_claims(fin):
 assert set(fin.objects(F.supervision_alpha,E.supervisionProposition))=={F.claim_high_risk,F.claim_low_risk}

def test_fir7_financial_competing_adequacy_claims(fin):
 assert set(fin.objects(F.prudential_alpha,E.prudentialProposition))=={F.claim_capital_sufficient,F.claim_capital_insufficient}

def test_fir7_financial_competing_reporting_claims(fin):
 assert set(fin.objects(F.exchange_alpha,E.exchangeProposition))=={F.claim_report_complete,F.claim_report_incomplete}

def test_fir7_unseen_alternative_context_rejected(unseen):
 assert not join(unseen,U.resource_collective,U.normal_v2)

def test_fir7_unseen_competing_perimeter_claims(unseen):
 assert set(unseen.objects(U.perimeter_habitat,E.perimeterClaim))=={U.claim_scope_yes,U.claim_scope_no}

def test_fir7_unseen_competing_resilience_claims(unseen):
 assert set(unseen.objects(U.resilience_habitat,E.prudentialProposition))=={U.claim_reserves_adequate,U.claim_reserves_inadequate}

def test_fir7_unseen_competing_exchange_claims(unseen):
 assert set(unseen.objects(U.exchange_habitat,E.exchangeProposition))=={U.claim_sent,U.claim_not_sent}

def test_fir7_unseen_anticipated_action_not_realized(unseen):
 assert (U.proposed_rationing,RDF.type,E.DecisionSituation) in unseen
 for c in (E.EconomicActivity,E.PaymentActivity,E.MarketTransaction):
  assert (U.proposed_rationing,RDF.type,c) not in unseen

def test_fir7_source_does_not_entail_truth(fin):
 assert (F.source_report,RDF.type,E.SourceVersion) in fin
 assert (F.claim_report_complete,RDF.type,E.EvidenceAssessment) not in fin

def test_fir7_source_does_not_entail_legal_status(fin):
 assert (F.institution_alpha,RDF.type,E.LegalRule) not in fin
 assert (F.institution_alpha,RDF.type,E.InstitutionalApplicability) not in fin

def test_fir7_avoid_fictitious_legal_authorization(fin,unseen):
 for g,s in ((fin,F.institution_alpha),(unseen,U.resource_collective)):
  assert (s,RDF.type,E.Organisation) not in g
  assert (s,RDF.type,E.EconomicAgent) not in g

def test_fir7_no_inference_of_delivery(fin,unseen):
 for g,ex in ((fin,F.exchange_alpha),(unseen,U.exchange_habitat)):
  for c in (E.PaymentActivity,E.MarketTransaction,E.EconomicActivity):
   assert (ex,RDF.type,c) not in g

def test_fir7_bounded_subproperty_inference():
 # FIR2 is an actual subtype bridge; no observations, licences or transactions are inferred.
 path='ontology/domains/financial-institutions-regulation/institutional-intermediation-functions.ttl'
 if not (ROOT/path).exists():pytest.skip('Full-repository FIR2 module absent from ZIP staging')
 schema=graph(path)
 data=Graph(); s=URIRef('urn:effo:fir7:proof:fun'); o=URIRef('urn:effo:fir7:proof:arr')
 data.add((s,E.functionIntermediationAccount,o))
 out=bounded_closure(schema,data)
 assert (s,E.functionArrangement,o) in out
 assert (s,RDF.type,E.InstitutionalFunctionSpecification) in out
 assert (o,RDF.type,E.IntermediationArrangementSpecification) in out
 assert (o,RDF.type,E.MarketTransaction) not in out

def test_fir7_synthetic_graph_roundtrip(fin,unseen):
 for graph_ in (fin,unseen):
  assert len(Graph().parse(data=graph_.serialize(format='turtle'),format='turtle'))==len(graph_)

def test_fir7_advisory_only():
 shapes=graph(REV)
 targets=set(shapes.subjects(RDF.type,SH.NodeShape))
 assert len(targets)==4
 assert all((x,SH.severity,SH.Warning) in shapes for x in targets)
 assert not list(shapes.triples((None,SH.closed,None)))
 assert not list(shapes.triples((None,SH.minCount,None)))
 assert not list(shapes.triples((None,SH.maxCount,None)))

def test_fir7_cross_phase_advisory_targets():
 s=graph(REV)
 assert set(s.objects(None,SH.targetClass))=={E.InstitutionalInformationExchangeSpecification,E.PrudentialAssessmentSpecification,E.SupervisoryReviewSpecification,E.RegulatoryPerimeterAssessment}

def test_fir7_competency_register(reg):
 assert reg['phase']=='FIR7'
 qs=reg['competency_questions'];assert len(qs)>=30
 assert len({q['id'] for q in qs})==len(qs)
 for q in qs:
  assert q['question'] and q['test'] in globals()
  assert q['sources'] and set(q['sources']) <= set(reg['sources'])

def test_fir7_exact_reference_scope(reg):
 assert {'BASEL2024','FCA_SUP15','PRA_APPROACH','NAGEL','GODFREYSMITH','MOLONEY2023','FREIXAS2023'} <= set(reg['sources'])
 assert all(x['location'] and x['supports'] for x in reg['sources'].values())

def test_fir7_no_canonical_kg(profile):
 assert all(not str(s).startswith('urn:effo:fir7:') for s in profile.subjects())
 assert not any(str(o).startswith('urn:effo:fir7:') for o in profile.objects())

def test_fir7_optional_pyshacl(fin,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable in local staging')
 sh=graph(REV)
 for g in (fin,unseen):
  conforms,_,_=validate(g,shacl_graph=sh,advanced=True,allow_warnings=True)
  assert conforms

def test_fir7_full_import_planner_if_available():
 if not (ROOT/'ontology/domains/financial-institutions-regulation/institutional-functions.ttl').exists():
  pytest.skip('Full repository import closure unavailable in isolated staging')
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full repository import planner unavailable in isolated staging')
 closure=plan(inventory(ROOT),[str(IRI)])
 assert closure[-1]['iri']==str(IRI)
 assert set(PREFIX+n for n in NAMES) <= {x['iri'] for x in closure}


# Acceptance repair: a shared actor and context alone are NOT a validated
# supervisory reporting chain. Missing links are unknown, not legal breaches.
@pytest.mark.parametrize('predicate,subject,object_', [
 (E.exchangeSupervisoryAccount,F.exchange_alpha,F.supervision_alpha),
 (E.exchangeOversightAccount,F.exchange_alpha,F.oversight_alpha),
 (E.supervisionOversightAccount,F.supervision_alpha,F.oversight_alpha),
 (E.perimeterOversightAccount,F.perimeter_alpha,F.oversight_alpha),
 (E.prudentialSupervisoryAccount,F.prudential_alpha,F.supervision_alpha),
 (E.perimeterFunctionAccount,F.perimeter_alpha,F.function_alpha),
])
def test_fir7_adversarial_missing_financial_link(fin,predicate,subject,object_):
 mutated=fin.__class__()
 mutated += fin
 assert (subject,predicate,object_) in mutated
 mutated.remove((subject,predicate,object_))
 assert not join(mutated,F.institution_alpha,F.uk_2026)
 assert len(join(fin,F.institution_alpha,F.uk_2026))==1

@pytest.mark.parametrize('predicate,subject,object_', [
 (E.exchangeSupervisoryAccount,U.exchange_habitat,U.review_habitat),
 (E.exchangeOversightAccount,U.exchange_habitat,U.oversight_habitat),
 (E.supervisionOversightAccount,U.review_habitat,U.oversight_habitat),
])
def test_fir7_adversarial_missing_unseen_link(unseen,predicate,subject,object_):
 mutated=unseen.__class__()
 mutated += unseen
 assert (subject,predicate,object_) in mutated
 mutated.remove((subject,predicate,object_))
 assert not join(mutated,U.resource_collective,U.drought_v3)

@pytest.mark.parametrize('predicate,subject,original', [
 (E.exchangeSupervisoryAccount,F.exchange_alpha,F.supervision_alpha),
 (E.exchangeOversightAccount,F.exchange_alpha,F.oversight_alpha),
 (E.supervisionOversightAccount,F.supervision_alpha,F.oversight_alpha),
])
def test_fir7_adversarial_wrong_target(fin,predicate,subject,original):
 mutated=fin.__class__();mutated += fin
 mutated.remove((subject,predicate,original))
 mutated.add((subject,predicate,F.unrelated_account))
 assert not join(mutated,F.institution_alpha,F.uk_2026)


def test_fir7_orphan_same_sender_context_does_not_join(fin):
 orphan=URIRef('urn:effo:fir7:proof:orphan')
 altered=fin.__class__();altered += fin
 altered.add((orphan,RDF.type,E.InstitutionalInformationExchangeSpecification))
 altered.add((orphan,E.exchangeSender,F.institution_alpha))
 altered.add((orphan,E.exchangeContext,F.uk_2026))
 result=join(altered,F.institution_alpha,F.uk_2026)
 assert len(result)==1
 assert result[0].ex==F.exchange_alpha


def test_fir7_type_inference_mutation_guard(fin):
 # Bounded RDFS closure is not HermiT; the separate FIR CI workflow performs
 # the actual OWL 2 DL checks, including positive/negative entailments.
 local=ROOT/'ontology/domains/financial-institutions-regulation'
 schema=Graph()
 for p in local.glob('*.ttl'):
  schema.parse(p,format='turtle')
 out=bounded_closure(schema,fin)
 for cls in (E.MarketTransaction,E.PaymentActivity,E.EconomicActivity):
  assert (F.exchange_alpha,RDF.type,cls) not in out
  assert (F.institution_alpha,RDF.type,cls) not in out
 # Mutation: a dangerous future axiom must make this acceptance guard fail.
 poison=Graph()
 poison += schema
 poison.add((E.InstitutionalInformationExchangeSpecification,RDFS.subClassOf,E.MarketTransaction))
 assert (F.exchange_alpha,RDF.type,E.MarketTransaction) in bounded_closure(poison,fin)


def test_fir7_source_version_and_assertion_not_authorisation(fin):
 assert (F.exchange_alpha,E.exchangeSource,F.source_report) in fin
 assert (F.exchange_alpha,E.exchangeProposition,F.claim_report_complete) in fin
 inferred=bounded_closure(Graph(),fin)
 assert (F.claim_report_complete,RDF.type,E.EvidenceAssessment) not in inferred
 assert (F.institution_alpha,RDF.type,E.InstitutionalApplicability) not in inferred
