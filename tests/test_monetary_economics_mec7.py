"""MEC7: six-phase integration, adversarial joins and epistemic acceptance.

RDF graph joins and finite RDFS typing are not OWL entailment tests. The
independent HermiT workflow separately tests a closed local import closure.
"""
from pathlib import Path
import json
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:mec7:finance:')
U=Namespace('urn:effo:mec7:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-economics-integration-profile')
NAMES=('monetary-arrangements', 'monetary-creation-accounts', 'central-bank-operations', 'monetary-transmission-assessments', 'monetary-policy-frameworks', 'liquidity-support-stability')
D='https://w3id.org/effo/ontology/domains/monetary-economics/'
ONT='ontology/domains/monetary-economics/monetary-economics-integration-profile.ttl'
REV='constraints/domains/monetary-economics/mec7-integration-review.ttl'
FIN='tests/fixtures/domains/monetary-economics/mec7_monetary_integration.ttl'
UN='tests/fixtures/domains/monetary-economics/mec7_unseen_integration.ttl'
REG='docs/specifications/domains/monetary-economics-mec7-competencies.json'
EDGES=[('arrangement', 'monetaryContext', 'ctx'), ('arrangement', 'monetarySource', 'src'), ('arrangement', 'monetaryModel', 'model'), ('account', 'moneyAccountArrangement', 'arrangement'), ('account', 'moneyAccountContext', 'ctx'), ('account', 'moneyAccountSource', 'src'), ('account', 'moneyAccountModel', 'model'), ('account', 'moneyAccountAssetPosition', 'asset'), ('account', 'moneyAccountLiabilityPosition', 'liability'), ('operation', 'centralOperationMoneyAccount', 'account'), ('operation', 'centralOperationArrangement', 'arrangement'), ('operation', 'centralOperationContext', 'ctx'), ('operation', 'centralOperationSource', 'src'), ('operation', 'centralOperationModel', 'model'), ('operation', 'centralOperationPolicyDecision', 'decision'), ('transmission', 'transmissionOperation', 'operation'), ('transmission', 'transmissionContext', 'ctx'), ('transmission', 'transmissionSource', 'src'), ('transmission', 'transmissionModel', 'model'), ('transmission', 'transmissionExpectation', 'expectation'), ('transmission', 'transmissionPolicyDecision', 'decision'), ('framework', 'policyFrameworkTransmission', 'transmission'), ('framework', 'policyFrameworkOperation', 'operation'), ('framework', 'policyFrameworkDecision', 'decision'), ('framework', 'policyFrameworkExpectation', 'expectation'), ('framework', 'policyFrameworkMandate', 'rule'), ('framework', 'policyFrameworkContext', 'ctx'), ('framework', 'policyFrameworkSource', 'src'), ('framework', 'policyFrameworkModel', 'model'), ('support', 'liquiditySupportOperation', 'operation'), ('support', 'liquiditySupportFramework', 'framework'), ('support', 'liquiditySupportFundingScenario', 'stress'), ('support', 'liquiditySupportNetworkAccount', 'network'), ('support', 'liquiditySupportPrudentialAccount', 'prudential'), ('support', 'liquiditySupportFiscalPosition', 'fiscal'), ('support', 'liquiditySupportContext', 'ctx'), ('support', 'liquiditySupportSource', 'src'), ('support', 'liquiditySupportModel', 'model'), ('support', 'liquiditySupportProposition', 'claim'), ('support', 'liquiditySupportEvidenceAssessment', 'evidence'), ('decision', 'decisionScope', 'ctx'), ('expectation', 'expectationContext', 'ctx'), ('stress', 'liquidityScenarioContext', 'ctx'), ('network', 'fnSnapshotSource', 'src'), ('prudential', 'prudentialContext', 'ctx'), ('fiscal', 'fiscalPositionContext', 'ctx'), ('stress', 'liquidityScenarioSource', 'src'), ('prudential', 'prudentialSource', 'src'), ('fiscal', 'fiscalPositionSource', 'src'), ('operation', 'centralOperationFacilityAccount', 'facility'), ('support', 'liquiditySupportFacilityAccount', 'facility'), ('account', 'moneyAccountProposition', 'accountClaim'), ('framework', 'policyFrameworkProposition', 'frameworkClaim')]
TYPES={'arrangement': 'MonetaryArrangementSpecification', 'account': 'MonetaryCreationAccountingSpecification', 'operation': 'CentralBankOperationAssessmentSpecification', 'transmission': 'MonetaryTransmissionAssessmentSpecification', 'framework': 'MonetaryPolicyFrameworkAssessmentSpecification', 'support': 'LiquiditySupportStabilityAssessmentSpecification', 'asset': 'FinancialPosition', 'liability': 'FinancialPosition', 'decision': 'DecisionSituation', 'expectation': 'EconomicExpectationRecord', 'rule': 'InstitutionalRule', 'stress': 'FundingLiquidityScenarioSpecification', 'network': 'FinancialNetworkSnapshot', 'prudential': 'PrudentialAssessmentSpecification', 'fiscal': 'FiscalPositionAssessmentSpecification', 'claim': 'Proposition', 'counterclaim': 'Proposition', 'evidence': 'EvidenceAssessment', 'ctx': 'Context', 'src': 'SourceVersion', 'model': 'ModelSpecification', 'facility': 'InformationContent', 'accountClaim': 'Proposition', 'frameworkClaim': 'Proposition'}
QUERY='PREFIX e: <https://w3id.org/effo/>\nSELECT DISTINCT ?arrangement ?account ?operation ?transmission ?framework ?support WHERE {\n ?arrangement a e:MonetaryArrangementSpecification .\n ?account a e:MonetaryCreationAccountingSpecification .\n ?operation a e:CentralBankOperationAssessmentSpecification .\n ?transmission a e:MonetaryTransmissionAssessmentSpecification .\n ?framework a e:MonetaryPolicyFrameworkAssessmentSpecification .\n ?support a e:LiquiditySupportStabilityAssessmentSpecification .\n ?asset a e:FinancialPosition .\n ?liability a e:FinancialPosition .\n ?decision a e:DecisionSituation .\n ?expectation a e:EconomicExpectationRecord .\n ?rule a e:InstitutionalRule .\n ?stress a e:FundingLiquidityScenarioSpecification .\n ?network a e:FinancialNetworkSnapshot .\n ?prudential a e:PrudentialAssessmentSpecification .\n ?fiscal a e:FiscalPositionAssessmentSpecification .\n ?claim a e:Proposition .\n ?evidence a e:EvidenceAssessment .\n ?ctx a e:Context .\n ?src a e:SourceVersion .\n ?model a e:ModelSpecification .\n ?facility a e:InformationContent .\n ?accountClaim a e:Proposition .\n ?frameworkClaim a e:Proposition .\n ?arrangement e:monetaryContext ?ctx .\n ?arrangement e:monetarySource ?src .\n ?arrangement e:monetaryModel ?model .\n ?account e:moneyAccountArrangement ?arrangement .\n ?account e:moneyAccountContext ?ctx .\n ?account e:moneyAccountSource ?src .\n ?account e:moneyAccountModel ?model .\n ?account e:moneyAccountAssetPosition ?asset .\n ?account e:moneyAccountLiabilityPosition ?liability .\n ?operation e:centralOperationMoneyAccount ?account .\n ?operation e:centralOperationArrangement ?arrangement .\n ?operation e:centralOperationContext ?ctx .\n ?operation e:centralOperationSource ?src .\n ?operation e:centralOperationModel ?model .\n ?operation e:centralOperationPolicyDecision ?decision .\n ?transmission e:transmissionOperation ?operation .\n ?transmission e:transmissionContext ?ctx .\n ?transmission e:transmissionSource ?src .\n ?transmission e:transmissionModel ?model .\n ?transmission e:transmissionExpectation ?expectation .\n ?transmission e:transmissionPolicyDecision ?decision .\n ?framework e:policyFrameworkTransmission ?transmission .\n ?framework e:policyFrameworkOperation ?operation .\n ?framework e:policyFrameworkDecision ?decision .\n ?framework e:policyFrameworkExpectation ?expectation .\n ?framework e:policyFrameworkMandate ?rule .\n ?framework e:policyFrameworkContext ?ctx .\n ?framework e:policyFrameworkSource ?src .\n ?framework e:policyFrameworkModel ?model .\n ?support e:liquiditySupportOperation ?operation .\n ?support e:liquiditySupportFramework ?framework .\n ?support e:liquiditySupportFundingScenario ?stress .\n ?support e:liquiditySupportNetworkAccount ?network .\n ?support e:liquiditySupportPrudentialAccount ?prudential .\n ?support e:liquiditySupportFiscalPosition ?fiscal .\n ?support e:liquiditySupportContext ?ctx .\n ?support e:liquiditySupportSource ?src .\n ?support e:liquiditySupportModel ?model .\n ?support e:liquiditySupportProposition ?claim .\n ?support e:liquiditySupportEvidenceAssessment ?evidence .\n ?decision e:decisionScope ?ctx .\n ?expectation e:expectationContext ?ctx .\n ?stress e:liquidityScenarioContext ?ctx .\n ?network e:fnSnapshotSource ?src .\n ?prudential e:prudentialContext ?ctx .\n ?fiscal e:fiscalPositionContext ?ctx .\n ?stress e:liquidityScenarioSource ?src .\n ?prudential e:prudentialSource ?src .\n ?fiscal e:fiscalPositionSource ?src .\n ?operation e:centralOperationFacilityAccount ?facility .\n ?support e:liquiditySupportFacilityAccount ?facility .\n ?account e:moneyAccountProposition ?accountClaim .\n ?framework e:policyFrameworkProposition ?frameworkClaim .\n}'

