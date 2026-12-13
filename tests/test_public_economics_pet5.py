"""PET5: fiscal positions, intertemporal scenarios and epistemic boundaries."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:pet5:finance:')
U=Namespace('urn:effo:pet5:unseen:')
BASE='https://w3id.org/effo/ontology/domains/public-economics/'
IRI=URIRef(BASE+'fiscal-positions-and-scenarios')
ONT='ontology/domains/public-economics/fiscal-positions-and-scenarios.ttl'
REV='constraints/domains/public-economics/fiscal-position-review.ttl'
FIN='tests/fixtures/domains/public-economics/pet5_fiscal_debt.ttl'
UN='tests/fixtures/domains/public-economics/pet5_unseen.ttl'
REG='docs/specifications/domains/public-economics-pet5-competencies.json'
CLS=E.FiscalPositionAssessmentSpecification
PROPS={
 'fiscalPositionFiscalAccount':'PublicFinanceArrangementSpecification',
 'fiscalPositionExpenditureAccount':'ExpenditureDistributionAssessmentSpecification',
 'fiscalPositionDebtInstrument':'DebtInstrument',
 'fiscalPositionFinancialPosition':'FinancialPosition',
 'fiscalPositionNationalAccount':'NationalAccount',
 'fiscalPositionMeasurement':'EconomicMeasurementRecord',
 'fiscalPositionTime':'TemporalContext',
 'fiscalPositionContext':'Context',
 'fiscalPositionModel':'ModelSpecification',
 'fiscalPositionProposition':'Proposition',
 'fiscalPositionSource':'SourceVersion',
 'fiscalPositionEvidenceAssessment':'EvidenceAssessment',
}
def graph(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return graph(ONT)
@pytest.fixture(scope='module')
def fin():return graph(FIN)
@pytest.fixture(scope='module')
def unseen():return graph(UN)
@pytest.fixture(scope='module')
def reg():return json.loads((ROOT/REG).read_text())
def without(g,*triples):
 h=Graph()
 for t in g:h.add(t)
 for t in triples:h.remove(t)
 return h
QUERY="""PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?assessment ?fiscal ?expenditure ?instrument ?position WHERE {
 ?assessment a e:FiscalPositionAssessmentSpecification ;
   e:fiscalPositionFiscalAccount ?fiscal ;
   e:fiscalPositionExpenditureAccount ?expenditure ;
   e:fiscalPositionDebtInstrument ?instrument ;
   e:fiscalPositionFinancialPosition ?position ;
   e:fiscalPositionContext ?context .
 ?fiscal a e:PublicFinanceArrangementSpecification ; e:publicFinanceContext ?context .
 ?expenditure a e:ExpenditureDistributionAssessmentSpecification ; e:distributionFiscalAccount ?fiscal ; e:distributionContext ?context .
 ?position a e:FinancialPosition ; e:positionInstrument ?instrument ; e:positionContext ?context .
}"""
def joined(g,context):return {tuple(x) for x in g.query(QUERY,initBindings={'context':context})}
def closure(schema,data):
 out=schema+data
 for _ in range(6):
  n=len(out)
  for p,_,r in list(out.triples((None,RDFS.domain,None))):
   for subject in list(out.subjects(p,None)):out.add((subject,RDF.type,r))
  for p,_,r in list(out.triples((None,RDFS.range,None))):
   for obj in list(out.objects(None,p)):
    if isinstance(obj,URIRef):out.add((obj,RDF.type,r))
  for child,_,parent in list(out.triples((None,RDFS.subClassOf,None))):
   for subj in list(out.subjects(RDF.type,child)):out.add((subj,RDF.type,parent))
  if len(out)==n:break
 return out

def test_pet5_ontology_identity(schema):
 assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_pet5_imports(schema):
 assert set(schema.objects(IRI,OWL.imports))=={
  URIRef(BASE+'expenditure-distribution-assessments'),
  URIRef('https://w3id.org/effo/ontology/domains/macroeconomics-national-accounts')}

def test_pet5_exact_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={CLS}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[k] for k in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_pet5_information_subclass(schema):
 assert (CLS,RDFS.subClassOf,E.InformationContent) in schema

def test_pet5_properties(schema):
 for p,r in PROPS.items():
  assert (E[p],RDFS.domain,CLS) in schema
  assert (E[p],RDFS.range,E[r]) in schema
  assert list(schema.objects(E[p],RDFS.comment))

def test_pet5_no_rigid_constraints(schema):
 disallowed={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.allValuesFrom,OWL.someValuesFrom}
 assert not any(p in disallowed for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))

def test_pet5_no_canonical_individuals(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(t).startswith('urn:effo:pet5:') for triple in schema for t in triple)

def test_pet5_positive_domain_range_inference(schema):
 d=Graph();d.add((F.untyped,E.fiscalPositionDebtInstrument,F.untyped_bond))
 out=closure(schema,d)
 assert (F.untyped,RDF.type,CLS) in out
 assert (F.untyped,RDF.type,E.InformationContent) in out
 assert (F.untyped_bond,RDF.type,E.DebtInstrument) in out

def test_pet5_financial_join(fin):
 assert joined(fin,F.uk_fy_2026)=={(F.forecast,F.fiscal_policy,F.expenditure,F.gilt,F.government_debt_position)}

def test_pet5_unseen_join(unseen):
 assert joined(unseen,U.colony_context)=={(U.energy_commitment,U.allocation,U.distribution,U.energy_note,U.collective_position)}

def test_pet5_wrong_context_financial(fin):assert not joined(fin,F.uk_fy_2024)
def test_pet5_wrong_context_unseen(unseen):assert not joined(unseen,U.earlier_cycle)

def test_pet5_orphan_record_no_join(fin):
 assert F.orphan in set(fin.subjects(RDF.type,CLS))
 assert all(row[0]!=F.orphan for row in joined(fin,F.uk_fy_2026))

@pytest.mark.parametrize('s,p,o',[
 (F.forecast,E.fiscalPositionFiscalAccount,F.fiscal_policy),
 (F.forecast,E.fiscalPositionExpenditureAccount,F.expenditure),
 (F.forecast,E.fiscalPositionDebtInstrument,F.gilt),
 (F.forecast,E.fiscalPositionFinancialPosition,F.government_debt_position),
 (F.forecast,E.fiscalPositionContext,F.uk_fy_2026),
 (F.fiscal_policy,E.publicFinanceContext,F.uk_fy_2026),
 (F.expenditure,E.distributionFiscalAccount,F.fiscal_policy),
 (F.expenditure,E.distributionContext,F.uk_fy_2026),
 (F.government_debt_position,E.positionInstrument,F.gilt),
 (F.government_debt_position,E.positionContext,F.uk_fy_2026),
])
def test_pet5_required_link_mutation(fin,s,p,o):
 assert not joined(without(fin,(s,p,o)),F.uk_fy_2026)

def test_pet5_mismatched_instrument(fin):
 alt=without(fin,(F.forecast,E.fiscalPositionDebtInstrument,F.gilt))
 alt.add((F.forecast,E.fiscalPositionDebtInstrument,F.other_note))
 assert not joined(alt,F.uk_fy_2026)

def test_pet5_mismatched_fiscal_programme(fin):
 alt=without(fin,(F.expenditure,E.distributionFiscalAccount,F.fiscal_policy))
 alt.add((F.expenditure,E.distributionFiscalAccount,F.old_fiscal_policy))
 assert not joined(alt,F.uk_fy_2026)

def test_pet5_competing_financial_claims(fin):
 assert set(fin.objects(F.forecast,E.fiscalPositionProposition))=={F.stable_debt,F.unstable_debt}

def test_pet5_competing_unseen_claims(unseen):
 assert set(unseen.objects(U.energy_commitment,E.fiscalPositionProposition))=={U.claim_feasible,U.claim_infeasible}

def test_pet5_edition_and_context_distinct(fin):
 assert (F.forecast,E.fiscalPositionSource,F.forecast_edition) in fin
 assert (F.historical,E.fiscalPositionSource,F.old_edition) in fin
 assert (F.forecast,E.fiscalPositionContext,F.uk_fy_2026) in fin
 assert (F.historical,E.fiscalPositionContext,F.uk_fy_2024) in fin

def test_pet5_stock_not_flow_by_assertion(fin):
 assert (F.government_debt_position,RDF.type,E.FinancialLiabilityPosition) in fin
 assert (F.debt_ratio_estimate,RDF.type,E.RatioMeasurement) in fin
 assert (F.debt_ratio_estimate,RDF.type,E.FlowMeasurement) not in fin

def test_pet5_forecast_not_observation(fin):
 assert (F.forecast,RDF.type,E.PaymentActivity) not in fin
 assert (F.forecast,RDF.type,E.EconomicActivity) not in fin
 assert (F.observed_outturn,RDF.type,E.Observation) not in fin

def test_pet5_proposed_debt_sale_not_issuance(fin):
 assert (F.proposed_bond_sale,RDF.type,E.ActivityPlan) in fin
 assert (F.proposed_bond_sale,RDF.type,E.PaymentActivity) not in fin

def test_pet5_unseen_transfer_not_observed(unseen):
 assert (U.proposed_energy_transfer,RDF.type,E.ActivityPlan) in unseen
 assert (U.proposed_energy_transfer,RDF.type,E.EconomicActivity) not in unseen

def test_pet5_source_not_truth(schema,fin):
 # This is a raw-graph safety check, NOT a proof of OWL non-entailment.
 assert (F.forecast_edition,RDF.type,E.SourceVersion) in fin
 assert not list(schema.subjects(RDF.type,E.FiscalSustainabilityVerified))
 assert (F.stable_debt,RDF.type,E.EvidenceAssessment) not in fin

def test_pet5_advisory_review():
 sh=graph(REV); shapes=set(sh.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==3
 assert all((s,SH.targetClass,CLS) in sh and (s,SH.severity,SH.Warning) in sh for s in shapes)
 assert not any(p in {SH.minCount,SH.maxCount,SH.closed} for _,p,_ in sh)

def test_pet5_competency_register(reg):
 assert reg['phase']=='PET5'
 qs=reg['competency_questions']
 assert len(qs)>=27 and len({q['id'] for q in qs})==len(qs)
 for q in qs:assert q['test'] in globals() and q['question'] and q['sources'] and set(q['sources'])<=set(reg['sources'])

def test_pet5_sources_register(reg):
 assert {'IMF_GFSM2014','IMF_FISCAL_TRANSPARENCY','UK_OBR_2026','NAGEL','GODFREYSMITH','EFFO_REUSE'}<=set(reg['sources'])
 assert all(x['location'] and x['supports'] for x in reg['sources'].values())

def test_pet5_roundtrip(fin,unseen):
 for g in (fin,unseen):assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_pet5_optional_pyshacl(fin,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable locally')
 for g in (fin,unseen):
  valid,_,_=validate(g,shacl_graph=graph(REV),advanced=True,allow_warnings=True)
  assert valid

def test_pet5_full_import_planner():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full repository unavailable in ZIP staging')
 entries=plan(inventory(ROOT),[str(IRI)])
 assert entries[-1]['iri']==str(IRI)
 assert {BASE+'expenditure-distribution-assessments','https://w3id.org/effo/ontology/domains/macroeconomics-national-accounts'}<={e['iri'] for e in entries}
