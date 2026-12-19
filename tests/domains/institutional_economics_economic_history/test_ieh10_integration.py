"""IEH10 domain-level integration tests: semantic contracts, not CI-source-string snapshots.

The sole full_repository_* gate needs the actual EFFO checkout. No network or w3id
redirect lookup is performed. The isolated archive is deliberately incomplete.
"""
from collections import defaultdict
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL
import pytest

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/institutional-economics-economic-history'
PROFILE = DOMAIN / 'institutional-economic-history.ttl'
E = Namespace('https://w3id.org/effo/')
PREFIX = 'https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-'
I = URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history')
STEMS = (
 'foundations', 'rights-enforcement', 'transaction-costs-contracts-organisation',
 'evolution-path-dependence', 'political-economy-power-collective-action',
 'markets-firms-states-coordination', 'long-run-structural-transformation',
 'evidence-measurement-causal-interpretation', 'epistemic-generalisation',
)
MODULES = {URIRef(PREFIX + stem): DOMAIN / ('institutional-economic-history-' + stem + '.ttl') for stem in STEMS}

@pytest.fixture(scope='module')
def profile():
    return Graph().parse(PROFILE, format='turtle')

@pytest.fixture(scope='module')
def domain_graphs():
    return {iri: Graph().parse(path,format='turtle') for iri,path in MODULES.items()}

@pytest.fixture(scope='module')
def graph(domain_graphs):
    merged=Graph()
    for g in domain_graphs.values(): merged += g
    return merged


def test_profile_identity_version_imports(profile):
    assert set(profile.subjects(RDF.type,OWL.Ontology))=={I}
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in profile
    assert set(profile.objects(I,OWL.imports))==set(MODULES)
    assert len(MODULES)==9


def test_profile_adds_no_unsupported_axioms(profile):
    assert not list(profile.subjects(RDF.type,OWL.Class))
    assert not list(profile.subjects(RDF.type,OWL.ObjectProperty))
    assert not list(profile.subjects(RDF.type,OWL.DatatypeProperty))
    assert not list(profile.subjects(RDF.type,OWL.NamedIndividual))
    assert not list(profile.triples((None,OWL.sameAs,None)))
    assert not list(profile.triples((None,OWL.equivalentClass,None)))
    assert not list(profile.triples((None,OWL.propertyChainAxiom,None)))
    for pred in (OWL.disjointWith,OWL.hasKey,OWL.someValuesFrom,OWL.allValuesFrom):
        assert not list(profile.triples((None,pred,None)))


def test_domain_module_iris_are_real_and_unique(domain_graphs):
    for iri,g in domain_graphs.items():
        assert set(g.subjects(RDF.type,OWL.Ontology))=={iri}
        assert len(list(g.objects(iri,OWL.versionIRI)))==1
        for pred in (OWL.sameAs,OWL.equivalentClass,OWL.propertyChainAxiom):
            assert not list(g.triples((None,pred,None)))


def test_domain_signature_is_additive_with_no_punning_or_collision(domain_graphs):
    declarations=defaultdict(list)
    for iri,g in domain_graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            for term in g.subjects(RDF.type,kind):
                declarations[term].append((iri,kind))
    assert all(len(owners)==1 for owners in declarations.values()), {str(k):v for k,v in declarations.items() if len(v)!=1}
    assert len([x for x,v in declarations.items() if v[0][1]==OWL.Class])==67
    assert len([x for x,v in declarations.items() if v[0][1]==OWL.ObjectProperty])==403
    assert not any(v[0][1]==OWL.DatatypeProperty for v in declarations.values())


def test_all_nine_modules_are_reachable_through_profile_imports(domain_graphs):
    # Closed over IEH's own IRI subset; external imports require the full repository.
    visited=set()
    active=set()
    def visit(iri):
        if iri in visited: return
        assert iri not in active, 'IEH internal owl:imports cycle'
        assert iri in domain_graphs, 'IEH import absent from declared domain module set'
        active.add(iri)
        for target in domain_graphs[iri].objects(iri,OWL.imports):
            if target in MODULES: visit(target)
        active.remove(iri)
        visited.add(iri)
    for root in MODULES: visit(root)
    assert visited==set(MODULES)
    assert URIRef(PREFIX+'epistemic-generalisation') in MODULES


