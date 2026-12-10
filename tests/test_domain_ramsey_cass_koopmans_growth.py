"""Phase 4.3b: model-indexed Ramsey growth without automatic empirical truth."""
from pathlib import Path
import pytest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,SH,Literal,XSD
from rdflib.collection import Collection
from scripts.check_ramsey_cass_koopmans_profile import check
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
S=Namespace('urn:effo:ramsey-case/')
ONTO='ontology/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl'
SHAPES='constraints/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl'
BENCHMARK_SHAPES='constraints/benchmarks/macroeconomics/ramsey-cass-koopmans-benchmark.ttl'
def benchmark_shapes():return load(SHAPES)+load(BENCHMARK_SHAPES)
FIXTURE='tests/fixtures/domains/ramsey_cass_koopmans_positive.ttl'
def load(p):return Graph().parse(ROOT/p,format='turtle')
def fixture():return load(FIXTURE)
def ontology():
 g=Graph()
 for p in (ONTO,'ontology/domains/macroeconomics/solow-swan-growth.ttl','ontology/domains/macroeconomics/macroeconomic-models.ttl','ontology/extensions/epistemology/epistemic-guardian.ttl','ontology/foundations/context.ttl','ontology/foundations/epistemology.ttl'):
  g+=load(p)
 return g
def local_validate(g):
 sh=benchmark_shapes(); on=ontology()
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
    pred=sh.value(ps,SH.path);vals=list(g.objects(node,pred));mn=sh.value(ps,SH.minCount)
    if mn is not None and len(vals)<int(mn):return False
    dt=sh.value(ps,SH.datatype)
    if dt and any(v.datatype!=dt for v in vals):return False
    cl=sh.value(ps,SH['class'])
    if cl and any(not isa(v,cl) for v in vals):return False
    allowed=sh.value(ps,SH['in'])
    if allowed and any(v not in Collection(sh,allowed) for v in vals):return False
 for model in g.subjects(RDF.type,E.RamseyCassKoopmansModel):
  for f,b in ((E.ramseyHousehold,E.ramseyModelOfHousehold),(E.ramseyFirm,E.ramseyModelOfFirm),(E.ramseyEuler,E.ramseyModelOfEuler),(E.ramseyBoundary,E.ramseyModelOfBoundary),(E.ramseyEquation,E.ramseyModelOfEquation),(E.ramseyFeasibility,E.ramseyModelOfFeasibility)):
   if any((node,b,model) not in g for node in g.objects(model,f)):return False
 for x in g.subjects(RDF.type,E.RamseyOptimalityAssessment):
  m=g.value(x,E.ramseyOptimalityModel)
  for f,b in ((E.ramseyOptimalityEuler,E.ramseyModelOfEuler),(E.ramseyOptimalityBoundary,E.ramseyModelOfBoundary),(E.ramseyOptimalityFeasibility,E.ramseyModelOfFeasibility)):
   if any((node,b,m) not in g for node in g.objects(x,f)):return False
  if str(g.value(x,E.ramseyOptimalityStatus))=='fully-reviewed' and not g.value(x,E.ramseyOptimalityDerivation):return False
  for d in g.objects(x,E.ramseyOptimalityDerivation):
   if not any((cl,E.mmClaimModel,m) in g for cl in g.objects(d,E.mmDerivationClaim)):return False
 for x in g.subjects(RDF.type,E.RamseyComparativeStaticClaim):
  m=g.value(x,E.mmClaimModel)
  if any((a,E.mmAssumptionModel,m) not in g for a in g.objects(x,E.mmClaimPremise)):return False
 for x in g.subjects(RDF.type,E.RamseyEmpiricalTransferAssessment):
  if str(g.value(x,E.ramseyTransferStatus))=='supported':
   if len(list(g.objects(x,E.ramseyTransferStatus)))!=1:return False
   ctx=g.value(x,E.ramseyTransferContext);claim=g.value(x,E.ramseyTransferClaim)
   ok=False
   for w in g.objects(x,E.ramseyTransferWarrant):
    if str(g.value(w,E.guardianWarrantDisposition))!='supported' or g.value(w,E.guardianWarrantContext)!=ctx or (w,E.guardianWarrantPremise,claim) not in g:continue
    if not g.value(w,E.guardianWarrantConclusion):continue
    for ev in g.objects(x,E.ramseyTransferEvidence):
     if (w,E.guardianWarrantEvidence,ev) in g and not isinstance(ev,Literal) and any(not isinstance(source,Literal) for source in g.objects(ev,E.evidenceSource)):ok=True
   if not ok:return False
  for w in g.objects(x,E.ramseyTransferWarrant):
   if (w,E.guardianWarrantPremise,g.value(x,E.ramseyTransferClaim)) not in g:return False
 return True
