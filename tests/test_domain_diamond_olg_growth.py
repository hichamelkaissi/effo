"""Diamond OLG and open-ended economic-model lineage regression tests."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,Literal,XSD,URIRef
from rdflib.collection import Collection
from scripts.check_diamond_olg_profile import check
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
D=Namespace('urn:effo:diamond-demo/')
FIX='tests/fixtures/domains/diamond_olg_positive.ttl'
MODEL='ontology/domains/macroeconomics/diamond-overlapping-generations-growth.ttl'
EVOL='ontology/domains/macroeconomics/macroeconomic-model-evolution.ttl'
SHAPES=['constraints/domains/macroeconomics/macroeconomic-models.ttl','constraints/domains/macroeconomics/macroeconomic-model-evolution.ttl','constraints/domains/macroeconomics/diamond-overlapping-generations-growth.ttl','constraints/benchmarks/macroeconomics/diamond-olg-benchmark.ttl']
def load(rel):return Graph().parse(ROOT/rel,format='turtle')
def fixture():return load(FIX)
def vocabulary():
 out=Graph()
 for name in (MODEL,EVOL,'ontology/domains/macroeconomics/macroeconomic-models.ttl','ontology/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl','ontology/extensions/epistemology/epistemic-guardian.ttl','ontology/foundations/context.ttl'):
  out+=load(name)
 return out
def local_conforms(g):
 """Deliberately bounded fallback for environments without pySHACL; CI must run full SHACL."""
 sh=Graph()
 for path in SHAPES:sh+=load(path)
 vocab=vocabulary()
 def isa(node,cls):
  pending=list(g.objects(node,RDF.type));seen=set()
  while pending:
   k=pending.pop()
   if k==cls:return True
   if k in seen:continue
   seen.add(k);pending+=list(vocab.objects(k,RDFS.subClassOf))
  return False
 nodes=set(g.subjects(RDF.type,None))
 for shape in sh.subjects(RDF.type,URIRef('http://www.w3.org/ns/shacl#NodeShape')):
  ns=Namespace('http://www.w3.org/ns/shacl#');target=sh.value(shape,ns.targetClass)
  for node in nodes:
   if not isa(node,target):continue
   for ps in sh.objects(shape,ns.property):
    pred=sh.value(ps,ns.path);vs=list(g.objects(node,pred));mn=sh.value(ps,ns.minCount);mx=sh.value(ps,ns.maxCount)
    if mn is not None and len(vs)<int(mn):return False
    if mx is not None and len(vs)>int(mx):return False
    dt=sh.value(ps,ns.datatype)
    if dt is not None and any(v.datatype!=dt for v in vs):return False
    cl=sh.value(ps,ns['class'])
    if cl is not None and any(not isa(v,cl) for v in vs):return False
    x=sh.value(ps,ns['in'])
    if x is not None and any(v not in Collection(sh,x) for v in vs):return False
 for rev in g.subjects(RDF.type,E.EconomicModelRevision):
  child=g.value(rev,E.emrChildModel)
  if child in set(g.objects(rev,E.emrParentModel)):return False
  if not list(g.objects(rev,E.emrAssumptionChange)) and not list(g.objects(rev,E.emrEquationChange)):return False
 for change in g.subjects(RDF.type,E.EconomicAssumptionChange):
  op=str(g.value(change,E.emrChangeOperation))
  if op in ('remove','relax','strengthen','replace','retain') and not g.value(change,E.emrAssumptionBefore):return False
  if op in ('add','relax','strengthen','replace','retain') and not g.value(change,E.emrAssumptionAfter):return False
 for change in g.subjects(RDF.type,E.EconomicEquationChange):
  op=str(g.value(change,E.emrEquationOperation))
  if op in ('remove','replace','retain') and not g.value(change,E.emrEquationBefore):return False
  if op in ('add','replace','retain') and not g.value(change,E.emrEquationAfter):return False
 for m in g.subjects(RDF.type,E.DiamondOverlappingGenerationsModel):
  for f,b in ((E.diaCohort,E.diaCohortModel),(E.diaHousehold,E.diaHouseholdModel),(E.diaBudget,E.diaBudgetModel),(E.diaEuler,E.diaEulerModel),(E.diaCapital,E.diaCapitalModel)):
   if any((v,b,m) not in g for v in g.objects(m,f)):return False
 for eq in g.subjects(RDF.type,E.DiamondSteadyStateCandidate):
  if g.value(eq,E.mmCandidateModel)!=g.value(eq,E.diaCandidateModel):return False
 for ass in g.subjects(RDF.type,E.DiamondEfficiencyAssessment):
  m=g.value(ass,E.diaEfficiencyModel)
  if any((v,E.diaCandidateModel,m) not in g for v in g.objects(ass,E.diaEfficiencyCandidate)):return False
 for c in g.subjects(RDF.type,E.DiamondConditionalClaim):
  m=g.value(c,E.diaClaimModel)
  if g.value(c,E.mmClaimModel)!=m:return False
  if any((a,E.mmAssumptionModel,m) not in g for a in g.objects(c,E.diaClaimAssumption)):return False
 for x in g.subjects(RDF.type,E.DiamondEmpiricalTransfer):
  if str(g.value(x,E.diaTransferStatus))=='supported':
   c=g.value(x,E.diaTransferClaim)
   if not g.value(x,E.diaTransferEvidence):return False
   if not any((w,E.guardianWarrantPremise,c) in g for w in g.objects(x,E.diaTransferWarrant)):return False
 return True
def conforms(g):
 try:from pyshacl import validate
 except ImportError:return local_conforms(g)
 shapes=Graph()
 for item in SHAPES:shapes+=load(item)
 ok,_,report=validate(data_graph=g,shacl_graph=shapes,ont_graph=vocabulary(),inference='rdfs',advanced=True)
 if not ok:
  import sys
  print('Diamond pySHACL validation report:', report, file=sys.stderr)
 return bool(ok)
def test_locks():
 assert check('macroeconomic-model-evolution')==(37,32)
 assert check()==(38,45)
def assert_positive_conforms(g):
 """Include real SHACL failure details in JUnit evidence, not only captured stderr."""
 if importlib.util.find_spec('pyshacl') is None:
  assert conforms(g)
  return
 from pyshacl import validate
 shapes=Graph()
 for item in SHAPES:shapes+=load(item)
 valid,_,report=validate(data_graph=g,shacl_graph=shapes,ont_graph=vocabulary(),inference='rdfs',advanced=True)
 assert bool(valid), str(report)

def test_fixture():
 assert_positive_conforms(fixture())
def test_open_world_family_membership():
 g=fixture();assert len(list(g.objects(D.novelModel,E.mmFamily)))==3
 assert (D.unclassifiedModel,RDF.type,E.ModelSpecification) in g
 assert not list(g.objects(D.unclassifiedModel,E.mmFamily))
 assert (E.MacroeconomicModelCase,RDFS.subClassOf,E.ModelSpecification) in load('ontology/domains/macroeconomics/macroeconomic-models.ttl')
 assert not list(load(EVOL).triples((None,OWL.equivalentClass,None)))
 assert (D.novelModel,RDF.type,E.DiamondOverlappingGenerationsModel) not in g
 assert (D.novelModel,RDF.type,E.RamseyCassKoopmansModel) not in g
 assert (D.novelModel,RDF.type,E.SolowSwanModel) not in g
def test_no_automatic_truth():
 g=fixture()
 assert str(g.value(D.impact,E.emrImpactStatus))=='unresolved'
 assert str(g.value(D.efficiency,E.diaEfficiencyStatus))=='unresolved'
 assert str(g.value(D.transfer,E.diaTransferStatus))=='unresolved'
 assert not list(load(EVOL).triples((None,OWL.equivalentClass,None)))
@pytest.mark.parametrize('node,predicate',[('model','mmSource'),('model','mmFamily'),('model','diaCohort'),('model','diaHousehold'),('model','diaProduction'),('model','diaBudget'),('model','diaEuler'),('model','diaCapital'),('young','diaCohortTiming'),('household','diaHouseholdObjective'),('production','diaProductionText'),('budget','diaBudgetText'),('euler','diaEulerText'),('capital','diaCapitalText'),('claim','diaClaimAssumption'),('claim','diaClaimScope'),('transfer','diaTransferStatus'),('novelRegistration','emrNovelSource'),('novelRegistration','emrNovelModel'),('revision','emrChildModel'),('revision','emrSource'),('changedAssumption','emrChangeOperation'),('impact','emrImpactStatus')])
def test_missing_required(node,predicate):
 g=fixture();g.remove((D[node],E[predicate],None));assert not conforms(g)
@pytest.mark.parametrize('case',['wrong_cohort_owner','wrong_euler_owner','wrong_candidate_model','wrong_efficiency_model','borrowed_assumption','cross_model_claim','supported_without_evidence','bad_change_operation','missing_old_assumption','missing_new_assumption','self_parent_revision','unsupported_equivalence','missing_model_family','reintroduce_family_limit','unlinked_revision'])
def test_adversarial(case):
 g=fixture()
 if case=='wrong_cohort_owner':g.set((D.young,E.diaCohortModel,D.novelModel))
 if case=='wrong_euler_owner':g.set((D.euler,E.diaEulerModel,D.novelModel))
 if case=='wrong_candidate_model':g.set((D.steady,E.mmCandidateModel,D.novelModel))
 if case=='wrong_efficiency_model':g.set((D.efficiency,E.diaEfficiencyModel,D.novelModel))
 if case=='borrowed_assumption':g.set((D.turnover,E.mmAssumptionModel,D.novelModel))
 if case=='cross_model_claim':g.set((D.claim,E.mmClaimModel,D.novelModel))
 if case=='supported_without_evidence':g.set((D.transfer,E.diaTransferStatus,Literal('supported',datatype=XSD.string)))
 if case=='bad_change_operation':g.set((D.changedAssumption,E.emrChangeOperation,Literal('invented-proof',datatype=XSD.string)))
 if case=='missing_old_assumption':g.remove((D.changedAssumption,E.emrAssumptionBefore,None))
 if case=='missing_new_assumption':g.remove((D.changedAssumption,E.emrAssumptionAfter,None))
 if case=='self_parent_revision':g.set((D.revision,E.emrParentModel,D.novelModel))
 if case=='unsupported_equivalence':
  g.add((D.same,RDF.type,E.EconomicModelEquivalenceAssessment));g.add((D.same,E.emrEquivalenceStatus,Literal('proved',datatype=XSD.string)))
 if case=='missing_model_family':
  g.remove((D.novelModel,E.mmFamily,None))
  assert_positive_conforms(g)
  return
 if case=='reintroduce_family_limit':
  # Four memberships must remain valid: the old two-family ceiling is invalid.
  g.add((D.novelModel,E.mmFamily,D.familyFour));g.add((D.familyFour,RDF.type,E.MacroeconomicModelFamily));assert_positive_conforms(g);return
 if case=='unlinked_revision':g.remove((D.revision,E.emrAssumptionChange,None))
 assert not conforms(g),case
@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pySHACL unavailable locally')
def test_real_pyshacl():
 assert_positive_conforms(fixture());g=fixture();g.set((D.euler,E.diaEulerModel,D.novelModel));assert not conforms(g)