def test_local_references_to_domain_classes_are_declared(graph,domain_graphs):
    declared=set(graph.subjects(RDF.type,OWL.Class))
    references={v for iri,g in domain_graphs.items() for _,pred,v in g if pred in (RDFS.domain,RDFS.range,RDFS.subClassOf) and isinstance(v,URIRef)}
    for v in references:
        if v in declared: continue
        assert str(v).startswith(str(E)), 'Unexpected external semantic vocabulary'
        # Externally declared canonical EFFO classes are audited in the full-repository gate.
        assert v not in set(graph.subjects(RDF.type,OWL.ObjectProperty))


@pytest.mark.parametrize('domain,range_,predicate', (
    ('InstitutionalRuleInterpretationAccount','InstitutionalConfigurationAccount','institutionalRuleInterpretationAccountConfiguration'),
    ('InstitutionalTransactionAccount','EconomicAgreement','institutionalTransactionAccountAgreement'),
    ('InstitutionalTransitionAssessment','InstitutionalConfigurationAccount','institutionalTransitionAssessmentBefore'),
    ('InstitutionalEconomicMechanismComparison','InstitutionalPowerConfigurationAccount','institutionalPowerMechanismComparisonPower'),
    ('HistoricalCausalIdentificationAssessment','HistoricalSelectionBiasAssessment','historicalCausalIdentificationAssessmentThreat'),
    ('ContextTransferAssessment','InstitutionalNovelMechanismAccount','institutionalCrossContextTransferAssessmentMechanism'),
))
def test_declared_cross_phase_property_contract(graph,domain,range_,predicate):
    if E[domain] == E.ContextTransferAssessment:
        evaluation=Graph().parse(ROOT/'ontology/extensions/epistemology/epistemic-evaluation.ttl')
        assert (E[domain],RDF.type,OWL.Class) in evaluation
    else:
        assert (E[domain],RDF.type,OWL.Class) in graph
    assert (E[predicate],RDF.type,OWL.ObjectProperty) in graph
    assert (E[predicate],RDFS.domain,E[domain]) in graph
    assert (E[predicate],RDFS.range,E[range_]) in graph
    if range_ not in {'EconomicAgreement'}:
        assert (E[range_],RDF.type,OWL.Class) in graph


def _rdfs_infer_types(g, assertions):
    # RDFS2/3 and local subclass propagation, no closed-world negation or causal shortcuts.
    merged=Graph(); merged+=g
    for tr in assertions:merged.add(tr)
    for _ in range(10):
        inferred=set()
        for s,p,o in list(merged):
            for cls in merged.objects(p,RDFS.domain): inferred.add((s,RDF.type,cls))
            for cls in merged.objects(p,RDFS.range): inferred.add((o,RDF.type,cls))
            if p==RDF.type:
                for sup in merged.objects(o,RDFS.subClassOf): inferred.add((s,RDF.type,sup))
        fresh=inferred-set(merged)
        if not fresh:break
        for tr in fresh:merged.add(tr)
    return merged


@pytest.mark.parametrize('scenario',(
 'medieval-merchant-contracts','unknown-mutual-credit-network',
 'unseen-ai-cooperative','unrecorded-state-market-hybrid',
 'contested-colonial-trade-institution','revised-economic-census',
 'hypothetical-cross-border-right','future-algorithmic-collective-action',
 'conflicting-archival-testimonies','unfamiliar-property-governance'))
