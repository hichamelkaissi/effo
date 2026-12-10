"""Phase 4.3a: conditional Solow predictions, not empirical truth from authority."""
from pathlib import Path
import pytest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,SH,XSD,Literal
from rdflib.collection import Collection
from scripts.check_solow_swan_growth_profile import check
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
S=Namespace('urn:effo:solow-case/')
ONTO='ontology/domains/macroeconomics/solow-swan-growth.ttl'
SHAPES='constraints/domains/macroeconomics/solow-swan-growth.ttl'
BENCHMARK_SHAPES='constraints/benchmarks/macroeconomics/solow-swan-benchmark.ttl'
def benchmark_shapes():return load(SHAPES)+load(BENCHMARK_SHAPES)
FIXTURE='tests/fixtures/domains/solow_swan_growth_positive.ttl'
def load(path):return Graph().parse(ROOT/path,format='turtle')
def fixture():return load(FIXTURE)
def ontology():
 g=Graph()
 for f in (ONTO,'ontology/domains/macroeconomics/macroeconomic-models.ttl', 'ontology/extensions/epistemology/epistemic-guardian.ttl', 'ontology/foundations/context.ttl', 'ontology/foundations/epistemology.ttl'):
  g+=load(f)
 return g
def local_validate(g):
 """Structural fallback used only without pySHACL. Real engine runs in CI."""
 sh=benchmark_shapes();on=ontology()
 def isa(n,c):
  todo=list(g.objects(n,RDF.type));seen=set()
  while todo:
   t=todo.pop()
   if t==c:return True
   if t in seen:continue
   seen.add(t);todo.extend(on.objects(t,RDFS.subClassOf))
  return False
 for shp in sh.subjects(RDF.type,SH.NodeShape):
  target=sh.value(shp,SH.targetClass)
  for node in set(g.subjects(RDF.type,None)):
   if not isa(node,target):continue
   for ps in sh.objects(shp,SH.property):
    p=sh.value(ps,SH.path);vals=list(g.objects(node,p));mn=sh.value(ps,SH.minCount)
    if mn is not None and len(vals)<int(mn):return False
    mx=sh.value(ps,SH.maxCount)
    if mx is not None and len(vals)>int(mx):return False
    dt=sh.value(ps,SH.datatype)
    if dt and any(v.datatype!=dt for v in vals):return False
    cl=sh.value(ps,SH['class'])
    if cl and any(not isa(v,cl) for v in vals):return False
    allowed=sh.value(ps,SH['in'])
    if allowed and any(v not in Collection(sh,allowed) for v in vals):return False
 for m in g.subjects(RDF.type,E.SolowSwanModel):
  for pred,back in ((E.solowProduction,E.solowModelOfFunction),(E.solowDynamics,E.solowModelOfDynamics),(E.solowParameter,E.solowModelOfParameter)):
   if any((x,back,m) not in g for x in g.objects(m,pred)):return False
 for cl in g.subjects(RDF.type,E.SolowComparativeStaticClaim):
  if any((a,E.mmAssumptionModel,g.value(cl,E.mmClaimModel)) not in g for a in g.objects(cl,E.mmClaimPremise)):return False
 for x in g.subjects(RDF.type,E.SolowEmpiricalTransferAssessment):
  st=str(g.value(x,E.solowTransferStatus))
  if st=='supported':
   if len(list(g.objects(x,E.solowTransferStatus)))!=1:return False
   ctx=g.value(x,E.solowTransferContext);claim=g.value(x,E.solowTransferClaim)
   ok=False
   for w in g.objects(x,E.solowTransferWarrant):
    if str(g.value(w,E.guardianWarrantDisposition))!='supported' or g.value(w,E.guardianWarrantContext)!=ctx or (w,E.guardianWarrantPremise,claim) not in g:continue
    if not g.value(w,E.guardianWarrantConclusion):continue
    for ev in g.objects(x,E.solowTransferEvidence):
     if (w,E.guardianWarrantEvidence,ev) in g and not isinstance(ev,Literal) and any(not isinstance(source,Literal) for source in g.objects(ev,E.evidenceSource)):ok=True
   if not ok:return False
  for w in g.objects(x,E.solowTransferWarrant):
   if (w,E.guardianWarrantPremise,g.value(x,E.solowTransferClaim)) not in g:return False
 return True
