"""IEH3 release tests: additive ontology, KG competencies, local import closure.
Full EFFO checkout gate stays enabled for GitHub and is deselected only in ZIP staging.
"""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF,RDFS,OWL
ROOT=Path(__file__).resolve().parents[3]
FILE=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-transaction-costs-contracts-organisation.ttl'
PREVIOUS=[ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-foundations.ttl',
ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-rights-enforcement.ttl']
E=Namespace('https://w3id.org/effo/')
N='https://w3id.org/effo/ontology/'
I=URIRef(N+'domains/institutional-economics-economic-history-transaction-costs-contracts-organisation')
IMPORTS={URIRef(x) for x in ['https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-rights-enforcement', 'https://w3id.org/effo/ontology/domains/game-theory']}
CLASS_PARENTS={'InstitutionalTransactionAccount': 'InformationContent', 'InstitutionalTransactionCostAssessment': 'EvidenceAssessment', 'InstitutionalContractGovernanceAccount': 'InformationContent', 'InstitutionalIncompleteAgreementAssessment': 'EvidenceAssessment', 'InstitutionalOrganisationalBoundaryAssessment': 'EvidenceAssessment', 'InstitutionalCoordinationArrangementAccount': 'InformationContent', 'InstitutionalRelationalGovernanceAccount': 'InformationContent', 'InstitutionalGovernanceMechanismComparison': 'InformationContent'}
PROPERTIES={'ieh3TransactionConfiguration': ('InstitutionalTransactionAccount', 'InstitutionalConfigurationAccount'), 'ieh3TransactionParticipant': ('InstitutionalTransactionAccount', 'EconomicAgent'), 'ieh3TransactionAgreement': ('InstitutionalTransactionAccount', 'EconomicAgreement'), 'ieh3TransactionRule': ('InstitutionalTransactionAccount', 'InstitutionalRule'), 'ieh3TransactionClaim': ('InstitutionalTransactionAccount', 'Proposition'), 'ieh3TransactionContext': ('InstitutionalTransactionAccount', 'Context'), 'ieh3TransactionSource': ('InstitutionalTransactionAccount', 'SourceVersion'), 'ieh3CostTransaction': ('InstitutionalTransactionCostAssessment', 'InstitutionalTransactionAccount'), 'ieh3CostMethod': ('InstitutionalTransactionCostAssessment', 'AssessmentMethod'), 'ieh3CostEvidence': ('InstitutionalTransactionCostAssessment', 'EvidenceItem'), 'ieh3CostClaim': ('InstitutionalTransactionCostAssessment', 'Proposition'), 'ieh3CostModel': ('InstitutionalTransactionCostAssessment', 'ModelSpecification'), 'ieh3CostContext': ('InstitutionalTransactionCostAssessment', 'Context'), 'ieh3ContractAgreement': ('InstitutionalContractGovernanceAccount', 'EconomicAgreement'), 'ieh3ContractRule': ('InstitutionalContractGovernanceAccount', 'InstitutionalRule'), 'ieh3ContractEnforcement': ('InstitutionalContractGovernanceAccount', 'InstitutionalEnforcementArrangementAccount'), 'ieh3ContractRights': ('InstitutionalContractGovernanceAccount', 'InstitutionalRightsArrangementAccount'), 'ieh3ContractParty': ('InstitutionalContractGovernanceAccount', 'EconomicAgent'), 'ieh3ContractClaim': ('InstitutionalContractGovernanceAccount', 'Proposition'), 'ieh3ContractContext': ('InstitutionalContractGovernanceAccount', 'Context'), 'ieh3IncompleteAgreement': ('InstitutionalIncompleteAgreementAssessment', 'EconomicAgreement'), 'ieh3IncompleteContingency': ('InstitutionalIncompleteAgreementAssessment', 'Proposition'), 'ieh3IncompleteEvidence': ('InstitutionalIncompleteAgreementAssessment', 'EvidenceItem'), 'ieh3IncompleteClaim': ('InstitutionalIncompleteAgreementAssessment', 'Proposition'), 'ieh3IncompleteContext': ('InstitutionalIncompleteAgreementAssessment', 'Context'), 'ieh3BoundaryOrganisation': ('InstitutionalOrganisationalBoundaryAssessment', 'Organisation'), 'ieh3BoundaryAlternative': ('InstitutionalOrganisationalBoundaryAssessment', 'InstitutionalCoordinationArrangementAccount'), 'ieh3BoundaryCostAssessment': ('InstitutionalOrganisationalBoundaryAssessment', 'InstitutionalTransactionCostAssessment'), 'ieh3BoundaryClaim': ('InstitutionalOrganisationalBoundaryAssessment', 'Proposition'), 'ieh3BoundaryEvidence': ('InstitutionalOrganisationalBoundaryAssessment', 'EvidenceItem'), 'ieh3BoundaryContext': ('InstitutionalOrganisationalBoundaryAssessment', 'Context'), 'ieh3CoordinationConfiguration': ('InstitutionalCoordinationArrangementAccount', 'InstitutionalConfigurationAccount'), 'ieh3CoordinationTransaction': ('InstitutionalCoordinationArrangementAccount', 'InstitutionalTransactionAccount'), 'ieh3CoordinationAgent': ('InstitutionalCoordinationArrangementAccount', 'EconomicAgent'), 'ieh3CoordinationMechanism': ('InstitutionalCoordinationArrangementAccount', 'EconomicMechanismRecord'), 'ieh3CoordinationGame': ('InstitutionalCoordinationArrangementAccount', 'GameSpecification'), 'ieh3CoordinationContext': ('InstitutionalCoordinationArrangementAccount', 'Context'), 'ieh3RelationalAgreement': ('InstitutionalRelationalGovernanceAccount', 'EconomicAgreement'), 'ieh3RelationalPractice': ('InstitutionalRelationalGovernanceAccount', 'InstitutionalPracticeAccount'), 'ieh3RelationalActor': ('InstitutionalRelationalGovernanceAccount', 'EconomicAgent'), 'ieh3RelationalClaim': ('InstitutionalRelationalGovernanceAccount', 'Proposition'), 'ieh3RelationalSource': ('InstitutionalRelationalGovernanceAccount', 'SourceVersion'), 'ieh3RelationalContext': ('InstitutionalRelationalGovernanceAccount', 'Context'), 'ieh3ComparisonArrangement': ('InstitutionalGovernanceMechanismComparison', 'InstitutionalCoordinationArrangementAccount'), 'ieh3ComparisonClaim': ('InstitutionalGovernanceMechanismComparison', 'Proposition'), 'ieh3ComparisonEvidence': ('InstitutionalGovernanceMechanismComparison', 'EvidenceItem'), 'ieh3ComparisonContext': ('InstitutionalGovernanceMechanismComparison', 'Context')}
@pytest.fixture(scope='module')
def schema(): return Graph().parse(FILE,format='turtle')
def test_exact_identity_version_imports(schema):
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,URIRef(str(I)+'/0.1.0-alpha.1')) in schema
    assert set(schema.objects(I,OWL.imports))==IMPORTS