def read(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def profile():return read(ONT)
@pytest.fixture(scope='module')
def financial():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UN)

def joined(g,ns):
 bindings={k:ns[k] for k in ('ctx','src','model','claim','accountClaim','frameworkClaim','facility','evidence','asset','liability','rule')}
 return {tuple(r) for r in g.query(QUERY,initBindings=bindings)}

def without(g,triples):
 result=Graph()
 for t in g:result.add(t)
 for t in triples:result.remove(t)
 return result

def closure(schema,data):
 result=schema+data
 for _ in range(12):
  size=len(result)
  for p,_,c in list(result.triples((None,RDFS.domain,None))):
   for s in list(result.subjects(p,None)):result.add((s,RDF.type,c))
  for p,_,c in list(result.triples((None,RDFS.range,None))):
   for o in list(result.objects(None,p)):
    if isinstance(o,URIRef):result.add((o,RDF.type,c))
  for a,_,b in list(result.triples((None,RDFS.subClassOf,None))):
   for s in list(result.subjects(RDF.type,a)):result.add((s,RDF.type,b))
  if len(result)==size:break
 return result

def test_mec7_profile_identity(profile):
 assert set(profile.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in profile

def test_mec7_exact_six_phase_imports(profile):
 assert set(profile.objects(IRI,OWL.imports))=={URIRef(D+n) for n in NAMES}

def test_mec7_no_new_vocabulary_or_kg(profile):
 for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual,OWL.Restriction):
  assert not list(profile.subjects(RDF.type,kind))
 assert not any('urn:effo:mec7:' in str(item) for triple in profile for item in triple)

