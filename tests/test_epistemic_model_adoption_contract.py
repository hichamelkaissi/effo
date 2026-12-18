"""Open-ended models and evidence-grounded current adoption contracts.

Runs structural fallback in any environment and the same cases via pySHACL in CI.
Historical superseded beliefs remain archivally valid; adopting them anew does not.
"""
from scripts.empirical_transfer import transfer_predicate

import importlib.util
from rdflib import Graph, Namespace, Literal, RDF, XSD
import pytest
from tests.domains.macroeconomics.test_domain_solow_swan_growth import fixture as solow_fixture, conforms as solow_conforms, local_validate as solow_local
from tests.domains.macroeconomics.test_domain_ramsey_cass_koopmans_growth import fixture as ramsey_fixture, conforms as ramsey_conforms, local_validate as ramsey_local
from tests.test_epistemic_guardian import fixture as guardian_fixture, fallback_validate as guardian_local, ontology_graph, load
E=Namespace('https://w3id.org/effo/')
S=Namespace('urn:effo:solow-case/')
R=Namespace('urn:effo:ramsey-case/')
X=Namespace('urn:effo:guardian-example:')

def positive_transfer(model):
 if model=='solow':
  g=solow_fixture();ns=S;stem='solow';transfer=S.transfer;w=S.transferWarrant;claim=S.conditionalClaim;context=S.context
 else:
  g=ramsey_fixture();ns=R;stem='ramsey';transfer=R.transfer;w=R.warrant;claim=R.claim;context=R.context
 target = S.empiricalConclusion if model == 'solow' else R.empiricalClaim
 g.add((transfer,Namespace('urn:effo:empirical-adoption:').targetProposition,target))
 ev=ns.supportingEvidence
 g.add((ev,RDF.type,E.EvidenceItem))
 g.add((ev,E.evidenceSource,ns.romer))
 g.set((transfer,E[transfer_predicate(stem, "Status")],Literal('supported',datatype=XSD.string)))
 g.add((transfer,E[transfer_predicate(stem, "Evidence")],ev))
 g.set((w,E.guardianWarrantDisposition,Literal('supported',datatype=XSD.string)))
 g.add((w,E.guardianWarrantEvidence,ev))
 return g,ns,stem,transfer,w,claim,context,ev

@pytest.mark.parametrize('model', ['solow','ramsey'])
@pytest.mark.parametrize('case', ['valid','withdrawn','challenged','unresolved','wrong_inquiry','missing_proposition','wrong_premise','unshared_evidence','literal_evidence','missing_evidence_source','two_statuses'])
def test_empirical_transfer_requires_live_support(model,case):
 g,ns,stem,transfer,w,claim,context,ev=positive_transfer(model)
 if case in ('withdrawn','challenged','unresolved'):
  g.set((w,E.guardianWarrantDisposition,Literal(case,datatype=XSD.string)))
 elif case=='wrong_inquiry':
  g.set((w,E.guardianWarrantContext,ns.differentInquiry));g.add((ns.differentInquiry,RDF.type,E.EpistemicEvaluationContext))
 elif case=='missing_proposition':g.remove((w,E.guardianWarrantConclusion,None))
 elif case=='wrong_premise':g.set((w,E.guardianWarrantPremise,ns.unrelatedTheory))
 elif case=='unshared_evidence':
  g.remove((w,E.guardianWarrantEvidence,ev));g.add((w,E.guardianWarrantEvidence,ns.otherEvidence));g.add((ns.otherEvidence,RDF.type,E.EvidenceItem))
 elif case=='literal_evidence':
  g.remove((w,E.guardianWarrantEvidence,ev));g.add((w,E.guardianWarrantEvidence,Literal('placeholder')))
 elif case=='missing_evidence_source':g.remove((ev,E.evidenceSource,None))
 elif case=='two_statuses':g.add((transfer,E[transfer_predicate(stem, "Status")],Literal('unresolved',datatype=XSD.string)))
 check=solow_conforms if model=='solow' else ramsey_conforms
 fallback=solow_local if model=='solow' else ramsey_local
 assert fallback(g) is (case=='valid'), (model,case,'fallback')
 assert check(g) is (case=='valid'), (model,case,'engine')