def test_additive_signature(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E[k] for k in CLASS_PARENTS}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[k] for k in PROPERTIES}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
    for previous in PREVIOUS:
        g=Graph().parse(previous,format='turtle')
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(schema.subjects(RDF.type,kind)).isdisjoint(g.subjects(RDF.type,kind))
@pytest.mark.parametrize('name,parent',sorted(CLASS_PARENTS.items()))
def test_parent_semantics(schema,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in schema
    assert list(schema.objects(E[name],RDFS.label))
    assert list(schema.objects(E[name],RDFS.comment))
@pytest.mark.parametrize('name,sig',sorted(PROPERTIES.items()))
def test_property_domain_range(schema,name,sig):
    d,r=sig
    assert (E[name],RDFS.domain,E[d]) in schema
    assert (E[name],RDFS.range,E[r]) in schema
    assert list(schema.objects(E[name],RDFS.comment))
@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_no_hidden_hardwired_entailments(schema,name):
    for forbidden in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.propertyDisjointWith):
        assert (E[name],forbidden,None) not in schema
@pytest.mark.parametrize('term',[
    OWL.equivalentClass,OWL.disjointWith,OWL.AllDisjointClasses,OWL.Restriction,
    OWL.hasKey,OWL.oneOf,OWL.complementOf,OWL.someValuesFrom,OWL.allValuesFrom,
    OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.hasValue,
])
def test_no_forced_axioms(schema,term):
    assert not list(schema.triples((None,term,None)))
def test_no_misleading_axiomised_realisation(schema):
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
    for cls in ('EconomicAgreement','Organisation','GameSpecification','EconomicMechanismRecord','LegalEnforceabilityAssessment'):
        assert (E[cls],RDF.type,OWL.Class) not in schema
    assert not list(schema.triples((None,OWL.sameAs,None)))

def test_formal_sources_present_and_scoped(schema):
    links={str(x) for x in schema.objects(I,RDFS.seeAlso)}
    assert any('unidroit.org/instruments/commercial-contracts/' in x for x in links)
    assert any('uncitral.un.org/en/texts/securityinterests/' in x for x in links)