def test_unseen_scenarios_allow_rival_claims_without_auto_truth(graph,scenario):
    ex=Namespace('urn:ieh10:'+scenario+':')
    triples=[
      (ex.account,E.institutionalConfigurationAccountClaim,ex.institutionalHypothesis),
      (ex.sequence,E.institutionalHistoricalSequenceAccountEarlier,ex.earlierEpisode),
      (ex.review,E.historicalCausalIdentificationAssessmentClaim,ex.causalHypothesis),
      (ex.review,E.historicalCausalIdentificationAssessmentThreat,ex.selectionThreat),
      (ex.newMechanism,E.institutionalNovelMechanismAccountTheory,ex.newTheory),
      (ex.transfer,E.institutionalCrossContextTransferAssessmentMechanism,ex.newMechanism),
      (ex.transfer,E.transferSourceContext,ex.pastContext),
      (ex.transfer,E.transferTargetContext,ex.futureContext),
      (ex.transfer,E.transferBridgePremise,ex.assumption),
      (ex.compare,E.institutionalGeneralisationComparisonAlternative,ex.rivalOne),
      (ex.compare,E.institutionalGeneralisationComparisonAlternative,ex.rivalTwo),
      (ex.align,E.institutionalKnowledgeGraphAlignmentAssessmentCandidate,ex.possibleReferent),
      (ex.align,E.institutionalKnowledgeGraphAlignmentAssessmentExpression,ex.sourceExpression),
    ]
    result=_rdfs_infer_types(graph,triples)
    assert (ex.account,RDF.type,E.InstitutionalConfigurationAccount) in result
    assert (ex.review,RDF.type,E.HistoricalCausalIdentificationAssessment) in result
    assert (ex.transfer,RDF.type,E.ContextTransferAssessment) in result
    assert (ex.align,RDF.type,E.InstitutionalKnowledgeGraphAlignmentAssessment) in result
    assert (ex.newTheory,RDF.type,E.Proposition) in result
    assert (ex.selectionThreat,RDF.type,E.HistoricalSelectionBiasAssessment) in result
    assert len(set(result.objects(ex.compare,E.institutionalGeneralisationComparisonAlternative)))==2
    for claimed in (ex.causalHypothesis,ex.earlierEpisode,ex.rivalOne,ex.possibleReferent):
        for unwanted in (E.Event,E.Occurrence,E.RealisedOutcomeRecord,E.LegalEnforceabilityAssessment):
            assert (claimed,RDF.type,unwanted) not in result
    assert (ex.sourceExpression,OWL.sameAs,ex.possibleReferent) not in result
    assert (ex.earlierEpisode,RDF.type,E.HistoricalEconomicEpisodeAccount) in result


def test_provenance_and_defeaters_are_preserved_without_causal_assertion(graph):
    ex=Namespace('urn:ieh10:archival:')
    triples=[
      (ex.archival,E.historicalArchivalSourceAccountArchiveRecord,ex.sourceVersion),
      (ex.archival,E.historicalArchivalSourceAccountArchiveClaim,ex.reportedClaim),
      (ex.synthesis,E.historicalEvidenceSynthesisDependence,ex.sharedSource),
      (ex.revision,E.institutionalNovelEvidenceIntegrationAssessmentPriorSynthesis,ex.synthesis),
      (ex.revision,E.institutionalNovelEvidenceIntegrationAssessmentNewItem,ex.newEvidence),
      (ex.challenge,E.institutionalEpistemicChallengeAssessmentClaim,ex.reportedClaim),
      (ex.challenge,E.institutionalEpistemicChallengeAssessmentDefeater,ex.defeater),
    ]
    result=_rdfs_infer_types(graph,triples)
    assert (ex.sourceVersion,RDF.type,E.SourceVersion) in result
    assert (ex.reportedClaim,RDF.type,E.Proposition) in result
    assert (ex.sharedSource,RDF.type,E.EvidenceDependenceRecord) in result
    assert (ex.defeater,RDF.type,E.DefeaterAssessment) in result
    assert (ex.reportedClaim,RDF.type,E.Event) not in result
    assert (ex.reportedClaim,RDF.type,E.RealisedOutcomeRecord) not in result


def test_full_repository_import_closure_declarations_and_no_cycle():
    # Full repository gate, not bypassed or weakened. Requires complete checkout.
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    closure_iris={d['iri'] for d in closure}
    assert {str(x) for x in MODULES} <= closure_iris
    assert len(closure_iris)==len(closure)
    combined=Graph()
    for entry in closure:
        combined.parse(ROOT/entry['path'],format='turtle')
    assert set(combined.objects(I,OWL.imports))==set(MODULES)
    classes=set(combined.subjects(RDF.type,OWL.Class))
    objects=set(combined.subjects(RDF.type,OWL.ObjectProperty))
    for iri in MODULES:
        local=Graph().parse(MODULES[iri],format='turtle')
        for term in local.subjects(RDF.type,OWL.Class):
            assert term in classes
        for term in local.subjects(RDF.type,OWL.ObjectProperty):
            assert term in objects
        for _,p,o in local:
            if p in (RDFS.domain,RDFS.range,RDFS.subClassOf) and isinstance(o,URIRef) and str(o).startswith(str(E)):
                assert o in classes, f'Undeclared class {o} in {iri}'
    for _,p,o in combined:
        if p in (RDFS.domain,RDFS.range,RDFS.subClassOf) and isinstance(o,URIRef) and str(o).startswith(str(E)):
            # Full closure must have explicit OWL type declaration for used EFFO class.
            assert o in classes, f'Undeclared class {o}'