@pytest.mark.parametrize('case', ['historical','valid_current','no_warrant','withdrawn_warrant','wrong_context','wrong_claim','literal_evidence','missing_evidence_source'])
def test_current_guardian_adoption_vs_archival_belief(case):
 g=guardian_fixture()
 if case=='historical':
  assert guardian_local(g)
 else:
  # New independent disposition: unlike the superseded old record, this is current.
  g.add((X.currentAdoption,RDF.type,E.GuardianEpistemicDisposition))
  g.add((X.currentAdoption,E.guardianDispositionProposition,X.resilienceClaim))
  g.add((X.currentAdoption,E.guardianDispositionContext,X.epistemicContext))
  g.add((X.currentAdoption,E.guardianDispositionStatus,Literal('supported',datatype=XSD.string)))
  if case!='no_warrant':g.add((X.currentAdoption,E.guardianDispositionWarrant,X.resilienceWarrant))
  if case in ('valid_current','wrong_context','wrong_claim','literal_evidence','missing_evidence_source'):
   g.set((X.resilienceWarrant,E.guardianWarrantDisposition,Literal('supported',datatype=XSD.string)))
  if case=='wrong_context':g.set((X.resilienceWarrant,E.guardianWarrantContext,X.otherContext))
  if case=='wrong_claim':g.set((X.resilienceWarrant,E.guardianWarrantConclusion,X.ratingStatement))
  if case=='literal_evidence':
   g.remove((X.resilienceWarrant,E.guardianWarrantEvidence,None));g.add((X.resilienceWarrant,E.guardianWarrantEvidence,Literal('placeholder')))
  if case=='missing_evidence_source':g.remove((X.loanEvidence,E.evidenceSource,None))
 assert guardian_local(g) is (case in ('historical','valid_current')), (case,'fallback')
 if importlib.util.find_spec('pyshacl') is not None:
  from pyshacl import validate
  shapes=load('constraints/extensions/epistemology/epistemic-guardian.ttl')
  ok,_,report=validate(g,shacl_graph=shapes,ont_graph=ontology_graph(),inference='rdfs',advanced=True)
  assert bool(ok) is (case in ('historical','valid_current')), (case,str(report))

def test_solow_new_parameter_is_not_banned_by_textbook_enumeration():
 g=solow_fixture()
 g.add((S.newParameter,RDF.type,E.SolowGrowthParameter))
 g.add((S.newParameter,E.solowModelOfParameter,S.model))
 g.add((S.newParameter,E.solowParameterName,Literal('human_capital_share',datatype=XSD.string)))
 g.add((S.model,E.solowParameter,S.newParameter))
 assert solow_local(g)
 assert solow_conforms(g)

def test_shared_evidence_does_not_prove_independent_corroboration():
    """Source dependence is preserved as data, never converted to a truth vote."""
    g = guardian_fixture()
    members = set(g.objects(X.sharedEvidence, E.evidenceDependenceMember))
    assert len(members) == 2
    assert (X.resilienceWarrant, E.guardianWarrantConclusion, X.resilienceClaim) in g
    assert str(g.value(X.resilienceWarrant, E.guardianWarrantDisposition)) == 'unresolved'
    # The underlying record of a published rating is still authenticated.
    assert str(g.value(X.recordAuthentication, E.guardianAuthStatus)) == 'verified'


def test_novel_model_has_no_required_named_textbook_family():
    """New work may be registered using the existing general model class."""
    g = Graph()
    g.add((X.unclassifiedTheory, RDF.type, E.ModelSpecification))
    assert not list(g.objects(X.unclassifiedTheory, E.macroeconomicModelCaseFamily))
