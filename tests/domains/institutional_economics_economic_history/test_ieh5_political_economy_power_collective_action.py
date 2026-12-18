"""IEH5 political economy and collective action: strict schema, reasoning and KG checks.

The full-repository import gate is mandatory in an EFFO checkout; isolated
package staging explicitly deselects only that gate.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'ontology/domains/institutional-economics-economic-history'
FILE=BASE/'institutional-economic-history-political-economy-power-collective-action.ttl'
E=Namespace('https://w3id.org/effo/')
N='https://w3id.org/effo/ontology/'
I=URIRef(N+'domains/institutional-economics-economic-history-political-economy-power-collective-action')
PRE=URIRef(N+'domains/institutional-economics-economic-history-evolution-path-dependence')
PARENTS={'InstitutionalBargainingAssessment': 'EvidenceAssessment',
 'InstitutionalCoalitionAccount': 'InformationContent',
 'InstitutionalCollectiveActionAssessment': 'EvidenceAssessment',
 'InstitutionalCommitmentCredibilityAssessment': 'EvidenceAssessment',
 'InstitutionalDistributionalConflictAssessment': 'EvidenceAssessment',
 'InstitutionalPoliticalReformAssessment': 'EvidenceAssessment',
 'InstitutionalPowerConfigurationAccount': 'InformationContent',
 'InstitutionalPowerMechanismComparison': 'InformationContent'}
PROPERTIES={'institutionalBargainingAssessmentActor': ('InstitutionalBargainingAssessment', 'EconomicAgent'),
 'institutionalBargainingAssessmentClaim': ('InstitutionalBargainingAssessment', 'Proposition'),
 'institutionalBargainingAssessmentContext': ('InstitutionalBargainingAssessment', 'Context'),
 'institutionalBargainingAssessmentGame': ('InstitutionalBargainingAssessment', 'GameSpecification'),
 'institutionalBargainingAssessmentIncentive': ('InstitutionalBargainingAssessment', 'IncentiveDescription'),
 'institutionalBargainingAssessmentInstitution': ('InstitutionalBargainingAssessment', 'InstitutionalConfigurationAccount'),
 'institutionalCoalitionAccountClaim': ('InstitutionalCoalitionAccount', 'Proposition'),
 'institutionalCoalitionAccountContext': ('InstitutionalCoalitionAccount', 'Context'),
 'institutionalCoalitionAccountCoordination': ('InstitutionalCoalitionAccount', 'InstitutionalCoordinationArrangementAccount'),
 'institutionalCoalitionAccountEvidence': ('InstitutionalCoalitionAccount', 'EvidenceItem'),
 'institutionalCoalitionAccountInstitution': ('InstitutionalCoalitionAccount', 'InstitutionalConfigurationAccount'),
 'institutionalCoalitionAccountParticipant': ('InstitutionalCoalitionAccount', 'EconomicAgent'),
 'institutionalCollectiveActionAssessmentActor': ('InstitutionalCollectiveActionAssessment', 'EconomicAgent'),
 'institutionalCollectiveActionAssessmentClaim': ('InstitutionalCollectiveActionAssessment', 'Proposition'),
 'institutionalCollectiveActionAssessmentCoalition': ('InstitutionalCollectiveActionAssessment', 'InstitutionalCoalitionAccount'),
 'institutionalCollectiveActionAssessmentEvidence': ('InstitutionalCollectiveActionAssessment', 'EvidenceItem'),
 'institutionalCollectiveActionAssessmentGame': ('InstitutionalCollectiveActionAssessment', 'GameSpecification'),
 'institutionalCollectiveActionAssessmentMechanism': ('InstitutionalCollectiveActionAssessment', 'EconomicMechanismRecord'),
 'institutionalCommitmentCredibilityAssessmentContext': ('InstitutionalCommitmentCredibilityAssessment', 'Context'),
 'institutionalCommitmentCredibilityAssessmentEvidence': ('InstitutionalCommitmentCredibilityAssessment', 'EvidenceItem'),
 'institutionalCommitmentCredibilityAssessmentGame': ('InstitutionalCommitmentCredibilityAssessment', 'GameSpecification'),
 'institutionalCommitmentCredibilityAssessmentPromise': ('InstitutionalCommitmentCredibilityAssessment', 'Proposition'),
 'institutionalCommitmentCredibilityAssessmentRule': ('InstitutionalCommitmentCredibilityAssessment', 'InstitutionalRule'),
 'institutionalCommitmentCredibilityAssessmentSource': ('InstitutionalCommitmentCredibilityAssessment', 'SourceVersion'),
 'institutionalPowerMechanismComparisonAlternative': ('InstitutionalPowerMechanismComparison', 'InstitutionalPoliticalReformAssessment'),
 'institutionalPowerMechanismComparisonClaim': ('InstitutionalPowerMechanismComparison', 'Proposition'),
 'institutionalPowerMechanismComparisonContext': ('InstitutionalPowerMechanismComparison', 'Context'),
 'institutionalPowerMechanismComparisonMechanism': ('InstitutionalPowerMechanismComparison', 'EconomicMechanismRecord'),
 'institutionalPowerMechanismComparisonPower': ('InstitutionalPowerMechanismComparison', 'InstitutionalPowerConfigurationAccount'),
 'institutionalPowerMechanismComparisonSource': ('InstitutionalPowerMechanismComparison', 'SourceVersion'),
 'institutionalDistributionalConflictAssessmentDistributionActor': ('InstitutionalDistributionalConflictAssessment', 'EconomicAgent'),
 'institutionalDistributionalConflictAssessmentDistributionClaim': ('InstitutionalDistributionalConflictAssessment', 'Proposition'),
 'institutionalDistributionalConflictAssessmentDistributionContext': ('InstitutionalDistributionalConflictAssessment', 'Context'),
 'institutionalDistributionalConflictAssessmentDistributionEvidence': ('InstitutionalDistributionalConflictAssessment', 'EvidenceItem'),
 'institutionalDistributionalConflictAssessmentDistributionMechanism': ('InstitutionalDistributionalConflictAssessment', 'EconomicMechanismRecord'),
 'institutionalDistributionalConflictAssessmentDistributionRight': ('InstitutionalDistributionalConflictAssessment', 'EconomicRight'),
 'institutionalPowerConfigurationAccountActor': ('InstitutionalPowerConfigurationAccount', 'EconomicAgent'),
 'institutionalPowerConfigurationAccountClaim': ('InstitutionalPowerConfigurationAccount', 'Proposition'),
 'institutionalPowerConfigurationAccountContext': ('InstitutionalPowerConfigurationAccount', 'Context'),
 'institutionalPowerConfigurationAccountOrganisation': ('InstitutionalPowerConfigurationAccount', 'Organisation'),
 'institutionalPowerConfigurationAccountRule': ('InstitutionalPowerConfigurationAccount', 'InstitutionalRule'),
 'institutionalPowerConfigurationAccountSource': ('InstitutionalPowerConfigurationAccount', 'SourceVersion'),
 'institutionalPoliticalReformAssessmentAfter': ('InstitutionalPoliticalReformAssessment', 'InstitutionalConfigurationAccount'),
 'institutionalPoliticalReformAssessmentBefore': ('InstitutionalPoliticalReformAssessment', 'InstitutionalConfigurationAccount'),
 'institutionalPoliticalReformAssessmentClaim': ('InstitutionalPoliticalReformAssessment', 'Proposition'),
 'institutionalPoliticalReformAssessmentCoalition': ('InstitutionalPoliticalReformAssessment', 'InstitutionalCoalitionAccount'),
 'institutionalPoliticalReformAssessmentEvidence': ('InstitutionalPoliticalReformAssessment', 'EvidenceItem'),
 'institutionalPoliticalReformAssessmentTransition': ('InstitutionalPoliticalReformAssessment', 'InstitutionalTransitionAssessment')}

@pytest.fixture(scope='module')
def schema(): return Graph().parse(FILE,format='turtle')

def test_ontology_identity_version_and_exact_import(schema):
    assert set(schema.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in schema
    assert set(schema.objects(I,OWL.imports))=={PRE}

def test_exact_signature_and_no_prior_redeclarations(schema):
    assert set(schema.subjects(RDF.type,OWL.Class))=={E[n] for n in PARENTS}
    assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[n] for n in PROPERTIES}
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
    predecessors=list(BASE.glob('institutional-economic-history-*.ttl'))
    assert len(predecessors)>=5
    for prior in predecessors:
        if prior==FILE:continue
        p=Graph().parse(prior,format='turtle')
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(schema.subjects(RDF.type,kind)).isdisjoint(set(p.subjects(RDF.type,kind)))

@pytest.mark.parametrize('name,parent',sorted(PARENTS.items()))
def test_class_parent_definition(schema,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in schema
    assert list(schema.objects(E[name],RDFS.label))
    assert list(schema.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name,types',sorted(PROPERTIES.items()))
def test_property_signature_and_documentation(schema,name,types):
    d,r=types
    assert (E[name],RDFS.domain,E[d]) in schema
    assert (E[name],RDFS.range,E[r]) in schema
    assert list(schema.objects(E[name],RDFS.comment))
    assert list(schema.objects(E[name],RDFS.label))

@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_no_unwarranted_property_entailment(schema,name):
    for prop in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.propertyDisjointWith,RDFS.subPropertyOf):
        assert not list(schema.objects(E[name],prop))
    for kind in (OWL.TransitiveProperty,OWL.SymmetricProperty,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.AsymmetricProperty):
        assert (E[name],RDF.type,kind) not in schema

@pytest.mark.parametrize('operator',[
    OWL.equivalentClass,OWL.disjointWith,OWL.Restriction,OWL.hasKey,OWL.oneOf,
    OWL.unionOf,OWL.intersectionOf,OWL.complementOf,OWL.sameAs,
    OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue,
    OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,
])
def test_no_forced_closed_world_or_deterministic_axioms(schema,operator):
    assert not list(schema.triples((None,operator,None)))

def test_prior_domain_import_is_transitively_sufficient(schema):
    assert (I,OWL.imports,PRE) in schema
    assert (E.InstitutionalCollectiveActionAssessment,RDFS.subClassOf,E.EvidenceAssessment) in schema
    for external in ['EconomicAgent','Organisation','InstitutionalRule','EconomicRight','IncentiveDescription','GameSpecification','EconomicMechanismRecord','EvidenceItem','Proposition','Context','SourceVersion','InstitutionalConfigurationAccount','InstitutionalTransitionAssessment','InstitutionalCoordinationArrangementAccount']:
        assert (E[external],RDF.type,OWL.Class) not in schema

def test_regulatory_scope_is_not_automatic_enactment(schema):
    links={str(x) for x in schema.objects(I,RDFS.seeAlso)}
    assert any('mandates.un.org/mandate/A/RES/58/4' in x for x in links)
    assert any('OECD-LEGAL-0435' in x for x in links)
    assert any('OECD-LEGAL-0379' in x for x in links)
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

@pytest.mark.parametrize('case',[
 'medieval-merchant-coalition','autonomous-ai-council','climate-cooperative','resource-rights-dispute',
 'revolutionary-bargaining','minority-veto','informal-customary-authority',
 'public-integrity-review','decentralised-currency-governance','historical-parliamentary-reform',
 'cross-border-platform-governance','central-bank-credibility','unknown-future-coalition',
 'contested-distribution-of-resources','dynamic-threat-and-promise',
])
def test_unseen_rival_political_mechanisms_knowledge_graph(schema,case):
    n=Namespace('urn:effo:ieh5:'+case+':')
    g=Graph()
    for s,c in ((n.power,E.InstitutionalPowerConfigurationAccount),
                (n.coalition,E.InstitutionalCoalitionAccount),
                (n.collective,E.InstitutionalCollectiveActionAssessment),
                (n.reform,E.InstitutionalPoliticalReformAssessment),
                (n.comparison,E.InstitutionalPowerMechanismComparison)):
        g.add((s,RDF.type,c))
    for p,o in ((E.institutionalPowerMechanismComparisonPower,n.power),
                (E.institutionalPowerMechanismComparisonAlternative,n.reform),
                (E.institutionalPowerMechanismComparisonClaim,n.claimA),
                (E.institutionalPowerMechanismComparisonClaim,n.claimB),
                (E.institutionalPowerMechanismComparisonSource,n.sourceA),
                (E.institutionalPowerMechanismComparisonSource,n.sourceB)):
        g.add((n.comparison,p,o))
    g.add((n.collective,E.institutionalCollectiveActionAssessmentCoalition,n.coalition))
    g.add((n.reform,E.institutionalPoliticalReformAssessmentAfter,n.future))
    assert len(set(g.objects(n.comparison,E.institutionalPowerMechanismComparisonClaim)))==2
    assert len(set(g.objects(n.comparison,E.institutionalPowerMechanismComparisonSource)))==2
    assert (n.future,RDF.type,E.RealisedOutcomeRecord) not in g
    assert (n.power,RDF.type,E.LegalApplicabilityRecord) not in g
    assert (n.claimA,RDF.type,E.ScientificResult) not in g
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_positive_rdfs_entailment_without_causal_upgrade(schema):
    s=URIRef('urn:ieh5:assessment')
    o=URIRef('urn:ieh5:asserted-claim')
    property=E.institutionalCollectiveActionAssessmentClaim
    g=Graph()
    for t in schema:g.add(t)
    g.add((s,property,o))
    # Explicit RDFS domain, range and superclass reasoning. No OWL entailment
    # claims are made from the absence of world-level facts.
    for _ in range(4):
        add=set()
        for subj,pred,obj in list(g):
            for typ in schema.objects(pred,RDFS.domain):add.add((subj,RDF.type,typ))
            for typ in schema.objects(pred,RDFS.range):add.add((obj,RDF.type,typ))
            if pred==RDF.type:
                for sup in schema.objects(obj,RDFS.subClassOf):add.add((subj,RDF.type,sup))
        missing=add-set(g)
        if not missing:break
        for t in missing:g.add(t)
    assert (s,RDF.type,E.InstitutionalCollectiveActionAssessment) in g
    assert (s,RDF.type,E.EvidenceAssessment) in g
    assert (o,RDF.type,E.Proposition) in g
    assert (s,RDF.type,E.RealisedOutcomeRecord) not in g

def test_conflicting_power_accounts_do_not_force_single_rank_or_ideology(schema):
    n=Namespace('urn:ieh5:plural:')
    g=Graph()
    g.add((n.account,E.institutionalPowerConfigurationAccountClaim,n.deJureClaim))
    g.add((n.account,E.institutionalPowerConfigurationAccountClaim,n.deFactoClaim))
    g.add((n.account,E.institutionalPowerConfigurationAccountClaim,n.thirdInterpretation))
    assert len(set(g.objects(n.account,E.institutionalPowerConfigurationAccountClaim)))==3
    assert (E.institutionalPowerConfigurationAccountClaim,RDF.type,OWL.FunctionalProperty) not in schema
    assert not list(schema.triples((None,OWL.disjointWith,None)))

def test_actual_full_checkout_import_closure_and_external_class_declarations():
    # Do not weaken or skip this in GitHub CI. Isolated packaging excludes it
    # because the full EFFO dependency graph lives outside the archive.
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    combined=Graph()
    for entry in closure:
        combined.parse(ROOT/entry['path'],format='turtle')
    expected=set(PARENTS.values())
    expected.update(c for pair in PROPERTIES.values() for c in pair)
    declared=set(combined.subjects(RDF.type,OWL.Class))
    assert {E[x] for x in expected} <= declared
    assert {str(I),str(PRE)} <= {str(x) for x in combined.subjects(RDF.type,OWL.Ontology)}
    assert set(combined.objects(I,OWL.imports))=={PRE}
