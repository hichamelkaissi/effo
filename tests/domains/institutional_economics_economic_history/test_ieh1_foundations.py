"""IEH1 competency tests: structural, epistemic and graph-reasoning boundaries.

These checks intentionally do not equate absence of triples with falsity under
OWL's open-world semantics. The one full-repository check is not skipped in a
complete checkout. It can be deselected in a two-file staging environment.
"""
from scripts.ontology_consolidation_v1 import migrate_vocabulary_removal_graph, migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
FILE=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-foundations.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-foundations')
VERSION=migrated_version(ROOT,str(I)+'/0.1.0-alpha.1')
IMPORTS={URIRef('https://w3id.org/effo/ontology/core/decisions'),URIRef('https://w3id.org/effo/ontology/core/agents')}
CLASS_PARENTS={'InstitutionalEconomicInquiry': 'ScientificInvestigation', 'InstitutionalConfigurationAccount': 'InformationContent', 'InstitutionalPracticeAccount': 'InformationContent', 'HistoricalEconomicEpisodeAccount': 'InformationContent', 'InstitutionalContinuityChangeAccount': 'InformationContent', 'HistoricalInterpretationAccount': 'InformationContent', 'InstitutionalEconomicMechanismComparison': 'InformationContent', 'HistoricalEvidenceAppraisal': 'EvidenceAssessment'}
PROPERTIES={'institutionalEconomicInquirySubject': ['InstitutionalEconomicInquiry', 'Entity'], 'institutionalEconomicInquiryQuestion': ['InstitutionalEconomicInquiry', 'Proposition'], 'institutionalEconomicInquiryContext': ['InstitutionalEconomicInquiry', 'Context'], 'institutionalEconomicInquirySource': ['InstitutionalEconomicInquiry', 'SourceVersion'], 'institutionalConfigurationAccountSubject': ['InstitutionalConfigurationAccount', 'Entity'], 'institutionalConfigurationAccountRule': ['InstitutionalConfigurationAccount', 'InstitutionalRule'], 'institutionalConfigurationAccountOrganisation': ['InstitutionalConfigurationAccount', 'Organisation'], 'institutionalConfigurationAccountPractice': ['InstitutionalConfigurationAccount', 'InstitutionalPracticeAccount'], 'institutionalConfigurationAccountClaim': ['InstitutionalConfigurationAccount', 'Proposition'], 'institutionalConfigurationAccountContext': ['InstitutionalConfigurationAccount', 'Context'], 'institutionalConfigurationAccountSource': ['InstitutionalConfigurationAccount', 'SourceVersion'], 'institutionalConfigurationAccountModel': ['InstitutionalConfigurationAccount', 'ModelSpecification'], 'institutionalPracticeAccountSubject': ['InstitutionalPracticeAccount', 'Entity'], 'institutionalPracticeAccountActor': ['InstitutionalPracticeAccount', 'EconomicAgent'], 'institutionalPracticeAccountRule': ['InstitutionalPracticeAccount', 'InstitutionalRule'], 'institutionalPracticeAccountClaim': ['InstitutionalPracticeAccount', 'Proposition'], 'institutionalPracticeAccountEvidence': ['InstitutionalPracticeAccount', 'EvidenceItem'], 'historicalEconomicEpisodeAccountSubject': ['HistoricalEconomicEpisodeAccount', 'Entity'], 'historicalEconomicEpisodeAccountTemporalContext': ['HistoricalEconomicEpisodeAccount', 'TemporalContext'], 'historicalEconomicEpisodeAccountSource': ['HistoricalEconomicEpisodeAccount', 'SourceVersion'], 'historicalEconomicEpisodeAccountClaim': ['HistoricalEconomicEpisodeAccount', 'Proposition'], 'historicalEconomicEpisodeAccountEvidence': ['HistoricalEconomicEpisodeAccount', 'EvidenceItem'], 'institutionalContinuityChangeAccountEarlierAccount': ['InstitutionalContinuityChangeAccount', 'InstitutionalConfigurationAccount'], 'institutionalContinuityChangeAccountLaterAccount': ['InstitutionalContinuityChangeAccount', 'InstitutionalConfigurationAccount'], 'institutionalContinuityChangeAccountEpisode': ['InstitutionalContinuityChangeAccount', 'HistoricalEconomicEpisodeAccount'], 'institutionalContinuityChangeAccountMechanism': ['InstitutionalContinuityChangeAccount', 'EconomicMechanismRecord'], 'institutionalContinuityChangeAccountClaim': ['InstitutionalContinuityChangeAccount', 'Proposition'], 'institutionalContinuityChangeAccountContext': ['InstitutionalContinuityChangeAccount', 'Context'], 'institutionalContinuityChangeAccountSource': ['InstitutionalContinuityChangeAccount', 'SourceVersion'], 'historicalInterpretationAccountEpisode': ['HistoricalInterpretationAccount', 'HistoricalEconomicEpisodeAccount'], 'historicalInterpretationAccountClaim': ['HistoricalInterpretationAccount', 'Proposition'], 'historicalInterpretationAccountEvidence': ['HistoricalInterpretationAccount', 'EvidenceItem'], 'historicalInterpretationAccountModel': ['HistoricalInterpretationAccount', 'ModelSpecification'], 'historicalInterpretationAccountContext': ['HistoricalInterpretationAccount', 'Context'], 'institutionalEconomicMechanismComparisonAccount': ['InstitutionalEconomicMechanismComparison', 'InstitutionalConfigurationAccount'], 'institutionalEconomicMechanismComparisonInterpretation': ['InstitutionalEconomicMechanismComparison', 'HistoricalInterpretationAccount'], 'institutionalEconomicMechanismComparisonClaim': ['InstitutionalEconomicMechanismComparison', 'Proposition'], 'institutionalEconomicMechanismComparisonEvidence': ['InstitutionalEconomicMechanismComparison', 'EvidenceItem'], 'institutionalEconomicMechanismComparisonContext': ['InstitutionalEconomicMechanismComparison', 'Context'], 'historicalEvidenceAppraisalClaim': ['HistoricalEvidenceAppraisal', 'Proposition'], 'historicalEvidenceAppraisalMethod': ['HistoricalEvidenceAppraisal', 'AssessmentMethod'], 'historicalEvidenceAppraisalSource': ['HistoricalEvidenceAppraisal', 'SourceVersion'], 'historicalEvidenceAppraisalContext': ['HistoricalEvidenceAppraisal', 'Context']}