def conforms(g):
 try:from pyshacl import validate
 except ImportError:return local_validate(g)
 valid,_,report=validate(data_graph=g,shacl_graph=benchmark_shapes(),ont_graph=ontology(),inference='rdfs',advanced=True)
 return bool(valid)
def test_lock():assert check()==(35,42)
def test_positive():assert conforms(fixture())
def test_model_is_a_model_not_an_observation():
 o=load(ONTO)
 assert (E.SolowSwanModel,RDFS.subClassOf,E.MacroeconomicModelCase) in o
 assert (E.SolowComparativeStaticClaim,RDFS.subClassOf,E.MacroTheoreticalClaim) in o
 assert (E.SolowEmpiricalTransferAssessment,RDFS.subClassOf,E.InformationContent) in o
 assert not list(o.triples((None,OWL.equivalentClass,None)))
def test_empirical_convergence_is_not_inferred():
 g=fixture();assert str(g.value(S.transfer,E.solowTransferStatus))=='unresolved'
 assert (S.transfer,E.solowTransferEvidence,None) not in g
 assert str(g.value(S.transferWarrant,E.guardianWarrantDisposition))=='unresolved'
 assert (S.model,RDF.type,E.MacroeconomicAggregate) not in g
@pytest.mark.parametrize('node,p',[
 ('model','mmSource'),('model','mmFamily'),('model','solowProduction'),('model','solowDynamics'),('model','solowParameter'),
 ('production','solowProductionExpression'),('production','solowAssumptionDescription'),('dynamics','solowEquation'),
 ('steady','mmCandidateModel'),('conditionalClaim','mmClaimPremise'),('conditionalClaim','mmClaimSource'),
 ('conditionalClaim','solowClaimScope'),('transfer','solowTransferLimitations'),('transfer','solowTransferContext'),
 ('transferWarrant','guardianWarrantPremise'),('calibration','solowCalibrationSource')])
def test_required_fields(node,p):
 g=fixture()
 # Removing one of several parameters is not sufficient; remove them all.
 if node=='model' and p=='solowParameter':g.remove((S.model,E.solowParameter,None))
 else:g.remove((S[node],E[p],None))
 assert not conforms(g)
@pytest.mark.parametrize('change',[
 'wrong_production_model','wrong_dynamics_model','wrong_parameter_model','wrong_claim_model',
 'false_empirical_support','unsupported_warrant','unqualified_candidate',
 'unqualified_claim','missing_empirical_warrant',
])
def test_adversarial(change):
 g=fixture()
 if change=='wrong_production_model':g.set((S.production,E.solowModelOfFunction,S.otherModel));g.add((S.otherModel,RDF.type,E.SolowSwanModel))
 if change=='wrong_dynamics_model':g.set((S.dynamics,E.solowModelOfDynamics,S.otherModel));g.add((S.otherModel,RDF.type,E.SolowSwanModel))
 if change=='wrong_parameter_model':g.set((S.savingRate,E.solowModelOfParameter,S.otherModel));g.add((S.otherModel,RDF.type,E.SolowSwanModel))
 if change=='wrong_claim_model':g.set((S.conditionalClaim,E.mmClaimModel,S.otherModel));g.add((S.otherModel,RDF.type,E.SolowSwanModel))
 if change=='false_empirical_support':g.set((S.transfer,E.solowTransferStatus,Literal('supported',datatype=XSD.string)))
 if change=='unsupported_warrant':g.set((S.transferWarrant,E.guardianWarrantPremise,S.otherClaim))
 if change=='unqualified_candidate':g.set((S.steady,E.solowCandidateStatus,Literal('proven-true',datatype=XSD.string)))
 if change=='unqualified_claim':g.set((S.conditionalClaim,E.mmClaimKind,Literal('empirically-proven',datatype=XSD.string)))
 if change=='missing_empirical_warrant':g.remove((S.transfer,E.solowTransferWarrant,None));g.set((S.transfer,E.solowTransferStatus,Literal('supported',datatype=XSD.string)))
 assert not conforms(g),change
@pytest.mark.skipif(__import__('importlib').util.find_spec('pyshacl') is None,reason='pySHACL not locally installed')
def test_real_pyshacl_cross_model_and_warrant():
 assert conforms(fixture())
 g=fixture();g.set((S.production,E.solowModelOfFunction,S.otherModel));assert not conforms(g)
 g=fixture();g.set((S.transfer,E.solowTransferStatus,Literal('supported',datatype=XSD.string)));assert not conforms(g)
