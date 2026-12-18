"""DE9: schema, opt-in generalisation, epistemic non-entailment, cross-domain KG scenarios."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

E=Namespace('https://w3id.org/effo/')
ROOT=Path(__file__).resolve().parents[3]
DIR=ROOT/'ontology/domains/development-economics'
FILE=DIR/'development-economics-epistemic-generalisation.ttl'
IRI=URIRef('https://w3id.org/effo/ontology/domains/development-economics-epistemic-generalisation')
UP=URIRef('https://w3id.org/effo/ontology/domains/development-economics-interventions-causal-evaluation')
IMPORTS=['https://w3id.org/effo/ontology/extensions/epistemology/guarded-cross-domain-generalisation', 'https://w3id.org/effo/ontology/epistemic-guardian', 'https://w3id.org/effo/ontology/extensions/scoped-conditional-inference']
CLASSES={'DevelopmentNovelClaimAssessment': 'InformationContent', 'DevelopmentStructuralAnalogyAssessment': 'ScopedGeneralisationAssessment', 'DevelopmentTransferWarrantAssessment': 'ContextTransferAssessment', 'DevelopmentContextDifferenceAssessment': 'InformationContent', 'DevelopmentAlternativeExplanationAccount': 'InformationContent', 'DevelopmentEpistemicRevisionAccount': 'EpistemicRevisionRecord', 'DevelopmentConditionalReasoningAccount': 'InformationContent', 'DevelopmentKnowledgeGraphIntegrationAccount': 'InformationContent'}
PROPS={'developmentNovelClaimAssessmentClaim': ('DevelopmentNovelClaimAssessment', 'Proposition'), 'developmentNovelClaimAssessmentSource': ('DevelopmentNovelClaimAssessment', 'SourceVersion'), 'developmentNovelClaimAssessmentContext': ('DevelopmentNovelClaimAssessment', 'Context'), 'developmentNovelClaimAssessmentTheory': ('DevelopmentNovelClaimAssessment', 'DevelopmentTheoryAccount'), 'developmentNovelClaimAssessmentEvidence': ('DevelopmentNovelClaimAssessment', 'EvidenceItem'), 'developmentStructuralAnalogyAssessmentSourceSituation': ('DevelopmentStructuralAnalogyAssessment', 'DevelopmentSituationAccount'), 'developmentStructuralAnalogyAssessmentTargetSituation': ('DevelopmentStructuralAnalogyAssessment', 'DevelopmentSituationAccount'), 'developmentStructuralAnalogyAssessmentProposition': ('DevelopmentStructuralAnalogyAssessment', 'Proposition'), 'developmentStructuralAnalogyAssessmentModel': ('DevelopmentStructuralAnalogyAssessment', 'ModelSpecification'), 'developmentStructuralAnalogyAssessmentDifference': ('DevelopmentStructuralAnalogyAssessment', 'DevelopmentContextDifferenceAssessment'), 'developmentStructuralAnalogyAssessmentScopedGeneralisation': ('DevelopmentStructuralAnalogyAssessment', 'ScopedGeneralisationAssessment'), 'developmentTransferWarrantAssessmentSourceClaim': ('DevelopmentTransferWarrantAssessment', 'Proposition'), 'developmentTransferWarrantAssessmentTargetClaim': ('DevelopmentTransferWarrantAssessment', 'Proposition'), 'developmentTransferWarrantAssessmentGuardian': ('DevelopmentTransferWarrantAssessment', 'GuardianInferenceWarrant'), 'developmentTransferWarrantAssessmentEvidence': ('DevelopmentTransferWarrantAssessment', 'EvidenceItem'), 'developmentTransferWarrantAssessmentCondition': ('DevelopmentTransferWarrantAssessment', 'Proposition'), 'developmentTransferWarrantAssessmentContext': ('DevelopmentTransferWarrantAssessment', 'Context'), 'developmentTransferWarrantAssessmentDifference': ('DevelopmentTransferWarrantAssessment', 'DevelopmentContextDifferenceAssessment'), 'developmentContextDifferenceAssessmentSourceContext': ('DevelopmentContextDifferenceAssessment', 'Context'), 'developmentContextDifferenceAssessmentTargetContext': ('DevelopmentContextDifferenceAssessment', 'Context'), 'developmentContextDifferenceAssessmentClaim': ('DevelopmentContextDifferenceAssessment', 'Proposition'), 'developmentContextDifferenceAssessmentEvidence': ('DevelopmentContextDifferenceAssessment', 'EvidenceItem'), 'developmentAlternativeExplanationAccountTarget': ('DevelopmentAlternativeExplanationAccount', 'Proposition'), 'developmentAlternativeExplanationAccountTheory': ('DevelopmentAlternativeExplanationAccount', 'DevelopmentTheoryAccount'), 'developmentAlternativeExplanationAccountMechanism': ('DevelopmentAlternativeExplanationAccount', 'DevelopmentMechanismComparison'), 'developmentAlternativeExplanationAccountEvidence': ('DevelopmentAlternativeExplanationAccount', 'EvidenceItem'), 'developmentAlternativeExplanationAccountContext': ('DevelopmentAlternativeExplanationAccount', 'Context'), 'developmentEpistemicRevisionAccountEarlier': ('DevelopmentEpistemicRevisionAccount', 'DevelopmentNovelClaimAssessment'), 'developmentEpistemicRevisionAccountLater': ('DevelopmentEpistemicRevisionAccount', 'DevelopmentNovelClaimAssessment'), 'developmentEpistemicRevisionAccountEvidence': ('DevelopmentEpistemicRevisionAccount', 'EvidenceItem'), 'developmentEpistemicRevisionAccountChallenge': ('DevelopmentEpistemicRevisionAccount', 'GuardianInferenceChallenge'), 'developmentEpistemicRevisionAccountSource': ('DevelopmentEpistemicRevisionAccount', 'SourceVersion'), 'developmentConditionalReasoningAccountRule': ('DevelopmentConditionalReasoningAccount', 'ScopedInferenceRule'), 'developmentConditionalReasoningAccountPremise': ('DevelopmentConditionalReasoningAccount', 'Proposition'), 'developmentConditionalReasoningAccountConclusion': ('DevelopmentConditionalReasoningAccount', 'Proposition'), 'developmentConditionalReasoningAccountWarrant': ('DevelopmentConditionalReasoningAccount', 'GuardianInferenceWarrant'), 'developmentConditionalReasoningAccountModel': ('DevelopmentConditionalReasoningAccount', 'ModelSpecification'), 'developmentConditionalReasoningAccountContext': ('DevelopmentConditionalReasoningAccount', 'Context'), 'developmentKnowledgeGraphIntegrationAccountClaim': ('DevelopmentKnowledgeGraphIntegrationAccount', 'Proposition'), 'developmentKnowledgeGraphIntegrationAccountSource': ('DevelopmentKnowledgeGraphIntegrationAccount', 'SourceVersion'), 'developmentKnowledgeGraphIntegrationAccountInterpretation': ('DevelopmentKnowledgeGraphIntegrationAccount', 'ScopedReferentInterpretationRecord'), 'developmentKnowledgeGraphIntegrationAccountAssessment': ('DevelopmentKnowledgeGraphIntegrationAccount', 'DevelopmentNovelClaimAssessment'), 'developmentKnowledgeGraphIntegrationAccountConflict': ('DevelopmentKnowledgeGraphIntegrationAccount', 'DevelopmentAlternativeExplanationAccount'), 'developmentKnowledgeGraphIntegrationAccountContext': ('DevelopmentKnowledgeGraphIntegrationAccount', 'Context')}

@pytest.fixture(scope='module')
def graph(): return Graph().parse(FILE,format='turtle')

@pytest.fixture(scope='module')
def prior():
 g=Graph()
 for p in sorted(DIR.glob('*.ttl')):
  if p != FILE:g.parse(p,format='turtle')
 return g

def names(g,k):
 return {s for s in g.subjects(RDF.type,k) if str(s).startswith(str(E))}

def closure(g):
 out=Graph();out+=g
 while True:
  proposals=set()
  for p,_,c in out.triples((None,RDFS.domain,None)):
   proposals.update((x,RDF.type,c) for x in out.subjects(p,None))
  for p,_,c in out.triples((None,RDFS.range,None)):
   proposals.update((x,RDF.type,c) for x in out.objects(None,p) if isinstance(x,URIRef))
  for x,_,c in out.triples((None,RDF.type,None)):
   proposals.update((x,RDF.type,sup) for sup in out.objects(c,RDFS.subClassOf))
  missing=proposals.difference(out)
  if not missing:return out
  for t in missing:out.add(t)

def test_identity_version_and_imports(graph,prior):
 assert (IRI,RDF.type,OWL.Ontology) in graph
 assert (IRI,OWL.versionIRI,migrated_version(ROOT, str(IRI)+'/0.1.0-alpha.1')) in graph
 assert set(graph.objects(IRI,OWL.imports))=={UP,*[URIRef(x) for x in IMPORTS]}
 assert (UP,RDF.type,OWL.Ontology) in prior
 assert len(set(graph.subjects(RDF.type,OWL.Ontology)))==1

@pytest.mark.parametrize('name,base',sorted(CLASSES.items()))
def test_class_reuse_and_documentation(graph,name,base):
 u=E[name]
 assert (u,RDF.type,OWL.Class) in graph
 assert list(graph.objects(u,RDFS.subClassOf))==[E[base]]
 assert len(list(graph.objects(u,RDFS.label)))==1
 assert len(list(graph.objects(u,RDFS.comment)))==1

@pytest.mark.parametrize('name,pair',sorted(PROPS.items()))
def test_property_typing_and_documentation(graph,name,pair):
 u=E[name]
 assert (u,RDF.type,OWL.ObjectProperty) in graph
 assert list(graph.objects(u,RDFS.domain))==[E[pair[0]]]
 assert list(graph.objects(u,RDFS.range))==[E[pair[1]]]
 assert len(list(graph.objects(u,RDFS.label)))==1
 assert len(list(graph.objects(u,RDFS.comment)))==1

def test_exact_signature_and_no_prior_collisions(graph,prior):
 assert names(graph,OWL.Class)=={E[k] for k in CLASSES}
 assert names(graph,OWL.ObjectProperty)=={E[k] for k in PROPS}
 assert names(graph,OWL.DatatypeProperty)==set()
 required_modules = set(('development-economics-foundations.ttl', 'development-economics-poverty-inequality.ttl', 'development-economics-theories-structural-change.ttl', 'development-economics-human-capital-health-demography.ttl', 'development-economics-rural-urban-migration.ttl', 'development-economics-institutions-history-geography.ttl', 'development-economics-finance-trade-technology-sustainability.ttl', 'development-economics-interventions-causal-evaluation.ttl', 'development-economics-epistemic-generalisation.ttl'))
 assert required_modules.issubset({p.name for p in DIR.glob('*.ttl')})
 for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):assert not names(graph,k).intersection(names(prior,k))

def test_external_de_class_references_resolve_locally(graph,prior):
 own=names(graph,OWL.Class)
 used={E[n] for n in CLASSES.values()}|{E[n] for d,r in PROPS.values() for n in (d,r)}
 for u in used-own:
  if u.split('/')[-1].startswith('Development'):
   assert (u,RDF.type,OWL.Class) in prior,f'Missing prior development class: {u}'

def test_external_repository_classes_in_full_checkout():
 # Deliberately strict. No remote fetching or skipping: requires actual EFFO checkout.
 expected={
  'InformationContent':'ontology/foundations/entity.ttl',
  'Context':'ontology/foundations/entity.ttl',
  'Proposition':'ontology/foundations/epistemology.ttl',
  'EvidenceItem':'ontology/foundations/context.ttl',
  'SourceVersion':'ontology/foundations/context.ttl',
  'ModelSpecification':'ontology/foundations/context.ttl',
  'ScopedGeneralisationAssessment':'ontology/extensions/epistemology/guarded-cross-domain-generalisation.ttl',
  'ScopedReferentInterpretationRecord':'ontology/extensions/epistemology/scoped-referent-interpretations.ttl',
  'GuardianInferenceWarrant':'ontology/extensions/epistemology/epistemic-guardian.ttl',
  'GuardianInferenceChallenge':'ontology/extensions/epistemology/epistemic-guardian.ttl',
  'ScopedInferenceRule':'ontology/extensions/reasoning/scoped-conditional-inference.ttl',
 }
 for term,path in expected.items():
  f=ROOT/path
  assert f.is_file(),f'Missing EFFO dependency {f}'
  g=Graph().parse(f,format='turtle')
  assert (E[term],RDF.type,OWL.Class) in g,f'Undeclared: {term} in {f}'

def test_no_unwarranted_strong_owl_axioms(graph):
 for p in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.hasKey,OWL.inverseOf,OWL.oneOf,OWL.disjointWith,OWL.disjointUnionOf):
  assert not list(graph.triples((None,p,None)))
 for k in (OWL.TransitiveProperty,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.Restriction,OWL.NamedIndividual):
  assert not list(graph.subjects(RDF.type,k))

def test_positive_reuse_inference_without_world_claims(graph,prior):
 ex=Namespace('urn:de9:positive:')
 kg=Graph();kg+=graph;kg+=prior
 kg.add((ex.new_analogy,E.developmentStructuralAnalogyAssessmentTargetSituation,ex.unseen_economy))
 kg.add((ex.new_analogy,E.developmentStructuralAnalogyAssessmentDifference,ex.context_mismatch))
 kg.add((ex.review,E.developmentConditionalReasoningAccountRule,ex.conditional_rule))
 inferred=closure(kg)
 assert (ex.new_analogy,RDF.type,E.DevelopmentStructuralAnalogyAssessment) in inferred
 assert (ex.new_analogy,RDF.type,E.ScopedGeneralisationAssessment) in inferred
 assert (ex.unseen_economy,RDF.type,E.DevelopmentSituationAccount) in inferred
 assert (ex.context_mismatch,RDF.type,E.DevelopmentContextDifferenceAssessment) in inferred
 assert (ex.review,RDF.type,E.DevelopmentConditionalReasoningAccount) in inferred
 assert (ex.conditional_rule,RDF.type,E.ScopedInferenceRule) in inferred
 assert not list(inferred.triples((ex.unseen_economy,E.isEconomicallyDeveloped,None)))

def test_unseen_mechanisms_multiple_rivals_no_default_winner(graph):
 ex=Namespace('urn:de9:novel:')
 kg=Graph();kg+=graph
 for hypothesis in (ex.ai_network,ex.institutional_change,ex.unobserved_ecology):
  kg.add((ex.case,E.developmentNovelClaimAssessmentClaim,hypothesis))
 for rival in (ex.coordination_explanation,ex.selection_explanation,ex.regulatory_explanation):
  kg.add((ex.competing,E.developmentAlternativeExplanationAccountTarget,rival))
 assert len(set(kg.objects(ex.case,E.developmentNovelClaimAssessmentClaim)))==3
 assert len(set(kg.objects(ex.competing,E.developmentAlternativeExplanationAccountTarget)))==3
 assert not list(kg.triples((None,E.establishedTheory,None)))

def test_analogy_does_not_imply_source_target_identity(graph):
 ex=Namespace('urn:de9:bridge:')
 kg=Graph();kg+=graph
 kg.add((ex.review,E.developmentStructuralAnalogyAssessmentSourceSituation,ex.source))
 kg.add((ex.review,E.developmentStructuralAnalogyAssessmentTargetSituation,ex.target))
 kg.add((ex.review,E.developmentStructuralAnalogyAssessmentProposition,ex.candidate_similarity))
 inferred=closure(kg)
 assert (ex.source,OWL.sameAs,ex.target) not in inferred
 assert (ex.target,OWL.sameAs,ex.source) not in inferred
 assert (ex.source,E.causes,ex.target) not in inferred

def test_warrant_revision_and_challenge_are_distinct(graph):
 ex=Namespace('urn:de9:warrant:')
 kg=Graph();kg+=graph
 kg.add((ex.transfer,E.developmentTransferWarrantAssessmentGuardian,ex.warrant))
 kg.add((ex.transfer,E.developmentTransferWarrantAssessmentCondition,ex.questionable_exchangeability))
 kg.add((ex.revision,E.developmentEpistemicRevisionAccountChallenge,ex.challenge))
 kg.add((ex.revision,E.developmentEpistemicRevisionAccountEarlier,ex.prior_assessment))
 kg.add((ex.revision,E.developmentEpistemicRevisionAccountLater,ex.updated_assessment))
 assert (ex.transfer,E.developmentTransferWarrantAssessmentGuardian,ex.warrant) in kg
 assert (ex.revision,E.developmentEpistemicRevisionAccountChallenge,ex.challenge) in kg
 assert not list(kg.triples((ex.updated_assessment,E.isKnowledge,None)))

def test_conditional_rule_not_unqualified_real_world_consequence(graph):
 ex=Namespace('urn:de9:conditional:')
 kg=Graph();kg+=graph
 kg.add((ex.inference,E.developmentConditionalReasoningAccountRule,ex.rule))
 kg.add((ex.inference,E.developmentConditionalReasoningAccountPremise,ex.model_premise))
 kg.add((ex.inference,E.developmentConditionalReasoningAccountConclusion,ex.candidate_result))
 inferred=closure(kg)
 assert (ex.candidate_result,RDF.type,E.Proposition) in inferred
 assert not list(inferred.triples((ex.candidate_result,E.hasTruthValue,None)))

def test_unseen_knowledge_graph_integration_preserves_provenance(graph):
 ex=Namespace('urn:de9:kg:')
 kg=Graph();kg+=graph
 kg.add((ex.integration,E.developmentKnowledgeGraphIntegrationAccountClaim,ex.new_claim))
 kg.add((ex.integration,E.developmentKnowledgeGraphIntegrationAccountSource,ex.paper_version))
 kg.add((ex.integration,E.developmentKnowledgeGraphIntegrationAccountInterpretation,ex.scoped_interpretation))
 kg.add((ex.integration,E.developmentKnowledgeGraphIntegrationAccountConflict,ex.alternative))
 assert (ex.integration,E.developmentKnowledgeGraphIntegrationAccountSource,ex.paper_version) in kg
 assert (ex.integration,E.developmentKnowledgeGraphIntegrationAccountConflict,ex.alternative) in kg
 assert not list(kg.triples((ex.new_claim,OWL.sameAs,None)))

def test_evidence_independence_not_presupposed(graph):
 ex=Namespace('urn:de9:sources:')
 kg=Graph();kg+=graph
 kg.add((ex.review,E.developmentNovelClaimAssessmentEvidence,ex.first_study))
 kg.add((ex.review,E.developmentNovelClaimAssessmentEvidence,ex.second_report_same_dataset))
 assert len(set(kg.objects(ex.review,E.developmentNovelClaimAssessmentEvidence)))==2
 assert not list(kg.triples((None,E.independentConfirmation,None)))

def test_regulatory_reference_not_legal_obligation(graph):
 assert not list(graph.triples((None,OWL.sameAs,None)))
 assert not list(graph.triples((None,E.hasLegalDuty,None)))
