"""IEH2 semantic contract and KG competency checks, including unseen mechanisms.

Complete-checkout import test remains a mandatory test in the actual EFFO repo.
It is intentionally deselected (not weakened/skipped) during ZIP-only staging.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
FILE=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-rights-enforcement.ttl'
IEH1_FILE=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-foundations.ttl'
E=Namespace('https://w3id.org/effo/')
N='https://w3id.org/effo/ontology/'
I=URIRef(N+'domains/institutional-economics-economic-history-rights-enforcement')
IMPORTS={URIRef(N+'domains/institutional-economics-economic-history-foundations'),URIRef(N+'core/rights-obligations')}
CLASS_PARENTS={'InstitutionalRuleInterpretationAccount': 'InformationContent', 'InstitutionalRightsArrangementAccount': 'InformationContent', 'InstitutionalEntitlementAssessment': 'EvidenceAssessment', 'InstitutionalEnforcementArrangementAccount': 'InformationContent', 'InstitutionalComplianceAssessment': 'EvidenceAssessment', 'InstitutionalLegitimacyAssessment': 'EvidenceAssessment', 'InstitutionalRightsDisputeAccount': 'InformationContent', 'InstitutionalRuleMechanismComparison': 'InformationContent'}
PROPERTIES={'institutionalRuleInterpretationAccountAccountConfiguration': ['InstitutionalRuleInterpretationAccount', 'InstitutionalConfigurationAccount'], 'institutionalRuleInterpretationAccountAccountRule': ['InstitutionalRuleInterpretationAccount', 'InstitutionalRule'], 'institutionalRuleInterpretationAccountAccountApplicability': ['InstitutionalRuleInterpretationAccount', 'InstitutionalApplicability'], 'institutionalRuleInterpretationAccountAccountClaim': ['InstitutionalRuleInterpretationAccount', 'Proposition'], 'institutionalRuleInterpretationAccountAccountContext': ['InstitutionalRuleInterpretationAccount', 'Context'], 'institutionalRuleInterpretationAccountAccountSource': ['InstitutionalRuleInterpretationAccount', 'SourceVersion'], 'institutionalRightsArrangementAccountRight': ['InstitutionalRightsArrangementAccount', 'EconomicRight'], 'institutionalRightsArrangementAccountObligation': ['InstitutionalRightsArrangementAccount', 'EconomicObligation'], 'institutionalRightsArrangementAccountAgreement': ['InstitutionalRightsArrangementAccount', 'EconomicAgreement'], 'institutionalRightsArrangementAccountActor': ['InstitutionalRightsArrangementAccount', 'EconomicAgent'], 'institutionalRightsArrangementAccountRule': ['InstitutionalRightsArrangementAccount', 'InstitutionalRule'], 'institutionalRightsArrangementAccountClaim': ['InstitutionalRightsArrangementAccount', 'Proposition'], 'institutionalRightsArrangementAccountContext': ['InstitutionalRightsArrangementAccount', 'Context'], 'institutionalEntitlementAssessmentArrangement': ['InstitutionalEntitlementAssessment', 'InstitutionalRightsArrangementAccount'], 'institutionalEntitlementAssessmentRight': ['InstitutionalEntitlementAssessment', 'EconomicRight'], 'institutionalEntitlementAssessmentLegalApplicability': ['InstitutionalEntitlementAssessment', 'LegalApplicabilityRecord'], 'institutionalEntitlementAssessmentEvidence': ['InstitutionalEntitlementAssessment', 'EvidenceItem'], 'institutionalEntitlementAssessmentClaim': ['InstitutionalEntitlementAssessment', 'Proposition'], 'institutionalEntitlementAssessmentContext': ['InstitutionalEntitlementAssessment', 'Context'], 'institutionalEnforcementArrangementAccountRuleAccount': ['InstitutionalEnforcementArrangementAccount', 'InstitutionalRuleInterpretationAccount'], 'institutionalEnforcementArrangementAccountActor': ['InstitutionalEnforcementArrangementAccount', 'EconomicAgent'], 'institutionalEnforcementArrangementAccountMechanism': ['InstitutionalEnforcementArrangementAccount', 'EconomicMechanismRecord'], 'institutionalEnforcementArrangementAccountAgreement': ['InstitutionalEnforcementArrangementAccount', 'EconomicAgreement'], 'institutionalEnforcementArrangementAccountClaim': ['InstitutionalEnforcementArrangementAccount', 'Proposition'], 'institutionalEnforcementArrangementAccountSource': ['InstitutionalEnforcementArrangementAccount', 'SourceVersion'], 'institutionalEnforcementArrangementAccountContext': ['InstitutionalEnforcementArrangementAccount', 'Context'], 'institutionalComplianceAssessmentRule': ['InstitutionalComplianceAssessment', 'InstitutionalRule'], 'institutionalComplianceAssessmentActor': ['InstitutionalComplianceAssessment', 'EconomicAgent'], 'institutionalComplianceAssessmentArrangement': ['InstitutionalComplianceAssessment', 'InstitutionalEnforcementArrangementAccount'], 'institutionalComplianceAssessmentEvidence': ['InstitutionalComplianceAssessment', 'EvidenceItem'], 'institutionalComplianceAssessmentClaim': ['InstitutionalComplianceAssessment', 'Proposition'], 'institutionalComplianceAssessmentContext': ['InstitutionalComplianceAssessment', 'Context'], 'institutionalLegitimacyAssessmentArrangement': ['InstitutionalLegitimacyAssessment', 'InstitutionalRightsArrangementAccount'], 'institutionalLegitimacyAssessmentActor': ['InstitutionalLegitimacyAssessment', 'EconomicAgent'], 'institutionalLegitimacyAssessmentEvidence': ['InstitutionalLegitimacyAssessment', 'EvidenceItem'], 'institutionalLegitimacyAssessmentClaim': ['InstitutionalLegitimacyAssessment', 'Proposition'], 'institutionalLegitimacyAssessmentContext': ['InstitutionalLegitimacyAssessment', 'Context'], 'institutionalRightsDisputeAccountRight': ['InstitutionalRightsDisputeAccount', 'EconomicRight'], 'institutionalRightsDisputeAccountInterpretation': ['InstitutionalRightsDisputeAccount', 'InstitutionalRuleInterpretationAccount'], 'institutionalRightsDisputeAccountClaim': ['InstitutionalRightsDisputeAccount', 'Proposition'], 'institutionalRightsDisputeAccountSource': ['InstitutionalRightsDisputeAccount', 'SourceVersion'], 'institutionalRightsDisputeAccountContext': ['InstitutionalRightsDisputeAccount', 'Context'], 'institutionalRuleMechanismComparisonAccount': ['InstitutionalRuleMechanismComparison', 'InstitutionalRightsArrangementAccount'], 'institutionalRuleMechanismComparisonMechanism': ['InstitutionalRuleMechanismComparison', 'InstitutionalEnforcementArrangementAccount'], 'institutionalRuleMechanismComparisonClaim': ['InstitutionalRuleMechanismComparison', 'Proposition'], 'institutionalRuleMechanismComparisonEvidence': ['InstitutionalRuleMechanismComparison', 'EvidenceItem'], 'institutionalRuleMechanismComparisonContext': ['InstitutionalRuleMechanismComparison', 'Context']}

@pytest.fixture(scope='module')
def schema(): return Graph().parse(FILE, format='turtle')

def test_identity_version_and_exact_imports(schema):
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I, OWL.versionIRI, migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in schema
    assert set(schema.objects(I,OWL.imports))==IMPORTS
    assert len(set(schema.objects(I,OWL.imports)))==2

def test_signature_unique_additive_and_parent(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E[k] for k in CLASS_PARENTS}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[k] for k in PROPERTIES}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
    previous=Graph().parse(IEH1_FILE,format='turtle')
    for kind in [OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty]:
        assert set(schema.subjects(RDF.type,kind)).isdisjoint(previous.subjects(RDF.type,kind))

@pytest.mark.parametrize('name,parent',sorted(CLASS_PARENTS.items()))
def test_class_inheritance(schema,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in schema
    assert list(schema.objects(E[name],RDFS.label))
    assert list(schema.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name,signature',sorted(PROPERTIES.items()))
def test_property_signature(schema,name,signature):
    d,r=signature
    assert (E[name],RDFS.domain,E[d]) in schema
    assert (E[name],RDFS.range,E[r]) in schema
    assert list(schema.objects(E[name],RDFS.comment))
    assert (E[name],RDF.type,OWL.ObjectProperty) in schema

@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_no_coercive_property_operators(schema,name):
    for p in [OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.propertyDisjointWith,RDFS.subPropertyOf]:
        assert not list(schema.objects(E[name],p))

@pytest.mark.parametrize('rule',[
 OWL.disjointWith,OWL.AllDisjointClasses,OWL.AllDisjointProperties,OWL.Restriction,
 OWL.oneOf,OWL.hasKey,OWL.equivalentClass,OWL.complementOf,OWL.unionOf,
 OWL.intersectionOf,OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue,
 OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,
])
def test_no_closed_world_or_forced_institutional_axioms(schema,rule):
    assert not list(schema.triples((None,rule,None)))

@pytest.mark.parametrize('typ',[
 OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,
 OWL.SymmetricProperty,OWL.AsymmetricProperty,OWL.IrreflexiveProperty,
])
def test_no_hidden_relation_characteristic(schema,typ):
    assert not list(schema.subjects(RDF.type,typ))

def test_authoritative_sources_attached_without_enacting_law(schema):
    refs={str(u) for u in schema.objects(I,RDFS.seeAlso)}
    assert any('uncitral.un.org/en/texts/securityinterests' in u for u in refs)
    assert any('unidroit.org/contracts' in u for u in refs)
    assert not list(schema.triples((None,OWL.sameAs,None)))

def test_reuse_of_canonical_legal_and_core_classes(schema):
    assert (E.InstitutionalEntitlementAssessment,RDFS.subClassOf,E.EvidenceAssessment) in schema
    assert (E.InstitutionalComplianceAssessment,RDFS.subClassOf,E.EvidenceAssessment) in schema
    assert (E.InstitutionalLegitimacyAssessment,RDFS.subClassOf,E.EvidenceAssessment) in schema
    for ext in ['InstitutionalRule','InstitutionalApplicability','EconomicRight','EconomicObligation',
                'EconomicAgreement','LegalApplicabilityRecord','EconomicAgent','Proposition',
                'EvidenceItem','SourceVersion','Context','EconomicMechanismRecord']:
        assert (E[ext],RDF.type,OWL.Class) not in schema
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

def _closure(graph):
    """Compute only entailed positive RDFS subclass/domain/range typing.

    Deliberately does not treat missing triples as OWL-negative facts.
    """
    g=Graph()
    for t in graph:g.add(t)
    for _ in range(8):
        extra=set()
        for s,p,o in list(g):
            for d in graph.objects(p,RDFS.domain):extra.add((s,RDF.type,d))
            for r in graph.objects(p,RDFS.range):extra.add((o,RDF.type,r))
            if p==RDF.type:
                for sup in graph.objects(o,RDFS.subClassOf):extra.add((s,RDF.type,sup))
        diff=extra-set(g)
        if not diff:break
        for t in diff:g.add(t)
    return g

def test_positive_domain_range_and_parent_reasoning(schema):
    a,b=URIRef('urn:ieh2:synthetic:record'),URIRef('urn:ieh2:synthetic:target')
    g=Graph()
    for t in schema:g.add(t)
    g.add((a,E.institutionalComplianceAssessmentEvidence,b))
    inferred=_closure(g)
    assert (a,RDF.type,E.InstitutionalComplianceAssessment) in inferred
    assert (b,RDF.type,E.EvidenceItem) in inferred
    assert (a,RDF.type,E.EvidenceAssessment) in inferred

@pytest.mark.parametrize('kind',[
 'unseen_ai_resource', 'customary_communal_access', 'novel_movable_security',
 'informal_reputation', 'coercive_authority', 'historical_compliance',
])
def test_unseen_mechanisms_and_contested_claims(schema,kind):
    ex=Namespace('urn:effo:ieh2:'+kind+':')
    g=Graph()
    for subj,cls in [(ex.rights,E.InstitutionalRightsArrangementAccount),
                      (ex.privateOrder,E.InstitutionalEnforcementArrangementAccount),
                      (ex.dispute,E.InstitutionalRightsDisputeAccount),
                      (ex.interpretationA,E.InstitutionalRuleInterpretationAccount),
                      (ex.interpretationB,E.InstitutionalRuleInterpretationAccount),
                      (ex.compliance,E.InstitutionalComplianceAssessment),
                      (ex.legitimacy,E.InstitutionalLegitimacyAssessment)]:
        g.add((subj,RDF.type,cls))
    g.add((ex.rights,E.institutionalRightsArrangementAccountRight,ex.possibleRight))
    g.add((ex.rights,E.institutionalRightsArrangementAccountClaim,ex.claimOne))
    g.add((ex.dispute,E.institutionalRightsDisputeAccountInterpretation,ex.interpretationA))
    g.add((ex.dispute,E.institutionalRightsDisputeAccountInterpretation,ex.interpretationB))
    g.add((ex.privateOrder,E.institutionalEnforcementArrangementAccountMechanism,ex.possibleMechanism))
    g.add((ex.compliance,E.institutionalComplianceAssessmentClaim,ex.claimTwo))
    g.add((ex.legitimacy,E.institutionalLegitimacyAssessmentClaim,ex.claimThree))
    assert len(set(g.objects(ex.dispute,E.institutionalRightsDisputeAccountInterpretation)))==2
    inferred=_closure(g+schema)
    assert (ex.rights,RDF.type,E.InstitutionalRightsArrangementAccount) in inferred
    assert (ex.compliance,RDF.type,E.EvidenceAssessment) in inferred
    # No rule here infers that the person actually obeyed or that law applies.
    assert (ex.possibleRight,RDF.type,E.LegalApplicabilityRecord) not in inferred
    assert (ex.possibleRight,RDF.type,E.OwnershipRight) not in inferred
    assert (ex.privateOrder,RDF.type,E.LegalEnforceabilityAssessment) not in inferred
    assert (ex.compliance,RDF.type,E.RealisedOutcomeRecord) not in inferred
    assert (ex.legitimacy,RDF.type,E.LegalApplicabilityRecord) not in inferred

def test_legal_effectiveness_distinctions(schema):
    ex=Namespace('urn:effo:ieh2:priority:')
    g=Graph()
    for t in schema:g.add(t)
    for p,o in ((E.institutionalRightsArrangementAccountRight,ex.security),
                (E.institutionalRightsArrangementAccountAgreement,ex.agreement),
                (E.institutionalRightsArrangementAccountClaim,ex.claim)):
        g.add((ex.arrangement,p,o))
    inferred=_closure(g)
    assert (ex.security,RDF.type,E.EconomicRight) in inferred
    assert (ex.agreement,RDF.type,E.EconomicAgreement) in inferred
    assert (ex.arrangement,RDF.type,E.InstitutionalRightsArrangementAccount) in inferred
    for invalid in (E.LegalEnforceabilityAssessment,E.OwnershipRight,E.LegalApplicabilityRecord):
        assert (ex.arrangement,RDF.type,invalid) not in inferred
    assert (ex.security,RDF.type,E.OwnershipRight) not in inferred

def test_full_repo_import_closure_and_all_type_declarations():
    """Fail closed on missing local imports, undeclared referenced types or duplicates."""
    from scripts.inspect_ontology_modules import inventory, plan
    modules=inventory(ROOT)
    ids={str(I), *(str(i) for i in IMPORTS)}
    assert ids <= set(modules)
    closure=plan(modules,[str(I)])
    assert ids <= {v['iri'] for v in closure}
    combined=Graph()
    for item in closure:
        combined.parse(ROOT/item['path'],format='turtle')
    required={*CLASS_PARENTS.values(), *(name for pair in PROPERTIES.values() for name in pair)}
    assert all((E[name],RDF.type,OWL.Class) in combined for name in required)
    assert all((E[name],RDF.type,OWL.Class) in combined for name in
               ('EconomicRight','InstitutionalRule','LegalApplicabilityRecord',
                'EconomicObligation','EconomicAgreement','Organisation','EvidenceItem'))
    local=Graph().parse(FILE,format='turtle')
    referred={term for predicate in (RDFS.domain,RDFS.range,RDFS.subClassOf)
              for term in local.objects(None,predicate)}
    assert referred <= set(combined.subjects(RDF.type,OWL.Class))
    assert len(set(combined.subjects(RDF.type,OWL.Ontology)))==len(closure)
