"""DE6 - institutional, governance, geographic and historical reasoning contracts."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / 'ontology/domains/development-economics'
MODULE = DIR / 'development-economics-institutions-history-geography.ttl'
PREVIOUS = [DIR / x for x in (
 'development-economics-foundations.ttl',
 'development-economics-poverty-inequality.ttl',
 'development-economics-theories-structural-change.ttl',
 'development-economics-human-capital-health-demography.ttl',
 'development-economics-rural-urban-migration.ttl')]
ONT = URIRef('https://w3id.org/effo/ontology/domains/development-economics-institutions-history-geography')
CLASSES = {'DevelopmentInstitutionalArrangementAccount': 'InformationContent', 'DevelopmentGovernanceAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentPoliticalEconomyAccount': 'DevelopmentTheoryAccount', 'DevelopmentGeographicConditionAccount': 'DevelopmentSituationAccount', 'DevelopmentHistoricalTransmissionAccount': 'InformationContent', 'DevelopmentInstitutionalChangeAccount': 'DevelopmentPathwaySpecification', 'DevelopmentHistoricalCausalAssessment': 'DevelopmentDiagnosticAssessment', 'DevelopmentInstitutionalGeographicComparison': 'DevelopmentMechanismComparison'}
PROPERTIES = {'developmentInstitutionalArrangementAccountInstitutionSubject': ('DevelopmentInstitutionalArrangementAccount', 'Entity'), 'developmentInstitutionalArrangementAccountInstitutionRule': ('DevelopmentInstitutionalArrangementAccount', 'InstitutionalRule'), 'developmentInstitutionalArrangementAccountInstitutionFunction': ('DevelopmentInstitutionalArrangementAccount', 'InstitutionalFunctionSpecification'), 'developmentInstitutionalArrangementAccountInstitutionClaim': ('DevelopmentInstitutionalArrangementAccount', 'Proposition'), 'developmentInstitutionalArrangementAccountInstitutionContext': ('DevelopmentInstitutionalArrangementAccount', 'Context'), 'developmentInstitutionalArrangementAccountInstitutionSource': ('DevelopmentInstitutionalArrangementAccount', 'SourceVersion'), 'developmentGovernanceAssessmentArrangement': ('DevelopmentGovernanceAssessment', 'DevelopmentInstitutionalArrangementAccount'), 'developmentGovernanceAssessmentIndicator': ('DevelopmentGovernanceAssessment', 'DevelopmentIndicatorSpecification'), 'developmentGovernanceAssessmentMeasurement': ('DevelopmentGovernanceAssessment', 'EconomicMeasurementRecord'), 'developmentGovernanceAssessmentEvidence': ('DevelopmentGovernanceAssessment', 'EvidenceItem'), 'developmentGovernanceAssessmentClaim': ('DevelopmentGovernanceAssessment', 'Proposition'), 'developmentGovernanceAssessmentContext': ('DevelopmentGovernanceAssessment', 'Context'), 'developmentPoliticalEconomyAccountInstitution': ('DevelopmentPoliticalEconomyAccount', 'DevelopmentInstitutionalArrangementAccount'), 'developmentPoliticalEconomyAccountActor': ('DevelopmentPoliticalEconomyAccount', 'Entity'), 'developmentPoliticalEconomyAccountMechanism': ('DevelopmentPoliticalEconomyAccount', 'EconomicMechanismRecord'), 'developmentPoliticalEconomyAccountClaim': ('DevelopmentPoliticalEconomyAccount', 'Proposition'), 'developmentPoliticalEconomyAccountModel': ('DevelopmentPoliticalEconomyAccount', 'ModelSpecification'), 'developmentGeographicConditionAccountSubject': ('DevelopmentGeographicConditionAccount', 'Entity'), 'developmentGeographicConditionAccountCondition': ('DevelopmentGeographicConditionAccount', 'InformationContent'), 'developmentGeographicConditionAccountMeasurement': ('DevelopmentGeographicConditionAccount', 'EconomicMeasurementRecord'), 'developmentGeographicConditionAccountContext': ('DevelopmentGeographicConditionAccount', 'Context'), 'developmentGeographicConditionAccountClaim': ('DevelopmentGeographicConditionAccount', 'Proposition'), 'developmentHistoricalTransmissionAccountEarlier': ('DevelopmentHistoricalTransmissionAccount', 'Context'), 'developmentHistoricalTransmissionAccountLater': ('DevelopmentHistoricalTransmissionAccount', 'Context'), 'developmentHistoricalTransmissionAccountAntecedent': ('DevelopmentHistoricalTransmissionAccount', 'InformationContent'), 'developmentHistoricalTransmissionAccountMechanism': ('DevelopmentHistoricalTransmissionAccount', 'EconomicMechanismRecord'), 'developmentHistoricalTransmissionAccountClaim': ('DevelopmentHistoricalTransmissionAccount', 'Proposition'), 'developmentHistoricalTransmissionAccountSource': ('DevelopmentHistoricalTransmissionAccount', 'SourceVersion'), 'developmentInstitutionalChangeAccountInitial': ('DevelopmentInstitutionalChangeAccount', 'DevelopmentInstitutionalArrangementAccount'), 'developmentInstitutionalChangeAccountProposed': ('DevelopmentInstitutionalChangeAccount', 'DevelopmentInstitutionalArrangementAccount'), 'developmentInstitutionalChangeAccountMechanism': ('DevelopmentInstitutionalChangeAccount', 'EconomicMechanismRecord'), 'developmentInstitutionalChangeAccountRule': ('DevelopmentInstitutionalChangeAccount', 'InstitutionalRule'), 'developmentInstitutionalChangeAccountContext': ('DevelopmentInstitutionalChangeAccount', 'Context'), 'developmentInstitutionalChangeAccountClaim': ('DevelopmentInstitutionalChangeAccount', 'Proposition'), 'developmentHistoricalCausalAssessmentHistoricalAccount': ('DevelopmentHistoricalCausalAssessment', 'DevelopmentHistoricalTransmissionAccount'), 'developmentHistoricalCausalAssessmentAlternative': ('DevelopmentHistoricalCausalAssessment', 'InformationContent'), 'developmentHistoricalCausalAssessmentEvidence': ('DevelopmentHistoricalCausalAssessment', 'EvidenceItem'), 'developmentHistoricalCausalAssessmentModel': ('DevelopmentHistoricalCausalAssessment', 'ModelSpecification'), 'developmentHistoricalCausalAssessmentClaim': ('DevelopmentHistoricalCausalAssessment', 'Proposition'), 'developmentInstitutionalGeographicComparisonCandidate': ('DevelopmentInstitutionalGeographicComparison', 'InformationContent'), 'developmentInstitutionalGeographicComparisonEvidence': ('DevelopmentInstitutionalGeographicComparison', 'EvidenceItem'), 'developmentInstitutionalGeographicComparisonContext': ('DevelopmentInstitutionalGeographicComparison', 'Context'), 'developmentInstitutionalGeographicComparisonClaim': ('DevelopmentInstitutionalGeographicComparison', 'Proposition')}

@pytest.fixture(scope='module')
def graph():
 assert MODULE.is_file(), f'Missing DE6 ontology: {MODULE}'
 return Graph().parse(MODULE,format='turtle')

@pytest.fixture(scope='module')
def previous():
 return [Graph().parse(p,format='turtle') for p in PREVIOUS]

def declared(g,kind):
 return {s for s in g.subjects(RDF.type,kind) if str(s).startswith(str(E))}

def test_ontology_identity_import_version(graph,previous):
 assert (ONT,RDF.type,OWL.Ontology) in graph
 assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in graph
 assert (ONT,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/development-economics-rural-urban-migration')) in graph
 assert (URIRef('https://w3id.org/effo/ontology/domains/development-economics-rural-urban-migration'),RDF.type,OWL.Ontology) in previous[-1]
 assert list(graph.subjects(RDF.type,OWL.Ontology))==[ONT]

@pytest.mark.parametrize('name,parent',sorted(CLASSES.items()))
def test_class_contract(graph,name,parent):
 t=E[name]
 assert (t,RDF.type,OWL.Class) in graph
 assert list(graph.objects(t,RDFS.subClassOf))==[E[parent]]
 assert len(list(graph.objects(t,RDFS.label)))==1
 assert len(list(graph.objects(t,RDFS.comment)))==1

@pytest.mark.parametrize('name,pair',sorted(PROPERTIES.items()))
def test_property_contract(graph,name,pair):
 t=E[name]
 assert (t,RDF.type,OWL.ObjectProperty) in graph
 assert list(graph.objects(t,RDFS.domain))==[E[pair[0]]]
 assert list(graph.objects(t,RDFS.range))==[E[pair[1]]]
 assert len(list(graph.objects(t,RDFS.label)))==1
 assert len(list(graph.objects(t,RDFS.comment)))==1

def test_exact_signature_and_no_de_redeclaration(graph,previous):
 assert declared(graph,OWL.Class)=={E[x] for x in CLASSES}
 assert declared(graph,OWL.ObjectProperty)=={E[x] for x in PROPERTIES}
 assert not declared(graph,OWL.DatatypeProperty)
 for earlier in previous:
  for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
   assert not declared(graph,k)&declared(earlier,k)

def test_de1_de5_class_references_resolve(graph,previous):
 union=Graph()
 for g in previous: union+=g
 declared_here=declared(graph,OWL.Class)
 deps={E[p] for p in CLASSES.values()}|{E[x] for row in PROPERTIES.values() for x in row}
 for dep in deps-declared_here:
  if dep.split('/')[-1].startswith('Development'):
   assert (dep,RDF.type,OWL.Class) in union, f'Unresolved earlier DE class: {dep}'

def test_full_repo_reuse_classes_exist(graph):
 required={
  'InstitutionalRule':'ontology/core/agents.ttl',
  'InstitutionalFunctionSpecification':'ontology/domains/financial-institutions-regulation/institutional-functions.ttl',
  'EconomicMechanismRecord':'ontology/core/decisions.ttl',
  'EconomicMeasurementRecord':'ontology/core/measurement.ttl',
  'EvidenceItem':'ontology/foundations/context.ttl',
  'SourceVersion':'ontology/foundations/context.ttl',
  'Proposition':'ontology/foundations/epistemology.ttl',
  'ModelSpecification':'ontology/foundations/context.ttl',
 }
 for term,path in required.items():
  f=ROOT/path
  assert f.is_file(),f'Missing full EFFO dependency: {f}'
  g=Graph().parse(f,format='turtle')
  assert (E[term],RDF.type,OWL.Class) in g, f'Missing or misidentified class {term} in {f}'

def test_owl_dl_and_epistemic_safeguards(graph):
 for forbidden in (OWL.equivalentClass,OWL.sameAs,OWL.hasKey,OWL.disjointUnionOf,OWL.propertyChainAxiom,OWL.oneOf,OWL.inverseOf,OWL.disjointWith):
  assert not list(graph.triples((None,forbidden,None)))
 for kind in (OWL.TransitiveProperty,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.Restriction):
  assert not list(graph.subjects(RDF.type,kind))
 assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))

def test_positive_rdfs_schema_entailment_without_causal_inference(graph):
 ex=Namespace('urn:effo:de6:rdfs:')
 assertions=[(ex.assessment,E.developmentGovernanceAssessmentIndicator,ex['index']),
             (ex.history,E.developmentHistoricalTransmissionAccountMechanism,ex.candidate_mechanism),
             (ex.institution,E.developmentInstitutionalArrangementAccountInstitutionRule,ex.rule),
             (ex.comparison,E.developmentInstitutionalGeographicComparisonCandidate,ex.unknown_model)]
 inferred=Graph()
 for s,p,o in assertions:
  inferred.add((s,p,o))
  for typ in graph.objects(p,RDFS.domain): inferred.add((s,RDF.type,typ))
  for typ in graph.objects(p,RDFS.range): inferred.add((o,RDF.type,typ))
 assert (ex.assessment,RDF.type,E.DevelopmentGovernanceAssessment) in inferred
 assert (ex['index'],RDF.type,E.DevelopmentIndicatorSpecification) in inferred
 assert (ex.history,RDF.type,E.DevelopmentHistoricalTransmissionAccount) in inferred
 assert (ex.candidate_mechanism,RDF.type,E.EconomicMechanismRecord) in inferred
 assert (ex.rule,RDF.type,E.InstitutionalRule) in inferred
 assert not list(inferred.triples((None,E.causesDevelopment,None)))
 assert not list(inferred.triples((None,E.isLegallyCompliant,None)))

def test_unseen_institutional_hybrid_and_rival_theories(graph):
 ex=Namespace('urn:effo:de6:unseen:')
 kg=Graph();kg+=graph
 kg.add((ex.account,RDF.type,E.DevelopmentInstitutionalArrangementAccount))
 for q in (ex.customary_water_committee,ex.digital_mutual_aid,ex.crossborder_cooperative):
  kg.add((ex.account,E.developmentInstitutionalArrangementAccountInstitutionSubject,q))
 for theory in (ex.coordination_mechanism,ex.ecological_shock_mechanism,ex.network_effect_mechanism):
  kg.add((ex.comparison,E.developmentInstitutionalGeographicComparisonCandidate,theory))
 assert len(list(kg.objects(ex.account,E.developmentInstitutionalArrangementAccountInstitutionSubject)))==3
 assert len(list(kg.objects(ex.comparison,E.developmentInstitutionalGeographicComparisonCandidate)))==3
 assert not list(kg.triples((None,E.hasConfirmedInstitutionalEffect,None)))

def test_competing_historical_explanations_not_conflated(graph):
 ex=Namespace('urn:effo:de6:history:')
 kg=Graph();kg+=graph
 kg.add((ex.transmission,E.developmentHistoricalTransmissionAccountEarlier,ex.early_period))
 kg.add((ex.transmission,E.developmentHistoricalTransmissionAccountLater,ex.later_period))
 kg.add((ex.transmission,E.developmentHistoricalTransmissionAccountMechanism,ex.institutional_persistence))
 for alternative in (ex.geography,ex.technology,ex.political_reorganisation):
  kg.add((ex.causal,E.developmentHistoricalCausalAssessmentAlternative,alternative))
 kg.add((ex.causal,E.developmentHistoricalCausalAssessmentHistoricalAccount,ex.transmission))
 assert len(list(kg.objects(ex.causal,E.developmentHistoricalCausalAssessmentAlternative)))==3
 assert not list(kg.triples((ex.early_period,E.caused,ex.later_period)))

def test_governance_measurement_versioning_and_non_determinism(graph):
 ex=Namespace('urn:effo:de6:wgi:')
 kg=Graph();kg+=graph
 kg.add((ex.assessment_2024,E.developmentGovernanceAssessmentIndicator,ex.old_indicator))
 kg.add((ex.assessment_2026,E.developmentGovernanceAssessmentIndicator,ex.revised_indicator))
 kg.add((ex.assessment_2024,E.developmentGovernanceAssessmentEvidence,ex.survey))
 kg.add((ex.assessment_2026,E.developmentGovernanceAssessmentEvidence,ex.survey))
 kg.add((ex.geography,E.developmentGeographicConditionAccountCondition,ex.mountainous_isolation))
 kg.add((ex.geography,E.developmentGeographicConditionAccountClaim,ex.qualified_proposition))
 assert ex.old_indicator!=ex.revised_indicator
 assert not list(kg.triples((None,E.isObjectivelyGoodGovernance,None)))
 assert not list(kg.triples((None,E.isGeographicallyPredestined,None)))

def test_historical_and_reform_accounts_are_not_real_world_events(graph):
 ex=Namespace('urn:effo:de6:policy:')
 kg=Graph();kg+=graph
 kg.add((ex.reform,E.developmentInstitutionalChangeAccountInitial,ex.old_rules))
 kg.add((ex.reform,E.developmentInstitutionalChangeAccountProposed,ex.new_rules))
 kg.add((ex.reform,E.developmentInstitutionalChangeAccountClaim,ex.hypothesis))
 assert not list(kg.triples((None,E.implementedPolicy,None)))
 assert not list(kg.triples((None,E.establishedWelfareGain,None)))
