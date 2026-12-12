"""Epistemic Guardian: genuine attribution is not proof of resilience."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL, SH, XSD
from scripts.check_epistemic_guardian_profile import check
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:guardian-example:')
def load(path):return Graph().parse(ROOT/path,format='turtle')
def fixture():return load('tests/fixtures/epistemology/guardian_rating_positive.ttl')
def ontology_graph():
 g=Graph()
 for path in [
 'ontology/extensions/epistemology/epistemic-guardian.ttl',
 'ontology/extensions/epistemology/epistemic-evaluation.ttl',
 'ontology/foundations/epistemology.ttl',
 'ontology/foundations/context.ttl',
 'ontology/core/agents.ttl']:
  g+=load(path)
 return g
def fallback_validate(g):
 """Local structural/Sparql-equivalent regression; not a SHACL-engine substitute."""
 paths={
 E.GuardianAuthorityScope: [('guardianScopeSource',1,1),('guardianScopeProposition',1,1),('guardianScopeDescription',1,1)],
 E.GuardianRecordAuthentication: [('guardianAuthAssertion',1,1),('guardianAuthSource',1,1),('guardianAuthScope',1,1),('guardianAuthMethod',1,1),('guardianAuthStatus',1,1)],
 E.GuardianInferenceWarrant: [('guardianWarrantConclusion',1,1),('guardianWarrantPremise',1,None),('guardianWarrantContext',1,1),('guardianWarrantDisposition',1,1),('guardianWarrantLimitation',1,1)],
 E.GuardianInferenceChallenge: [('guardianChallengeWarrant',1,1)],
 E.GuardianRelianceRecord: [('guardianReliantAgent',1,1),('guardianReliedProposition',1,1),('guardianRelianceDescription',1,1)],
 E.GuardianEpistemicDisposition: [('guardianDispositionProposition',1,1),('guardianDispositionContext',1,1),('guardianDispositionStatus',1,1)],
 E.GuardianBeliefRevision: [('guardianRevisionEarlier',1,1),('guardianRevisionLater',1,1),('guardianRevisionEvidence',1,None),('guardianRevisionExplanation',1,1)],
 }
 for klass,fields in paths.items():
  for node in g.subjects(RDF.type,klass):
   for name,mincount,maxcount in fields:
    n=len(list(g.objects(node,E[name])))
    if n<mincount or (maxcount and n>maxcount):return False
 for node in g.subjects(RDF.type,E.GuardianRecordAuthentication):
  assertn=g.value(node,E.guardianAuthAssertion);scope=g.value(node,E.guardianAuthScope);src=g.value(node,E.guardianAuthSource)
  if str(g.value(node,E.guardianAuthStatus)) not in {'verified','contested','unverified'}:return False
  if not assertn or not scope or not src:return False
  proposition=g.value(assertn,E.assertsContent);provenance=g.value(assertn,E.hasProvenance)
  if not proposition or not provenance or not g.value(provenance,E.sourceVersion):return False
  if src!=g.value(scope,E.guardianScopeSource) or src!=g.value(provenance,E.sourceVersion) or proposition!=g.value(scope,E.guardianScopeProposition):return False
 for node in g.subjects(RDF.type,E.GuardianInferenceWarrant):
  status=str(g.value(node,E.guardianWarrantDisposition))
  if status not in {'supported','challenged','unresolved','withdrawn'}:return False
  if status=='supported' and not any(not isinstance(ev,Literal) and any(not isinstance(source,Literal) for source in g.objects(ev,E.evidenceSource)) for ev in g.objects(node,E.guardianWarrantEvidence)):return False
 for node in g.subjects(RDF.type,E.GuardianInferenceChallenge):
  if not (g.value(node,E.guardianChallengeEvidence) or g.value(node,E.guardianChallengeDefeater)):return False
 for node in g.subjects(RDF.type,E.GuardianEpistemicDisposition):
  if str(g.value(node,E.guardianDispositionStatus)) not in {'supported','challenged','unresolved','withdrawn'}:return False
  if str(g.value(node,E.guardianDispositionStatus))=='supported':
   historical=any((r,E.guardianRevisionEarlier,node) in g and g.value(r,E.guardianRevisionLater) for r in g.subjects(RDF.type,E.GuardianBeliefRevision))
   if not historical:
    claim=g.value(node,E.guardianDispositionProposition);ctx=g.value(node,E.guardianDispositionContext)
    acceptable=any(g.value(w,E.guardianWarrantConclusion)==claim and g.value(w,E.guardianWarrantContext)==ctx and str(g.value(w,E.guardianWarrantDisposition))=='supported' and any(not isinstance(ev,Literal) and any(not isinstance(source,Literal) for source in g.objects(ev,E.evidenceSource)) for ev in g.objects(w,E.guardianWarrantEvidence)) for w in g.objects(node,E.guardianDispositionWarrant))
    if not acceptable:return False
 for node in g.subjects(RDF.type,E.GuardianBeliefRevision):
  old=g.value(node,E.guardianRevisionEarlier);new=g.value(node,E.guardianRevisionLater)
  if not old or not new:return False
  successors = (~E.guardianRevisionEarlier / E.guardianRevisionLater) * "*"
  if (new, successors, old) in g:return False
  if old==new or g.value(old,E.guardianDispositionProposition)!=g.value(new,E.guardianDispositionProposition):return False
  if g.value(old,E.guardianDispositionContext)!=g.value(new,E.guardianDispositionContext):return False
  if g.value(old,E.guardianDispositionStatus)==g.value(new,E.guardianDispositionStatus):return False
 return True

def validate(g):return fallback_validate(g)

def test_pyshacl_real_engine():
 pyshacl=pytest.importorskip('pyshacl')
 shapes=load('constraints/extensions/epistemology/epistemic-guardian.ttl')
 for case,expected in [('positive',True),('source_mismatch',False)]:
  g=fixture()
  if case=='source_mismatch':
   g.set((X.recordAuthentication,E.guardianAuthSource,X.otherSource));g.add((X.otherSource,RDF.type,E.SourceVersion))
  result,_,report=pyshacl.validate(data_graph=g,shacl_graph=shapes,ont_graph=ontology_graph(),inference='rdfs',advanced=True)
  assert result is expected, f'{case}: {report}'

def test_lock():assert check()[0]==34
def test_key_distinctions():
 g=load('ontology/extensions/epistemology/epistemic-guardian.ttl')
 assert (E.GuardianInferenceWarrant,RDFS.subClassOf,E.InformationContent) in g
 assert (E.GuardianRelianceRecord,RDFS.subClassOf,E.InformationContent) in g
 assert not list(g.triples((None,OWL.equivalentClass,None)))
 assert not list(g.triples((None,OWL.equivalentProperty,None)))
def test_ratings_are_not_resilience():
 g=fixture()
 assert (X.ratingAssertion,E.assertsContent,X.ratingStatement) in g
 assert (X.resilienceWarrant,E.guardianWarrantConclusion,X.resilienceClaim) in g
 assert (X.recordAuthentication,E.guardianAuthStatus,Literal('verified',datatype=XSD.string)) in g
 assert (X.resilienceWarrant,E.guardianWarrantDisposition,Literal('unresolved',datatype=XSD.string)) in g
 assert (X.bank,E.guardianReliedProposition,None) not in g
 assert len(list(g.objects(X.sharedEvidence,E.evidenceDependenceMember)))==2
 assert (X.resilienceClaim,RDF.type,OWL.NamedIndividual) not in g
@pytest.mark.parametrize('scenario',[
 'positive','no_source','false_status','no_scope','source_mismatch','scope_mismatch','missing_premise','no_limitation',
 'no_reliant_agent','no_challenge_evidence','revision_same_status','revision_diff_proposition','revision_diff_context',
 'no_revision_evidence','unjustified_claim_target','no_provenance','no_assertion_content','supported_no_evidence',
])
def test_adversarial_shacl(scenario):
 g=fixture()
 if scenario=='no_source':g.remove((X.recordAuthentication,E.guardianAuthSource,None))
 elif scenario=='false_status':g.set((X.recordAuthentication,E.guardianAuthStatus,Literal('truth',datatype=XSD.string)))
 elif scenario=='no_scope':g.remove((X.recordAuthentication,E.guardianAuthScope,None))
 elif scenario=='source_mismatch':g.set((X.recordAuthentication,E.guardianAuthSource,X.otherSource));g.add((X.otherSource,RDF.type,E.SourceVersion))
 elif scenario=='scope_mismatch':g.set((X.ratingScope,E.guardianScopeProposition,X.resilienceClaim))
 elif scenario=='missing_premise':g.remove((X.resilienceWarrant,E.guardianWarrantPremise,None))
 elif scenario=='no_limitation':g.remove((X.resilienceWarrant,E.guardianWarrantLimitation,None))
 elif scenario=='no_reliant_agent':g.remove((X.reliance,E.guardianReliantAgent,None))
 elif scenario=='no_challenge_evidence':g.remove((X.challenge,E.guardianChallengeEvidence,None))
 elif scenario=='revision_same_status':g.set((X.revisedDisposition,E.guardianDispositionStatus,Literal('supported',datatype=XSD.string)))
 elif scenario=='revision_diff_proposition':g.set((X.revisedDisposition,E.guardianDispositionProposition,X.ratingStatement))
 elif scenario=='revision_diff_context':g.set((X.revisedDisposition,E.guardianDispositionContext,X.otherContext));g.add((X.otherContext,RDF.type,E.EpistemicEvaluationContext))
 elif scenario=='no_revision_evidence':g.remove((X.revision,E.guardianRevisionEvidence,None))
 elif scenario=='no_provenance':g.remove((X.ratingAssertion,E.hasProvenance,None))
 elif scenario=='no_assertion_content':g.remove((X.ratingAssertion,E.assertsContent,None))
 elif scenario=='supported_no_evidence':g.set((X.resilienceWarrant,E.guardianWarrantDisposition,Literal('supported',datatype=XSD.string)));g.remove((X.resilienceWarrant,E.guardianWarrantEvidence,None))
 elif scenario=='unjustified_claim_target':g.remove((X.resilienceWarrant,E.guardianWarrantConclusion,None))
 assert validate(g) is (scenario=='positive'),scenario


@pytest.mark.parametrize('case,expected', [
    ('original', True), ('cycle', False), ('three_record_cycle', False),
    ('unsupported_return', False), ('fresh_supported_return', True),
])
def test_revision_histories_can_reinstate_a_view_with_a_new_record(case, expected):
    from pyshacl import validate as validate_shapes
    g = fixture()
    if case != 'original':
        for predicate, obj in list(g.predicate_objects(X.priorDisposition)):
            g.add((X.thirdDisposition, predicate, obj))
        for predicate, obj in list(g.predicate_objects(X.revision)):
            g.add((X.secondRevision, predicate, obj))
        g.set((X.secondRevision, E.guardianRevisionEarlier, X.revisedDisposition))
        g.set((X.secondRevision, E.guardianRevisionLater,
               X.priorDisposition if case == 'cycle' else X.thirdDisposition))
        if case == 'three_record_cycle':
            g.set((X.thirdDisposition, E.guardianDispositionStatus, Literal('withdrawn', datatype=XSD.string)))
            for predicate, obj in list(g.predicate_objects(X.revision)):
                g.add((X.thirdRevision, predicate, obj))
            g.set((X.thirdRevision, E.guardianRevisionEarlier, X.thirdDisposition))
            g.set((X.thirdRevision, E.guardianRevisionLater, X.priorDisposition))
        if case == 'cycle':
            g.remove((X.thirdDisposition, None, None))
        if case == 'fresh_supported_return':
            g.set((X.resilienceWarrant, E.guardianWarrantDisposition, Literal('supported', datatype=XSD.string)))
    shapes = load('constraints/extensions/epistemology/epistemic-guardian.ttl')
    ok, _, report = validate_shapes(g, shacl_graph=shapes, ont_graph=ontology_graph(), inference='rdfs')
    assert bool(ok) == expected, str(report)
    assert fallback_validate(g) == expected