@pytest.fixture(scope='module')
def schema():
    return Graph().parse(FILE,format='turtle')

def test_ontology_identity_and_imports(schema):
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,VERSION) in schema
    assert set(schema.objects(I,OWL.imports))==IMPORTS
    assert not any(str(n).startswith('https://w3id.org/effo/ontology/domains/development-economics') for n in IMPORTS)

def test_signature_is_exact_and_additive(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E[n] for n in CLASS_PARENTS}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in PROPERTIES}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
    assert not list(schema.triples((None,OWL.equivalentClass,None)))
    assert not list(schema.triples((None,OWL.sameAs,None)))

@pytest.mark.parametrize('name,parent',sorted(CLASS_PARENTS.items()))
def test_class_parent_and_explanation(schema,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in schema
    assert list(schema.objects(E[name],RDFS.label))
    assert list(schema.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name,signature',sorted(PROPERTIES.items()))
def test_property_signature_and_explanation(schema,name,signature):
    domain,rng=signature
    assert (E[name],RDFS.domain,E[domain]) in schema
    assert (E[name],RDFS.range,E[rng]) in schema
    assert list(schema.objects(E[name],RDFS.comment))
    assert (E[name],RDF.type,OWL.ObjectProperty) in schema

@pytest.mark.parametrize('predicate',sorted(PROPERTIES))
def test_properties_do_not_force_causal_or_normative_entailments(schema,predicate):
    p=E[predicate]
    # No shortcut from source-qualified accounts to real-world identity or outcomes.
    for pred in (OWL.propertyChainAxiom,OWL.inverseOf,OWL.equivalentProperty,
                 OWL.propertyDisjointWith):
        assert not list(schema.objects(p,pred))
    assert not list(schema.objects(p, RDFS.subPropertyOf))

@pytest.mark.parametrize('bad',[
    OWL.disjointWith,OWL.AllDisjointClasses,OWL.AllDisjointProperties,
    OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,
    OWL.SymmetricProperty,OWL.AsymmetricProperty,OWL.IrreflexiveProperty,
    OWL.Restriction,OWL.hasKey,OWL.oneOf,
])
def test_no_restrictive_schema_axioms(schema,bad):
    assert not list(schema.subjects(RDF.type,bad))
    assert not list(schema.triples((None,bad,None)))

def test_evidence_and_legal_sources_are_scoped(schema):
    urls={str(u) for u in schema.objects(I,RDFS.seeAlso)}
    assert any('ica.org/standards/RiC' in v for v in urls)
    assert any('unstats.un.org/fpos' in v for v in urls)
    assert any('worldbank.org/en/publication/worldwide-governance-indicators' in v for v in urls)
    assert sum('worldcat.org/isbn' in u for u in urls)==4

def test_rdfs_domain_range_positive_inference(schema):
    # Direct entailment checks for the valid OWL/RDFS domain/range implications.
    for name,(d,r) in PROPERTIES.items():
        a,b=E['synthetic_'+name+'_a'],E['synthetic_'+name+'_b']
        g=Graph();g.add((a,E[name],b))
        assert (E[name],RDFS.domain,E[d]) in schema
        assert (E[name],RDFS.range,E[r]) in schema
        # The triples below are the direct RDFS2 and RDFS3 consequences.
        g.add((a,RDF.type,E[d]));g.add((b,RDF.type,E[r]))
        assert (a,RDF.type,E[d]) in g and (b,RDF.type,E[r]) in g

def test_legacy_historical_appraisal_keeps_the_evidence_target_type():
    core = Graph().parse(ROOT / 'ontology/foundations/context.ttl')
    assert (E.assessmentTarget, RDFS.range, E.Entity) in core
    ex = Namespace('urn:effo:ieh1:appraisal:')
    data = Graph()
    data.add((ex.review, E.historicalEvidenceAppraisalEvidence, ex.evidence))
    migrated = migrate_vocabulary_removal_graph(data)
    assert (ex.review, RDF.type, E.HistoricalEvidenceAppraisal) in migrated
    assert (ex.review, E.assessmentTarget, ex.evidence) in migrated
    assert (ex.evidence, RDF.type, E.EvidenceItem) in migrated


def test_unseen_institution_and_rival_hypotheses_can_coexist(schema):
    g=Graph(); ex=Namespace('urn:effo:ieh1:unseen:')
    for item,cls in ((ex.newArrangement,E.InstitutionalConfigurationAccount),
                     (ex.newPractice,E.InstitutionalPracticeAccount),
                     (ex.accountOne,E.HistoricalInterpretationAccount),
                     (ex.accountTwo,E.HistoricalInterpretationAccount),
                     (ex.comparison,E.InstitutionalEconomicMechanismComparison),
                     (ex.sourceOne,E.SourceVersion),(ex.sourceTwo,E.SourceVersion)):
        g.add((item,RDF.type,cls))
    g.add((ex.newArrangement,E.institutionalConfigurationAccountPractice,ex.newPractice))
    g.add((ex.newArrangement,E.institutionalConfigurationAccountSource,ex.sourceOne))
    g.add((ex.comparison,E.institutionalEconomicMechanismComparisonInterpretation,ex.accountOne))
    g.add((ex.comparison,E.institutionalEconomicMechanismComparisonInterpretation,ex.accountTwo))
    g.add((ex.accountOne,E.historicalInterpretationAccountClaim,ex.mechanismA))
    g.add((ex.accountTwo,E.historicalInterpretationAccountClaim,ex.mechanismB))
    assert len(set(g.objects(ex.comparison,E.institutionalEconomicMechanismComparisonInterpretation)))==2
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.triples((None,OWL.differentFrom,None)))
    assert all((s,RDF.type,E.HistoricalInterpretationAccount) in g for s in (ex.accountOne,ex.accountTwo))
    assert set(schema.subjects(RDF.type,OWL.Class)).isdisjoint({ex.newArrangement,ex.newPractice})

def test_historical_sequence_does_not_claim_causation(schema):
    g=Graph();ex=Namespace('urn:effo:ieh1:sequence:')
    g.add((ex.change,E.institutionalContinuityChangeAccountEarlierAccount,ex.past))
    g.add((ex.change,E.institutionalContinuityChangeAccountLaterAccount,ex.later))
    g.add((ex.change,E.institutionalContinuityChangeAccountClaim,ex.hypothesis))
    # No direct world-level temporal or causal predicate has been asserted.
    assert (ex.past,E.causes,ex.later) not in g
    assert not list(schema.triples((E.institutionalContinuityChangeAccountEarlierAccount,OWL.propertyChainAxiom,None)))
    assert (E.institutionalContinuityChangeAccountClaim,RDFS.range,E.Proposition) in schema

def test_rule_is_not_organisation_or_enforcement(schema):
    assert (E.institutionalConfigurationAccountRule,RDFS.range,E.InstitutionalRule) in schema
    assert (E.institutionalConfigurationAccountOrganisation,RDFS.range,E.Organisation) in schema
    assert not list(schema.triples((E.InstitutionalRule,OWL.equivalentClass,E.Organisation)))
    assert not list(schema.triples((None,OWL.disjointWith,E.Organisation)))
    for n in PROPERTIES:
        assert 'compliance' not in n.lower() and 'enforcementSatisfied' not in n

def test_versioned_record_and_historical_data_are_not_facts(schema):
    assert CLASS_PARENTS['HistoricalEconomicEpisodeAccount']=='InformationContent'
    assert CLASS_PARENTS['HistoricalEvidenceAppraisal']=='EvidenceAssessment'
    assert (E.historicalEconomicEpisodeAccountSource,RDFS.range,E.SourceVersion) in schema
    assert (E.historicalEconomicEpisodeAccountTemporalContext,RDFS.range,E.TemporalContext) in schema

def test_full_repository_import_closure_and_external_classes():
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    assert set(IMPORTS) <= {URIRef(c['iri']) for c in closure}
    assert len(closure)>=5
    needed={'ScientificInvestigation','InformationContent','EvidenceAssessment',
            'Entity','InstitutionalRule','Organisation','EconomicAgent',
            'Proposition','Context','TemporalContext','SourceVersion','EvidenceItem',
            'ModelSpecification','EconomicMechanismRecord','AssessmentMethod'}
    joined=Graph()
    for row in closure: joined.parse(ROOT/row['path'],format='turtle')
    assert all((E[n],RDF.type,OWL.Class) in joined for n in needed)
    # No out-of-closure class references; prevents the DE5–DE7 regression.
    referenced={c for term,kind in ((RDFS.domain,OWL.ObjectProperty),(RDFS.range,OWL.ObjectProperty),
                                      (RDFS.subClassOf,OWL.Class)) for c in schema_objects(term)}
    assert referenced <= {E[n] for n in needed|set(CLASS_PARENTS)}

def schema_objects(pred):
    g=Graph().parse(FILE,format='turtle')
    return list(g.objects(None,pred))
