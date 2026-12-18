"""FM10 integration: actual domain closure, qualified navigation and negative competency scenarios.

These tests execute targeted information-only OWL chains and RDF structural contracts.
They do NOT constitute complete OWL DL consistency, SHACL execution or independent
verification of the underlying mathematics.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from scripts.testing_rdfs import bounded_positive_closure
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import RDF, RDFS, OWL, SH
import json
import pytest

ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-mathematics'
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
PROFILE=D/'financial-mathematics.ttl'
SHAPES=ROOT/'constraints/domains/financial-mathematics/fm10-epistemic-generalisation.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
FIRI='https://w3id.org/effo/ontology/domains/financial-mathematics'
I=URIRef(FIRI+'-epistemic-generalisation')
INDEX=URIRef(FIRI)

@pytest.fixture(scope='module')
def reg():return json.loads(REG.read_text())
@pytest.fixture(scope='module')
def graphs(reg):return {f'FM{i}':Graph().parse(ROOT/reg['phase_history'][f'FM{i}']['ontology_file'],format='turtle') for i in range(1,11)}
@pytest.fixture(scope='module')
def g(graphs):return graphs['FM10']
@pytest.fixture(scope='module')
def profile():return Graph().parse(PROFILE,format='turtle')


def test_identity_imports_version_and_known_canonical_extensions(g,reg):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in g
 imports=set(g.objects(I,OWL.imports))
 assert imports=={
  URIRef(reg['phase_history']['FM9']['ontology_iri']),
  URIRef('https://w3id.org/effo/ontology/epistemic-evaluation'),
  URIRef('https://w3id.org/effo/ontology/extensions/epistemology/guarded-cross-domain-generalisation'),
  URIRef('https://w3id.org/effo/ontology/extensions/scoped-conditional-inference')}


def test_integrated_root_is_import_only(profile,reg):
 assert set(profile.subjects(RDF.type,OWL.Ontology))=={INDEX}
 assert (INDEX,OWL.versionIRI,migrated_version(ROOT, str(INDEX)+'/0.1.0-alpha.1')) in profile
 assert set(profile.objects(INDEX,OWL.imports))=={URIRef(reg['phase_history'][f'FM{i}']['ontology_iri']) for i in range(1,11)}
 for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual):
  assert not list(profile.subjects(RDF.type,kind))
 for pred in (OWL.sameAs,OWL.equivalentClass,OWL.propertyChainAxiom,OWL.hasKey):
  assert not list(profile.triples((None,pred,None)))


def test_all_ten_modules_reachable_without_local_import_cycle(graphs,reg):
 index={URIRef(reg['phase_history'][k]['ontology_iri']):v for k,v in graphs.items()}
 visited=set();active=set()
 def visit(iri):
  if iri in visited:return
  assert iri not in active, 'Circular Financial Mathematics import'
  assert iri in index
  active.add(iri)
  for j in index[iri].objects(iri,OWL.imports):
   if j in index:visit(j)
  active.remove(iri);visited.add(iri)
 visit(I)
 assert visited==set(index)


def test_exact_cumulative_register_with_no_duplicated_term_declarations(graphs,reg):
 found_c=set();found_p=set();declarations={}
 for phase,gr in graphs.items():
  cls={str(x).removeprefix(str(E)) for x in gr.subjects(RDF.type,OWL.Class)}
  prop={str(x).removeprefix(str(E)) for x in gr.subjects(RDF.type,OWL.ObjectProperty)}
  assert cls==set(reg['phase_history'][phase]['new_classes'])
  assert prop==set(reg['phase_history'][phase]['new_object_properties'])
  assert not found_c.intersection(cls)
  assert not found_p.intersection(prop)
  assert not set(gr.subjects(RDF.type,OWL.DatatypeProperty))
  found_c.update(cls);found_p.update(prop)
 assert found_c==set(reg['new_classes'])
 assert found_p==set(reg['new_object_properties'])
 assert len(found_c)==165
 assert len(found_p)==780


def test_term_metadata_and_information_only_typing(g):
 for item in g.subjects(RDF.type,OWL.Class):
  assert (item,RDFS.label,None) in g and (item,RDFS.comment,None) in g
  assert (item,RDFS.subClassOf,None) in g
 for item in g.subjects(RDF.type,OWL.ObjectProperty):
  assert (item,RDFS.label,None) in g and (item,RDFS.comment,None) in g
  assert (item,RDFS.domain,None) in g and (item,RDFS.range,None) in g
 for name in ('FinancialMathematicalKnowledgeGraphIndex','FinancialMathematicalClaimAttribution','FinancialMathematicalIntegratedInquiryRecord'):
  assert (E[name],RDFS.subClassOf,E.InformationContent) in g


def test_only_three_nonrecursive_index_navigation_chains(g):
 expected={
  E.financialMathematicalKnowledgeGraphIndexSource:(E.financialMathematicalKnowledgeGraphIndexAttribution,E.financialMathematicalClaimAttributionSource),
  E.financialMathematicalKnowledgeGraphIndexProposition:(E.financialMathematicalKnowledgeGraphIndexAttribution,E.financialMathematicalClaimAttributionClaim),
  E.financialMathematicalKnowledgeGraphIndexDefeater:(E.financialMathematicalKnowledgeGraphIndexAssessment,E.financialMathematicalValidationAssessmentDefeater)}
 actual={}
 for subject,head in g.subject_objects(OWL.propertyChainAxiom):
  actual[subject]=tuple(Collection(g,head))
 assert actual==expected
 for target,steps in actual.items():assert target not in steps
 for forbidden in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.hasKey,OWL.disjointWith,OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue):
  assert not list(g.triples((None,forbidden,None)))
 assert not list(g.subjects(RDF.type,OWL.NamedIndividual))


def _index_infer(schema,data):
 """Compute just the explicit FM10 length-two information-navigation chains."""
 result=set()
 for target,head in schema.subject_objects(OWL.propertyChainAxiom):
  p1,p2=tuple(Collection(schema,head))
  for s,m in data.subject_objects(p1):
   for o in data.objects(m,p2):result.add((s,target,o))
 return result


def test_new_unseen_paper_index_retrieves_attributed_claim_and_version(g):
 x=Namespace('https://example.org/fm10/paper-new/');d=Graph()
 d.add((x['index'],E.financialMathematicalKnowledgeGraphIndexAttribution,x.attribution))
 d.add((x.attribution,E.financialMathematicalClaimAttributionClaim,x.unfamiliar_theorem))
 d.add((x.attribution,E.financialMathematicalClaimAttributionSource,x.preprint_revision))
 inferred=_index_infer(g,d)
 assert (x['index'],E.financialMathematicalKnowledgeGraphIndexSource,x.preprint_revision) in inferred
 assert (x['index'],E.financialMathematicalKnowledgeGraphIndexProposition,x.unfamiliar_theorem) in inferred
 assert (x.unfamiliar_theorem,RDF.type,E.VerifiedKnowledge) not in inferred
 assert (x.preprint_revision,RDF.type,E.EmpiricalObservation) not in inferred


def test_candidate_defeater_navigable_not_true_refutation(g):
 x=Namespace('https://example.org/fm10/counterexample/');d=Graph()
 d.add((x['index'],E.financialMathematicalKnowledgeGraphIndexAssessment,x.review))
 d.add((x.review,E.financialMathematicalValidationAssessmentDefeater,x.possible_counterexample))
 inferred=_index_infer(g,d)
 assert (x['index'],E.financialMathematicalKnowledgeGraphIndexDefeater,x.possible_counterexample) in inferred
 assert (x.possible_counterexample,RDF.type,E.EstablishedRefutation) not in inferred


def test_competing_claims_and_evidence_can_coexist(g):
 x=Namespace('https://example.org/fm10/disputed/');d=Graph()
 for attr,claim,source in [(x.one,x.claim_A,x.source_A),(x.two,x.claim_B,x.source_B)]:
  d.add((x['index'],E.financialMathematicalKnowledgeGraphIndexAttribution,attr));d.add((attr,E.financialMathematicalClaimAttributionClaim,claim));d.add((attr,E.financialMathematicalClaimAttributionSource,source))
 inferred=_index_infer(g,d)
 assert {o for s,p,o in inferred if s==x['index'] and p==E.financialMathematicalKnowledgeGraphIndexProposition}=={x.claim_A,x.claim_B}
 assert not list(d.triples((None,OWL.sameAs,None)))


def test_cross_domain_generalisation_preserves_source_target_as_distinct():
 x=Namespace('https://example.org/fm10/crossdomain/');d=Graph()
 d.add((x.review,RDF.type,E.FinancialMathematicalTransferReview))
 d.add((x.review,E.financialMathematicalTransferReviewSource,x.financial_contagion))
 d.add((x.review,E.financialMathematicalTransferReviewTarget,x.ecological_diffusion))
 d.add((x.review,E.financialMathematicalTransferReviewBridge,x.conditional_bridge))
 d.add((x.review,E.financialMathematicalTransferReviewCounterexample,x.disanalogy))
 assert x.financial_contagion!=x.ecological_diffusion
 assert not list(d.triples((None,OWL.sameAs,None)))
 assert (x.ecological_diffusion,RDF.type,E.FinancialInstrument) not in d


def test_unfamiliar_financial_mechanism_not_forced_into_brownian_model():
 x=Namespace('https://example.org/fm10/novel-model/');d=Graph()
 d.add((x.model,RDF.type,E.FinancialMathematicalModelAccount))
 d.add((x.review,E.financialMathematicalCompetingInterpretationAssessmentComparisonCandidate,x.model))
 d.add((x.review,E.financialMathematicalCompetingInterpretationAssessmentComparisonClaim,x.unknown_equation))
 assert (x.model,RDF.type,E.BrownianMotion) not in d
 assert (x.model,RDF.type,E.FinancialStochasticProcessAccount) not in d


def test_portability_is_evidence_scoped_and_nonautomatic():
 x=Namespace('https://example.org/fm10/portability/');d=Graph()
 d.add((x.review,E.financialMathematicalAssumptionPortabilityReviewAssumption,x.smooth_sample_paths))
 d.add((x.review,E.transferTargetContext,x.jump_market))
 d.add((x.review,E.financialMathematicalAssumptionPortabilityReviewEvidence,x.negative_findings))
 assert (x.smooth_sample_paths,RDF.type,E.UniversallyTrueAssumption) not in d


def test_inference_rule_link_does_not_execute_it():
 x=Namespace('https://example.org/fm10/inference/');d=Graph()
 d.add((x.review,E.financialMathematicalInferenceWarrantReviewRule,x.proposed_rule))
 d.add((x.review,E.financialMathematicalInferenceWarrantReviewPremise,x.disputed_premise))
 d.add((x.review,E.financialMathematicalInferenceWarrantReviewConclusion,x.candidate_price))
 assert not list(d.triples((x.candidate_price,RDF.type,E.RealisedOutcomeRecord)))
 assert not list(d.triples((x.candidate_price,RDF.type,E.PaymentActivity)))


def test_simulation_not_empirical_confirmation_and_sources_not_independent():
 x=Namespace('https://example.org/fm10/dependence/');d=Graph()
 d.add((x.audit,E.financialMathematicalEvidenceDependenceAssessmentSource,x.study_one))
 d.add((x.audit,E.financialMathematicalEvidenceDependenceAssessmentSource,x.study_two))
 d.add((x.audit,E.financialMathematicalEvidenceDependenceAssessmentBasis,x.common_codebase))
 assert (x.audit,RDF.type,E.IndependentConfirmation) not in d
 assert (x.common_codebase,RDF.type,E.RealisedOutcomeRecord) not in d


def test_epistemic_qualification_not_relabelled_as_knowledge():
 x=Namespace('https://example.org/fm10/epistemology/');d=Graph()
 d.add((x.review,E.financialMathematicalKnowledgeQualificationReviewClaim,x.model_prediction))
 d.add((x.review,E.epistemicContext,x.epistemic_standard))
 d.add((x.review,E.financialMathematicalKnowledgeQualificationReviewCounterassessment,x.failed_validation))
 assert (x.model_prediction,RDF.type,E.Knowledge) not in d
 assert (x.model_prediction,RDF.type,E.RealisedOutcomeRecord) not in d


def test_regulatory_assessment_is_versioned_and_not_compliance(graphs):
    x = Namespace('https://example.org/fm10/regulation/')
    data = Graph()
    data.add((x.review, RDF.type, E.FinancialMathematicalRegulatoryApplicabilityReview))
    data.add((x.review, E.regulatoryAssessmentSourceVersion, x.sr26_2_april_2026))
    data.add((x.review, E.regulatoryAssessmentRule, x.rule))
    data.add((x.review, E.regulatoryRuleApplicabilityAssessmentLegalText, x.rule_text))
    data.add((x.review, E.regulatoryAssessmentContext, x.rule_scope))
    data.add((x.review, E.regulatoryRuleApplicabilityAssessmentJurisdiction, x.legal_jurisdiction))
    data.add((x.review, E.regulatoryRuleApplicabilityAssessmentValidity, x.rule_validity))
    data.add((x.review, E.regulatoryAssessmentClaim, x.scoped_applicability))
    data.add((x.review, E.financialMathematicalRegulatoryApplicabilityReviewJurisdiction, x.supervisory_perimeter))
    data.add((x.review, E.financialMathematicalRegulatoryApplicabilityReviewEffectivePeriod, x.source_effective_period))
    data.add((x.review, E.financialMathematicalRegulatoryApplicabilityReviewProposition, x.candidate_interpretation))
    data.add((x.review, E.financialMathematicalRegulatoryApplicabilityReviewInstitution, x.supervised_bank))
    data.add((x.governance_review, E.financialMathematicalRegulatoryAssessmentContext, x.governance_scope))

    rights = Graph().parse(ROOT / 'ontology/core/rights-obligations.ttl')
    closure = bounded_positive_closure(rights + graphs['FM1'] + graphs['FM10'], data, subproperties=True)
    assert (x.governance_review, RDF.type, E.FinancialMathematicalRegulatoryAssessment) in closure
    assert (x.governance_review, RDF.type, E.RegulatoryApplicabilityAssessment) not in closure
    assert (x.sr26_2_april_2026, RDF.type, E.SourceVersion) in closure
    assert (x.sr26_2_april_2026, RDF.type, E.LegalRuleText) not in closure
    assert (x.supervisory_perimeter, RDF.type, E.Jurisdiction) not in closure
    assert (x.source_effective_period, RDF.type, E.TemporalContext) not in closure
    assert set(closure.objects(x.review, E.regulatoryAssessmentClaim)) == {x.scoped_applicability}
    assert (x.supervised_bank, RDF.type, E.RegulatoryCompliance) not in closure
    assert (x.review, RDF.type, E.LegalObligation) not in closure


def test_shapes_are_advisory_and_never_violation():
 s=Graph().parse(SHAPES,format='turtle')
 nodes=set(s.subjects(RDF.type,SH.NodeShape));assert len(nodes)==8
 for n in nodes:
  assert (n,SH.severity,SH.Warning) in s
  for p in s.objects(n,SH.property):assert (p,SH.severity,SH.Warning) in s
 assert not list(s.triples((None,SH.severity,SH.Violation)))


def test_external_imports_dont_depend_on_live_w3id_redirection(g,graphs):
 assert URIRef('https://w3id.org/effo/ontology/epistemic-evaluation') in set(g.objects(I,OWL.imports))
 for phase,graph in graphs.items():
  assert len(set(graph.subjects(RDF.type,OWL.Ontology)))==1
  for _,pred,_ in graph.triples((None,None,None)):
   assert pred != OWL.sameAs


def test_no_claimed_world_facts_in_module_or_profile(g,profile):
 for gr in (g,profile):
  for typ in (E.PaymentActivity,E.RealisedOutcomeRecord,E.FinancialInstrument,E.EconomicAgent,E.ValuationRecord):
   assert not list(gr.subjects(RDF.type,typ))


def test_all_module_turtles_and_advisory_shapes_parse(graphs):
 for f in (ROOT/'constraints/domains/financial-mathematics').glob('*.ttl'):
  assert len(Graph().parse(f,format='turtle'))>0
 assert len(graphs)==10