@pytest.mark.parametrize('p',[OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.minCardinality,OWL.maxCardinality,OWL.allValuesFrom,OWL.someValuesFrom])
def test_mec7_no_universal_axioms(profile,p):assert not list(profile.triples((None,p,None)))

def test_mec7_all_imported_files_parse():
 g=Graph()
 for name in NAMES:g+=read('ontology/domains/monetary-economics/'+name+'.ttl')
 for name in ('MonetaryArrangementSpecification','MonetaryCreationAccountingSpecification','CentralBankOperationAssessmentSpecification','MonetaryTransmissionAssessmentSpecification','MonetaryPolicyFrameworkAssessmentSpecification','LiquiditySupportStabilityAssessmentSpecification'):
  assert (E[name],RDF.type,OWL.Class) in g
 for a,p,b in EDGES:
  assert (E[p],RDF.type,OWL.ObjectProperty) in g or p in ('decisionScope','expectationContext','liquidityScenarioContext','fnSnapshotSource','prudentialContext','fiscalPositionContext','liquidityScenarioSource','prudentialSource','fiscalPositionSource'),p

def test_mec7_positive_rdfs_domain_range_and_superclass():
 schema=Graph()
 for name in NAMES:schema+=read('ontology/domains/monetary-economics/'+name+'.ttl')
 data=Graph()
 s=URIRef('urn:effo:mec7:infer:partial_support')
 o=URIRef('urn:effo:mec7:infer:partial_policy')
 data.add((s,E.liquiditySupportFramework,o))
 inferred=closure(schema,data)
 assert (s,RDF.type,E.LiquiditySupportStabilityAssessmentSpecification) in inferred
 assert (s,RDF.type,E.InformationContent) in inferred
 assert (o,RDF.type,E.MonetaryPolicyFrameworkAssessmentSpecification) in inferred
 assert (o,RDF.type,E.InformationContent) in inferred

def test_mec7_positive_financial(financial):
 assert joined(financial,F)=={tuple(F[k] for k in ('arrangement','account','operation','transmission','framework','support'))}

def test_mec7_positive_unseen(unseen):
 assert joined(unseen,U)=={tuple(U[k] for k in ('arrangement','account','operation','transmission','framework','support'))}

def test_mec7_no_cross_context_join(financial,unseen):
 for g,ns in ((financial,F),(unseen,U)):
  h=Graph()
  for triple in g:h.add(triple)
  h.set((ns['account'],E.moneyAccountContext,ns['old_ctx']))
  assert not joined(h,ns)

def test_mec7_orphan_not_counted(financial):
 assert (F.orphan_support,RDF.type,E.LiquiditySupportStabilityAssessmentSpecification) in financial
 assert all(r[-1]!=F.orphan_support for r in joined(financial,F))