def conforms(g):
 try:from pyshacl import validate
 except ImportError:return local_validate(g)
 valid,_,report=validate(data_graph=g,shacl_graph=benchmark_shapes(),ont_graph=ontology(),inference='rdfs',advanced=True)
 return bool(valid)
def test_lock():assert check()==(36,57)
def test_positive():assert conforms(fixture())
def test_not_empirically_established():
 g=fixture();assert str(g.value(S.transfer,E.ramseyTransferStatus))=='unresolved'
 assert str(g.value(S.optimality,E.ramseyOptimalityStatus))=='unresolved'
 assert (S.transfer,E.ramseyTransferEvidence,None) not in g
 assert (S.model,RDF.type,E.MacroeconomicAggregate) not in g
def test_necessary_not_sufficient():
 o=load(ONTO)
 assert (E.RamseyEulerCondition,RDFS.subClassOf,E.InformationContent) in o
 assert (E.RamseyComparativeStaticClaim,RDFS.subClassOf,E.MacroTheoreticalClaim) in o
 assert not list(o.triples((None,OWL.equivalentClass,None)))
@pytest.mark.parametrize('node,predicate',[
 ('model','mmSource'),('model','mmFamily'),('model','ramseyHousehold'),('model','ramseyFirm'),('model','ramseyEuler'),('model','ramseyBoundary'),('model','ramseyEquation'),('model','ramseyFeasibility'),
 ('household','ramseyHouseholdObjective'),('household','ramseyPreference'),('preferences','ramseyPreferenceText'),
 ('euler','ramseyEulerText'),('resource','ramseyEquationText'),('tvc','ramseyBoundaryText'),
 ('optimality','ramseyOptimalityEuler'),('optimality','ramseyOptimalityBoundary'),('optimality','ramseyOptimalityFeasibility'),
 ('claim','mmClaimPremise'),('claim','mmClaimSource'),('transfer','ramseyTransferContext')
])
def test_missing_required(node,predicate):
 g=fixture();g.remove((S[node],E[predicate],None));assert not conforms(g)
@pytest.mark.parametrize('change',[
 'cross_model_euler','cross_model_tvc','cross_model_claim','unsupported_optimum','unverified_derivation','unsupported_empirical_transfer','wrong_warrant_premise','invalid_optimality_status','invalid_transfer_status'
])
def test_adversarial(change):
 g=fixture()
 if change=='cross_model_euler':g.set((S.euler,E.ramseyModelOfEuler,S.otherModel))
 if change=='cross_model_tvc':g.set((S.tvc,E.ramseyModelOfBoundary,S.otherModel))
 if change=='cross_model_claim':g.set((S.claim,E.mmClaimModel,S.otherModel))
 if change=='unsupported_optimum':g.set((S.optimality,E.ramseyOptimalityStatus,Literal('fully-reviewed',datatype=XSD.string)))
 if change=='unverified_derivation':
  g.add((S.optimality,E.ramseyOptimalityDerivation,S.fakeReview));g.add((S.fakeReview,RDF.type,E.MacroModelDerivationAssessment))
 if change=='unsupported_empirical_transfer':g.set((S.transfer,E.ramseyTransferStatus,Literal('supported',datatype=XSD.string)))
 if change=='wrong_warrant_premise':g.set((S.warrant,E.guardianWarrantPremise,S.otherClaim))
 if change=='invalid_optimality_status':g.set((S.optimality,E.ramseyOptimalityStatus,Literal('objective-truth',datatype=XSD.string)))
 if change=='invalid_transfer_status':g.set((S.transfer,E.ramseyTransferStatus,Literal('universally-proven',datatype=XSD.string)))
 assert not conforms(g),change
@pytest.mark.skipif(__import__('importlib').util.find_spec('pyshacl') is None,reason='pySHACL unavailable locally')
def test_real_pyshacl():
 assert conforms(fixture())
 g=fixture();g.set((S.euler,E.ramseyModelOfEuler,S.otherModel));assert not conforms(g)
 g=fixture();g.set((S.transfer,E.ramseyTransferStatus,Literal('supported',datatype=XSD.string)));assert not conforms(g)
