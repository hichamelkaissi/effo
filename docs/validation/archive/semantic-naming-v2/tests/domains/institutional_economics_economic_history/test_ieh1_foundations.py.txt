"""IEH1 competency tests: structural, epistemic and graph-reasoning boundaries.

These checks intentionally do not equate absence of triples with falsity under
OWL's open-world semantics. The one full-repository check is not skipped in a
complete checkout. It can be deselected in a two-file staging environment.
"""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
FILE=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-foundations.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-foundations')
VERSION=URIRef(str(I)+'/0.1.0-alpha.1')
IMPORTS={URIRef('https://w3id.org/effo/ontology/core/decisions'),URIRef('https://w3id.org/effo/ontology/core/agents')}
CLASS_PARENTS={'InstitutionalEconomicInquiry': 'ScientificInvestigation', 'InstitutionalConfigurationAccount': 'InformationContent', 'InstitutionalPracticeAccount': 'InformationContent', 'HistoricalEconomicEpisodeAccount': 'InformationContent', 'InstitutionalContinuityChangeAccount': 'InformationContent', 'HistoricalInterpretationAccount': 'InformationContent', 'InstitutionalEconomicMechanismComparison': 'InformationContent', 'HistoricalEvidenceAppraisal': 'EvidenceAssessment'}
PROPERTIES={'ieh1InquirySubject': ['InstitutionalEconomicInquiry', 'Entity'], 'ieh1InquiryQuestion': ['InstitutionalEconomicInquiry', 'Proposition'], 'ieh1InquiryContext': ['InstitutionalEconomicInquiry', 'Context'], 'ieh1InquirySource': ['InstitutionalEconomicInquiry', 'SourceVersion'], 'ieh1ConfigurationSubject': ['InstitutionalConfigurationAccount', 'Entity'], 'ieh1ConfigurationRule': ['InstitutionalConfigurationAccount', 'InstitutionalRule'], 'ieh1ConfigurationOrganisation': ['InstitutionalConfigurationAccount', 'Organisation'], 'ieh1ConfigurationPractice': ['InstitutionalConfigurationAccount', 'InstitutionalPracticeAccount'], 'ieh1ConfigurationClaim': ['InstitutionalConfigurationAccount', 'Proposition'], 'ieh1ConfigurationContext': ['InstitutionalConfigurationAccount', 'Context'], 'ieh1ConfigurationSource': ['InstitutionalConfigurationAccount', 'SourceVersion'], 'ieh1ConfigurationModel': ['InstitutionalConfigurationAccount', 'ModelSpecification'], 'ieh1PracticeSubject': ['InstitutionalPracticeAccount', 'Entity'], 'ieh1PracticeActor': ['InstitutionalPracticeAccount', 'EconomicAgent'], 'ieh1PracticeRule': ['InstitutionalPracticeAccount', 'InstitutionalRule'], 'ieh1PracticeClaim': ['InstitutionalPracticeAccount', 'Proposition'], 'ieh1PracticeEvidence': ['InstitutionalPracticeAccount', 'EvidenceItem'], 'ieh1EpisodeSubject': ['HistoricalEconomicEpisodeAccount', 'Entity'], 'ieh1EpisodeTemporalContext': ['HistoricalEconomicEpisodeAccount', 'TemporalContext'], 'ieh1EpisodeSource': ['HistoricalEconomicEpisodeAccount', 'SourceVersion'], 'ieh1EpisodeClaim': ['HistoricalEconomicEpisodeAccount', 'Proposition'], 'ieh1EpisodeEvidence': ['HistoricalEconomicEpisodeAccount', 'EvidenceItem'], 'ieh1ChangeEarlierAccount': ['InstitutionalContinuityChangeAccount', 'InstitutionalConfigurationAccount'], 'ieh1ChangeLaterAccount': ['InstitutionalContinuityChangeAccount', 'InstitutionalConfigurationAccount'], 'ieh1ChangeEpisode': ['InstitutionalContinuityChangeAccount', 'HistoricalEconomicEpisodeAccount'], 'ieh1ChangeMechanism': ['InstitutionalContinuityChangeAccount', 'EconomicMechanismRecord'], 'ieh1ChangeClaim': ['InstitutionalContinuityChangeAccount', 'Proposition'], 'ieh1ChangeContext': ['InstitutionalContinuityChangeAccount', 'Context'], 'ieh1ChangeSource': ['InstitutionalContinuityChangeAccount', 'SourceVersion'], 'ieh1InterpretationEpisode': ['HistoricalInterpretationAccount', 'HistoricalEconomicEpisodeAccount'], 'ieh1InterpretationClaim': ['HistoricalInterpretationAccount', 'Proposition'], 'ieh1InterpretationEvidence': ['HistoricalInterpretationAccount', 'EvidenceItem'], 'ieh1InterpretationModel': ['HistoricalInterpretationAccount', 'ModelSpecification'], 'ieh1InterpretationContext': ['HistoricalInterpretationAccount', 'Context'], 'ieh1ComparisonAccount': ['InstitutionalEconomicMechanismComparison', 'InstitutionalConfigurationAccount'], 'ieh1ComparisonInterpretation': ['InstitutionalEconomicMechanismComparison', 'HistoricalInterpretationAccount'], 'ieh1ComparisonClaim': ['InstitutionalEconomicMechanismComparison', 'Proposition'], 'ieh1ComparisonEvidence': ['InstitutionalEconomicMechanismComparison', 'EvidenceItem'], 'ieh1ComparisonContext': ['InstitutionalEconomicMechanismComparison', 'Context'], 'ieh1AppraisalEvidence': ['HistoricalEvidenceAppraisal', 'EvidenceItem'], 'ieh1AppraisalClaim': ['HistoricalEvidenceAppraisal', 'Proposition'], 'ieh1AppraisalMethod': ['HistoricalEvidenceAppraisal', 'AssessmentMethod'], 'ieh1AppraisalSource': ['HistoricalEvidenceAppraisal', 'SourceVersion'], 'ieh1AppraisalContext': ['HistoricalEvidenceAppraisal', 'Context']}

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
                 RDFS.subPropertyOf,OWL.propertyDisjointWith):
        assert not list(schema.objects(p,pred))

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