@pytest.mark.parametrize('a,p,b',EDGES)
def test_mec7_critical_link_deletion(financial,a,p,b):
 assert not joined(without(financial,[(F[a],E[p],F[b])]),F),(a,p,b)

@pytest.mark.parametrize('a,p,b',EDGES)
def test_mec7_orphan_target_rejected(financial,a,p,b):
 h=without(financial,[(F[a],E[p],F[b])])
 h.add((F[a],E[p],URIRef('urn:effo:mec7:orphan:'+p)))
 assert not joined(h,F),(a,p,b)

@pytest.mark.parametrize('a,p,b',[
 ('account','moneyAccountSource','old_src'),('operation','centralOperationSource','old_src'),
 ('transmission','transmissionSource','old_src'),('framework','policyFrameworkSource','old_src'),
 ('support','liquiditySupportSource','old_src'),('network','fnSnapshotSource','old_src'),
 ('stress','liquidityScenarioContext','old_ctx'),('prudential','prudentialContext','old_ctx'),
 ('fiscal','fiscalPositionContext','old_ctx'),('expectation','expectationContext','old_ctx'),
 ('operation','centralOperationModel','old_model'),('transmission','transmissionModel','old_model'),
 ('framework','policyFrameworkModel','old_model'),('support','liquiditySupportModel','old_model')])
def test_mec7_context_source_model_mismatch(financial,a,p,b):
 h=without(financial,[(F[a],E[p],F['ctx' if b=='old_ctx' else 'src' if b=='old_src' else 'model'])])
 h.add((F[a],E[p],F[b]))
 assert not joined(h,F)

def test_mec7_claims_not_verified(financial,unseen):
 for g,ns in ((financial,F),(unseen,U)):
  assert set(g.objects(ns.support,E.liquiditySupportProposition))=={ns.claim,ns.counterclaim}
  assert (ns.planned_payment,RDF.type,E.ActivityPlan) in g
  for prohibited in (E.PaymentActivity,E.RealisedOutcomeRecord,E.ObservedChoiceRecord,E.LegalApplicabilityRecord):
   assert (ns.support,RDF.type,prohibited) not in g
   assert (ns.claim,RDF.type,prohibited) not in g
   assert (ns.planned_payment,RDF.type,prohibited) not in g

def test_mec7_descriptions_do_not_assert_legal_status(financial):
 assert (F.rule,RDF.type,E.InstitutionalRule) in financial
 assert (F.rule,RDF.type,E.LegalApplicabilityRecord) not in financial
 assert (F.prudential,RDF.type,E.PrudentialAssessmentSpecification) in financial
 assert (F.prudential,RDF.type,E.PaymentActivity) not in financial

def test_mec7_advisory_shapes():
 g=read(REV);shapes=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==4
 assert all((s,SH.severity,SH.Warning) in g for s in shapes)
 for p in (SH.minCount,SH.maxCount,SH.closed,SH['class']):assert not list(g.triples((None,p,None)))

def test_mec7_shapes_are_executable_as_sparql(financial):
 shapes=read(REV)
 missing=Graph();missing.add((F.unreviewed,RDF.type,E.LiquiditySupportStabilityAssessmentSpecification))
 for graph,expected in ((financial,2),(missing,4)):
  count=0
  for s in shapes.subjects(RDF.type,SH.NodeShape):
   for rule in shapes.objects(s,SH.sparql):
    q=str(shapes.value(rule,SH.select)).replace('$this','?this')
    rows=list(graph.query(q.replace('SELECT ?this WHERE {','SELECT ?this WHERE { ?this a <https://w3id.org/effo/LiquiditySupportStabilityAssessmentSpecification> .')))
    count+=len(rows)
  assert count==expected
 # The two warnings in the complete financial fixture belong to the deliberately incomplete orphan.
 # The fully linked support case has no warnings.

def test_mec7_register():
 data=json.loads((ROOT/REG).read_text(encoding='utf-8'))
 assert data['phase']=='MEC7' and data['classes_added']==0 and data['object_properties_added']==0
 assert data['critical_edges']==len(EDGES)
 assert len({q['id'] for q in data['competency_questions']})==len(data['competency_questions'])
 assert all(q['test'] in globals() and q['sources'] and set(q['sources'])<=set(data['sources']) for q in data['competency_questions'])

def test_mec7_roundtrip(financial,unseen):
 for g in (financial,unseen):assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_mec7_full_import_planner_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full-repository planner not staged')
 modules=inventory(ROOT)
 selected=plan(modules,[str(IRI)])
 assert selected[-1]['iri']==str(IRI)
 assert set(D+n for n in NAMES) <= {x['iri'] for x in selected}

def test_mec7_pyshacl_if_available(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable locally')
 for g in (financial,unseen):
  conforms,_,_=validate(g,shacl_graph=read(REV),advanced=True,allow_warnings=True)
  assert conforms