def test_domain_range_and_subclass_positive_inference(schema):
    # Demonstrate the RDFS consequences of our typed predicates, without
    # reifying proposed costs into world-level facts.
    a=URIRef('urn:ieh3:synthetic:appraisal')
    b=URIRef('urn:ieh3:synthetic:estimate')
    p=E.ieh3BoundaryCostAssessment
    g=Graph()
    for triple in schema: g.add(triple)
    g.add((a,p,b))
    for _ in range(3):
        new=set()
        for subj,pred,obj in list(g):
            for cls in schema.objects(pred,RDFS.domain):new.add((subj,RDF.type,cls))
            for cls in schema.objects(pred,RDFS.range):new.add((obj,RDF.type,cls))
            if pred==RDF.type:
                for parent in schema.objects(obj,RDFS.subClassOf):
                    new.add((subj,RDF.type,parent))
        diff=new-set(g)
        if not diff:break
        for triple in diff:g.add(triple)
    assert (a,RDF.type,E.InstitutionalOrganisationalBoundaryAssessment) in g
    assert (b,RDF.type,E.InstitutionalTransactionCostAssessment) in g
    assert (a,RDF.type,E.EvidenceAssessment) in g
    assert (b,RDF.type,E.EvidenceAssessment) in g
    assert (a,RDF.type,E.RealisedOutcomeRecord) not in g
    assert (b,RDF.type,E.LegalEnforceabilityAssessment) not in g

@pytest.mark.parametrize('scenario',[
 'medieval-merchant-reputation','self-executing-smart-contract','autonomous-ai-multiagent-market',
 'community-commons-governance','platform-coordination','hybrid-public-private',
 'unknown-transaction-technology','incomplete-insurance-contingencies',
 'cross-border-historical-organisations','noncontractual-cooperation',
])
def test_unseen_arrangements_and_rival_mechanisms(schema,scenario):
    n=Namespace('urn:effo:ieh3:'+scenario+':')
    g=Graph()
    for node,cls in ((n.tx,E.InstitutionalTransactionAccount),
                     (n.arrangementA,E.InstitutionalCoordinationArrangementAccount),
                     (n.arrangementB,E.InstitutionalCoordinationArrangementAccount),
                     (n.assessment,E.InstitutionalGovernanceMechanismComparison),
                     (n.costA,E.InstitutionalTransactionCostAssessment),
                     (n.costB,E.InstitutionalTransactionCostAssessment)):
        g.add((node,RDF.type,cls))
    for prop,v in ((E.ieh3ComparisonArrangement,n.arrangementA),
                   (E.ieh3ComparisonArrangement,n.arrangementB),
                   (E.ieh3ComparisonClaim,n.rivalClaimA),
                   (E.ieh3ComparisonClaim,n.rivalClaimB),
                   (E.ieh3ComparisonEvidence,n.sourceA),
                   (E.ieh3ComparisonEvidence,n.sourceB)):
        g.add((n.assessment,prop,v))
    g.add((n.costA,E.ieh3CostTransaction,n.tx))
    g.add((n.costB,E.ieh3CostTransaction,n.tx))
    assert len(set(g.objects(n.assessment,E.ieh3ComparisonArrangement)))==2
    assert len(set(g.objects(n.assessment,E.ieh3ComparisonClaim)))==2
    assert (n.tx,RDF.type,E.EconomicAgreement) not in g
    assert (n.arrangementA,RDF.type,E.Organisation) not in g
    assert (n.assessment,RDF.type,E.RealisedOutcomeRecord) not in g
    assert (n.costA,RDF.type,E.LegalEnforceabilityAssessment) not in g
    assert not list(schema.triples((None,OWL.equivalentClass,None)))

def test_no_universal_cost_minimisation_or_efficiency(schema):
    for name in CLASS_PARENTS:
        assert not list(schema.objects(E[name],OWL.equivalentClass))
        assert not list(schema.objects(E[name],OWL.disjointWith))
    assert (E.ieh3BoundaryCostAssessment,RDFS.domain,E.InstitutionalOrganisationalBoundaryAssessment) in schema
    assert (E.ieh3CoordinationGame,RDFS.range,E.GameSpecification) in schema

def test_complete_repo_import_closure_and_type_declarations():
    """Mandatory full-checkout gate: fail on missing external declarations."""
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    ids={str(I),*(str(x) for x in IMPORTS)}
    assert ids <= set(modules)
    closure=plan(modules,[str(I)])
    assert ids <= {x['iri'] for x in closure}
    joined=Graph()
    for row in closure: joined.parse(ROOT/row['path'],format='turtle')
    required={p for p in CLASS_PARENTS.values()}
    required.update(n for pair in PROPERTIES.values() for n in pair)
    assert all((E[n],RDF.type,OWL.Class) in joined for n in required)
    schema=Graph().parse(FILE,format='turtle')
    references={v for rel in (RDFS.domain,RDFS.range,RDFS.subClassOf) for v in schema.objects(None,rel)}
    assert references <= set(joined.subjects(RDF.type,OWL.Class))
    assert all(x in {str(s) for s in joined.subjects(RDF.type,OWL.Ontology)} for x in ids)