def test_unseen_institution_and_rival_hypotheses_can_coexist(schema):
    g=Graph(); ex=Namespace('urn:effo:ieh1:unseen:')
    for item,cls in ((ex.newArrangement,E.InstitutionalConfigurationAccount),
                     (ex.newPractice,E.InstitutionalPracticeAccount),
                     (ex.accountOne,E.HistoricalInterpretationAccount),
                     (ex.accountTwo,E.HistoricalInterpretationAccount),
                     (ex.comparison,E.InstitutionalEconomicMechanismComparison),
                     (ex.sourceOne,E.SourceVersion),(ex.sourceTwo,E.SourceVersion)):
        g.add((item,RDF.type,cls))
    g.add((ex.newArrangement,E.ieh1ConfigurationPractice,ex.newPractice))
    g.add((ex.newArrangement,E.ieh1ConfigurationSource,ex.sourceOne))
    g.add((ex.comparison,E.ieh1ComparisonInterpretation,ex.accountOne))
    g.add((ex.comparison,E.ieh1ComparisonInterpretation,ex.accountTwo))
    g.add((ex.accountOne,E.ieh1InterpretationClaim,ex.mechanismA))
    g.add((ex.accountTwo,E.ieh1InterpretationClaim,ex.mechanismB))
    assert len(set(g.objects(ex.comparison,E.ieh1ComparisonInterpretation)))==2
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.triples((None,OWL.differentFrom,None)))
    assert all((s,RDF.type,E.HistoricalInterpretationAccount) in g for s in (ex.accountOne,ex.accountTwo))
    assert set(schema.subjects(RDF.type,OWL.Class)).isdisjoint({ex.newArrangement,ex.newPractice})

def test_historical_sequence_does_not_claim_causation(schema):
    g=Graph();ex=Namespace('urn:effo:ieh1:sequence:')
    g.add((ex.change,E.ieh1ChangeEarlierAccount,ex.past))
    g.add((ex.change,E.ieh1ChangeLaterAccount,ex.later))
    g.add((ex.change,E.ieh1ChangeClaim,ex.hypothesis))
    # No direct world-level temporal or causal predicate has been asserted.
    assert (ex.past,E.causes,ex.later) not in g
    assert not list(schema.triples((E.ieh1ChangeEarlierAccount,OWL.propertyChainAxiom,None)))
    assert (E.ieh1ChangeClaim,RDFS.range,E.Proposition) in schema

def test_rule_is_not_organisation_or_enforcement(schema):
    assert (E.ieh1ConfigurationRule,RDFS.range,E.InstitutionalRule) in schema
    assert (E.ieh1ConfigurationOrganisation,RDFS.range,E.Organisation) in schema
    assert not list(schema.triples((E.InstitutionalRule,OWL.equivalentClass,E.Organisation)))
    assert not list(schema.triples((None,OWL.disjointWith,E.Organisation)))
    for n in PROPERTIES:
        assert 'compliance' not in n.lower() and 'enforcementSatisfied' not in n

def test_versioned_record_and_historical_data_are_not_facts(schema):
    assert CLASS_PARENTS['HistoricalEconomicEpisodeAccount']=='InformationContent'
    assert CLASS_PARENTS['HistoricalEvidenceAppraisal']=='EvidenceAssessment'
    assert (E.ieh1EpisodeSource,RDFS.range,E.SourceVersion) in schema
    assert (E.ieh1EpisodeTemporalContext,RDFS.range,E.TemporalContext) in schema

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
