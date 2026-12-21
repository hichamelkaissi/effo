from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-risk-responses-and-resilience.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/responses-and-resilience-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/systemic-response/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicRiskResponsesAndResilienceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 @classmethod
 def inferred(cls,assertions):
  g=Graph();g+=assertions
  while True:
   size=len(g)
   for s,p,o in list(g):
    for q in cls.all.transitive_objects(p,RDFS.subPropertyOf):
     g.add((s,q,o))
     for d in cls.all.objects(q,RDFS.domain):g.add((s,RDF.type,d))
     for r in cls.all.objects(q,RDFS.range):
      if isinstance(o,URIRef):g.add((o,RDF.type,r))
    if p==RDF.type:
     for t in cls.all.transitive_objects(o,RDFS.subClassOf):g.add((s,RDF.type,t))
   if len(g)==size:return g
 def test_import_closure_and_reused_vocabulary(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  todo=heads[:];seen=set();closure=Graph()
  while todo:
   h=todo.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved import {h}');seen.add(h);closure+=self.index[h];todo.extend(self.index[h].objects(h,OWL.imports))
  for term in (E.RiskResponseSpecification,E.PolicyInterventionDescription,E.PolicyEffectAssessment,E.SystemicRiskAssessment,E.SystemicRiskSituationSpecification,E.SystemicStressAnalysisSpecification,E.EvidenceAssessment,E.SourceVersion,E.Context,E.Proposition):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for prop in (E.responseSubject,E.responseTrigger,E.responseExpectedEffect,E.responseCondition,E.responseContext,E.responseSource,E.policyEffectAssessmentIntervention,E.policyEffectAssessmentAlternative):self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_selected_rdfs_generalisation(self):
  g=self.inferred(self.fixture)
  for node,types in ((X.policy,(E.SystemicPolicyInterventionDescription,E.SystemicRiskResponseSpecification,E.RiskResponseSpecification,E.PolicyInterventionDescription,E.InformationContent)),(X.resilience,(E.SystemicResilienceAssessment,E.SystemicRiskAssessment)),(X.policyEffect,(E.SystemicPolicyEffectAssessment,E.PolicyEffectAssessment,E.SystemicRiskAssessment)),(X.risk,(E.SystemicRiskSituationSpecification,)),(X.stress,(E.SystemicStressAnalysisSpecification,)),(X.evidence,(E.EvidenceAssessment,))):
   for typ in types:self.assertIn((node,RDF.type,typ),g)
  for triple in ((X.policy,E.responseSubject,X.system),(X.policy,E.responseTrigger,X.risk),(X.policy,E.responseExpectedEffect,X.effectClaim),(X.policyEffect,E.policyEffectAssessmentIntervention,X.policy),(X.policyEffect,E.policyEffectAssessmentAlternative,X.alternative),(X.resilience,E.systemicRiskAssessmentProposition,X.resilienceClaim)):self.assertIn(triple,g)
 def test_proposals_and_assessments_do_not_assert_execution(self):
  g=self.inferred(self.fixture)
  for node in (X.policy,X.resilience,X.policyEffect,X.effectClaim,X.resilienceClaim):
   for typ in (E.Event,E.EconomicActivity,E.PaymentActivity,E.FinancialLossEvent,E.LegalRule):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.policy,E.responsePlan,X.alternative),g)
 def test_unseen_private_response_generalises_without_policy_classification(self):
  f=Graph();f.add((X.newResponse,E.systemicRiskResponseSubject,X.energyNetwork));f.add((X.newResponse,E.systemicRiskResponseExpectedEffect,X.claim));g=self.inferred(f)
  self.assertIn((X.newResponse,RDF.type,E.RiskResponseSpecification),g);self.assertIn((X.newResponse,E.responseExpectedEffect,X.claim),g)
  self.assertNotIn((X.newResponse,RDF.type,E.PolicyInterventionDescription),g)
  self.assertNotIn((X.newResponse,RDF.type,E.Event),g)
  self.assertFalse(list(g.objects(X.newResponse,E.systemicRiskResponseStressAnalysis)))
 def test_resilience_assessment_does_not_require_response_or_test(self):
  f=Graph();f.add((X.newAssessment,E.systemicResilienceAssessmentSubject,X.hospitalNetwork));g=self.inferred(f)
  self.assertIn((X.newAssessment,RDF.type,E.SystemicRiskAssessment),g)
  self.assertFalse(list(g.objects(X.newAssessment,E.systemicResilienceAssessmentResponse)))
  self.assertFalse(list(g.objects(X.newAssessment,E.systemicResilienceAssessmentStressAnalysis)))
  self.assertNotIn((X.newAssessment,RDF.type,E.Event),g)
 def test_open_schema_and_optional_conditions(self):
  for typ in (E.SystemicRiskResponseSpecification,E.SystemicPolicyInterventionDescription,E.SystemicResilienceAssessment,E.SystemicPolicyEffectAssessment):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertTrue(all(isinstance(v,URIRef) for v in self.module.objects(typ,RDFS.subClassOf)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.systemicPolicyEffectAssessmentIntervention,RDFS.range,E.PolicyInterventionDescription),self.module)
if __name__=='__main__':unittest.main()
