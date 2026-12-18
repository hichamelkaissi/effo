"""B7 banking acceptance: modular RDF/OWL semantics, not a truth classifier.

Tests check finite RDFS consequences (subclass, domain, range), traceable
source/context-preserving joins and epistemic boundaries on synthetic KG data.
They do not claim complete OWL 2 DL, causal identification, or reliable
extraction of arbitrary scientific papers. GitHub's OWL workflow is separate.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
B1 = Namespace('urn:effo:banking:b1:bank:')
B3 = Namespace('urn:effo:banking:b3:bank:')
B4 = Namespace('urn:effo:banking:b4:bank:')
B5 = Namespace('urn:effo:banking:b5:bank:')
B6 = Namespace('urn:effo:banking:b6:bank:')
B7 = Namespace('urn:effo:banking:b7:bank:')
U1 = Namespace('urn:effo:banking:b1:unseen:')
U4 = Namespace('urn:effo:banking:b4:unseen:')
U5 = Namespace('urn:effo:banking:b5:unseen:')
U6 = Namespace('urn:effo:banking:b6:unseen:')
U7 = Namespace('urn:effo:banking:b7:unseen:')
PROFILE = Path('ontology/profiles/effo-banking.ttl')
CONTRACT = Path('docs/specifications/domains/banking-b7-acceptance.json')
FIX = Path('tests/fixtures/domains/banking')
BANK_FILES = tuple(FIX / f'b{i}_{name}.ttl' for i, name in (
    (1, 'intermediation'), (2, 'banking_arrangement'),
    (3, 'banking_liquidity'), (4, 'banking_risk_transmission'),
    (5, 'banking_response'), (6, 'banking_oversight'),
    (7, 'banking_cross_domain')))
UNSEEN_FILES = tuple(FIX / f'b{i}_{name}.ttl' for i, name in (
    (1, 'unseen_intermediary'), (2, 'unseen_arrangement'),
    (3, 'unseen_liquidity'), (4, 'unseen_risk_transmission'),
    (5, 'unseen_response'), (6, 'unseen_oversight'),
    (7, 'unseen_cross_domain')))
FOUNDATIONS = tuple(Path(f'ontology/foundations/{name}.ttl') for name in (
    'entity', 'relation', 'epistemology', 'context'))
CORE = tuple(Path(f'ontology/core/{name}.ttl') for name in (
    'agents', 'resources', 'rights-obligations', 'value-money', 'activities',
    'financial-instruments', 'measurement', 'decisions'))
BANK_MODULES = tuple(Path('ontology/domains/banking') / (name + '.ttl')
                     for name in ('banking-intermediation',
                                  'banking-balance-sheet-liquidity',
                                  'banking-risk-transmission',
                                  'banking-risk-response',
                                  'banking-institutional-oversight'))
OTHER_MODULES = tuple(Path(p) for p in (
    'ontology/domains/financial-networks/financial-network-foundations.ttl',
    'ontology/domains/accounting/accounting-ledger-reporting.ttl',
    'ontology/domains/macroeconomics/national-accounts-foundations.ttl',
    'ontology/domains/corporate-finance/corporate-finance-governance.ttl'))
REVIEWS = tuple(Path('constraints/domains/banking') / (name + '-review.ttl')
                for name in ('banking-intermediation',
                             'banking-balance-sheet-liquidity',
                             'banking-risk-transmission',
                             'banking-risk-response',
                             'banking-institutional-oversight'))


def graph(path):
    return Graph().parse(ROOT / path, format='turtle')


def combine(paths):
    out = Graph()
    for file in paths:
        out += graph(file)
    return out


def copy(source):
    target = Graph()
    target += source
    return target


@pytest.fixture(scope='module')
def schema():
    return combine(FOUNDATIONS + CORE + BANK_MODULES + OTHER_MODULES)


@pytest.fixture(scope='module')
def bank():
    return combine(BANK_FILES)


@pytest.fixture(scope='module')
def unseen():
    return combine(UNSEEN_FILES)


# Documentary alignment, not an OWL property chain, causal deduction, or
# empirically validated identity. Local b7: predicates describe this fixture.
BANK_ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
PREFIX b7: <urn:effo:banking:b7:bank:>
SELECT DISTINCT ?case ?subject ?scenario ?transmission ?response ?oversight
                ?statement ?network ?sectorSheet WHERE {
 ?case b7:bankSubject ?subject ; b7:context ?context ; b7:source ?source ;
       b7:scenario ?scenario ; b7:transmission ?transmission ;
       b7:response ?response ; b7:oversight ?oversight ;
       b7:financialStatement ?statement ; b7:network ?network ;
       b7:statisticalView ?sectorSheet ; b7:unit ?unit .
 ?scenario a e:FundingLiquidityScenarioSpecification ;
       e:liquidityScenarioSubject ?subject ;
       e:liquidityScenarioComposition ?composition ;
       e:liquidityScenarioContext ?context ; e:liquidityScenarioSource ?source .
 ?transmission a e:RiskTransmissionSpecification ;
       e:riskTransmissionFrom ?subject ; e:riskTransmissionScenario ?scenario ;
       e:riskTransmissionContext ?context ; e:riskTransmissionSource ?source .
 ?response a e:RiskResponseSpecification ; e:responseSubject ?subject ;
       e:responseTrigger ?transmission ; e:responseContext ?context ;
       e:responseSource ?source .
 ?oversight a e:InstitutionalOversightSpecification ;
       e:oversightSubject ?subject ; e:oversightContext ?context ;
       e:oversightSource ?source .
 ?statement a e:AccountingFinancialStatement ; e:accountingFinancialStatementSource ?source ;
       e:accountingFinancialStatementLine ?line .
 ?line e:accountingStatementLineMeasurement ?measurement .
 ?composition e:positionCompositionMeasurement ?measurement .
 ?network a e:FinancialNetworkSnapshot ; e:financialNetworkSnapshotMember ?subject ;
       e:financialNetworkSnapshotSource ?source .
 ?sectorSheet a e:SectorBalanceSheet ; e:nationalAccountFramework ?framework ;
       e:nationalAccountSector ?sector .
 ?unit a e:InstitutionalAccountingUnit ; e:institutionalAccountingUnitFramework ?framework ;
       e:institutionalAccountingUnitSector ?sector .
}'''

ECOLOGY_ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
PREFIX u7: <urn:effo:banking:b7:unseen:>
SELECT DISTINCT ?case ?subject ?path ?response ?oversight WHERE {
 ?case u7:subject ?subject ; u7:path ?path ; u7:response ?response ;
       u7:oversight ?oversight ; u7:context ?context ; u7:source ?source .
 ?path a e:RiskTransmissionSpecification ; e:riskTransmissionFrom ?subject ;
       e:riskTransmissionContext ?context .
 ?response a e:RiskResponseSpecification ; e:responseSubject ?subject ;
       e:responseTrigger ?path ; e:responseContext ?context ;
       e:responseSource ?source .
 ?oversight a e:InstitutionalOversightSpecification ;
       e:oversightSubject ?subject ; e:oversightContext ?context ;
       e:oversightSource ?source .
}'''


def rows(data, query):
    return set(map(tuple, data.query(query)))


def rdfs_types(schema_graph, facts):
    """Compute finite type entailments from schema domain/range and subclass.

    Unlike OWL 2 DL this does not reason over restrictions, inverse properties,
    equality, rules, or inconsistent ontologies. Missing inference is not
    a proof of negation under open-world semantics.
    """
    result = set(facts.subject_objects(RDF.type))
    parents = {}
    for child, ancestor in schema_graph.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(ancestor)
    for subject, predicate, obj in facts:
        for cls in schema_graph.objects(predicate, RDFS.domain):
            result.add((subject, cls))
        if isinstance(obj, (URIRef, BNode)):
            for cls in schema_graph.objects(predicate, RDFS.range):
                result.add((obj, cls))
    pending = list(result)
    while pending:
        subject, cls = pending.pop()
        for ancestor in parents.get(cls, ()):
            pair = subject, ancestor
            if pair not in result:
                result.add(pair)
                pending.append(pair)
    return result


def test_b7_contract_is_a_scoped_acceptance_artifact():
    d = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert d['stage'] == 'B7' and d['stage_kind'] == 'final-cycle-acceptance'
    assert d['baseline_commit'].startswith('62131b3')
    assert d['ontology_profile'] == str(PROFILE)
    assert d['new_vocabulary'] == {'classes': [], 'properties': [], 'individuals': []}
    assert d['profile_imports'] == [str(E[f'ontology/domains/{p.stem}'])
                                    for p in BANK_MODULES]
    assert set(d['instance_graphs']) == {str(BANK_FILES[-1]), str(UNSEEN_FILES[-1])}
    assert len(d['competencies']) >= 15
    assert len({item['id'] for item in d['competencies']}) == len(d['competencies'])
    assert all(item['question'] and item['boundary'] for item in d['competencies'])
    for path in [d['ontology_profile'], *d['instance_graphs'],
                 *d['reused_graphs'], *d['cross_domain_ontology_files'],
                 *d['opt_in_review_files']]:
        check = Path(path)
        assert not check.is_absolute() and '..' not in check.parts
        assert (ROOT / check).is_file(), path
    assert {'empirical_truth', 'legal_applicability_or_compliance',
            'arbitrary_unseen_paper_ingestion', 'complete_owl_2_dl_inference_by_b7_tests'} <= set(d['not_established'])


def test_profile_imports_existing_modules_and_introduces_no_new_axioms():
    p = graph(PROFILE)
    iri = E['ontology/profiles/effo-banking']
    imports = set(p.objects(iri, OWL.imports))
    assert set(p.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert imports == {E[f'ontology/domains/{n.stem}'] for n in BANK_MODULES}
    assert len(imports) == 5
    for module in BANK_MODULES:
        assert set(graph(module).subjects(RDF.type, OWL.Ontology)) == {
            E[f'ontology/domains/{module.stem}']}
    assert set(p.predicates()) <= {RDF.type, OWL.versionIRI, OWL.imports,
                                   RDFS.label, RDFS.comment}
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                 OWL.NamedIndividual, OWL.Restriction):
        assert not list(p.subjects(RDF.type, kind))
    for forbidden in (OWL.equivalentClass, OWL.disjointWith,
                      OWL.propertyChainAxiom, OWL.someValuesFrom,
                      OWL.allValuesFrom, OWL.maxCardinality, OWL.hasKey):
        assert not list(p.triples((None, forbidden, None)))


@pytest.mark.parametrize('fixture', [BANK_FILES[-1], UNSEEN_FILES[-1]])
def test_b7_kg_instances_do_not_add_canonical_owl_tbox(fixture):
    g = graph(fixture)
    assert len(g) >= 20
    for kind in (OWL.Ontology, OWL.Class, OWL.ObjectProperty,
                 OWL.DatatypeProperty, OWL.NamedIndividual):
        assert not list(g.subjects(RDF.type, kind))
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_new_fixture_effo_vocabulary_is_declared_in_existing_schema(schema):
    kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
             OWL.NamedIndividual)
    for filename in (BANK_FILES[-1], UNSEEN_FILES[-1]):
        for subject, pred, obj in graph(filename):
            if str(pred).startswith(str(E)):
                assert any((pred, RDF.type, cls) in schema for cls in kinds), pred
            if pred == RDF.type and str(obj).startswith(str(E)):
                assert (obj, RDF.type, OWL.Class) in schema, obj


def test_complete_documentary_bank_join_across_six_domain_layers(bank):
    matches = rows(bank, BANK_ALIGNMENT)
    assert matches == {(
        B7.case, B1.mutual, B3.scenario, B4.transmission,
        B5.proposedFundingResponse, B6.oversight,
        B7.statement, B7.networkSnapshot, B7.sectorBalance)}
    assert (B7.depositLine, E.accountingStatementLineMeasurement,
            B1.reportedDepositStock) in bank
    assert (B7.networkEntry, E.financialNetworkLiabilityEntryDebtor, B1.enterprise) in bank
    assert (B7.networkEntry, E.financialNetworkLiabilityEntryCreditor, B1.mutual) in bank
    assert (B4.networkHypothesis, E.financialNetworkStressTransmissionHypothesisFrom, B1.mutual) in bank
    assert (B4.networkHypothesis, E.financialNetworkStressTransmissionHypothesisTo, B1.enterprise) in bank
    assert (B7.networkEntry, E.financialNetworkLiabilityEntryDebtor, B1.mutual) not in bank


@pytest.mark.parametrize('subject,predicate,replacement', [
    (B7.case, B7.context, B1.futureContext),
    (B7.case, B7.source, B1.alternativeReport),
    (B7.statement, E.accountingFinancialStatementSource, B1.alternativeReport),
    (B7.networkSnapshot, E.financialNetworkSnapshotSource, B1.alternativeReport),
    (B7.depositLine, E.accountingStatementLineMeasurement, B1.bankLoanAsset),
    (B7.sectorBalance, E.nationalAccountFramework, B7.otherFramework),
    (B4.transmission, E.riskTransmissionContext, B1.futureContext),
    (B6.oversight, E.oversightSource, B1.alternativeReport),
])
def test_bank_context_source_and_measurement_mutations_break_only_the_join(
        bank, subject, predicate, replacement):
    changed = copy(bank)
    changed.set((subject, predicate, replacement))
    assert not rows(changed, BANK_ALIGNMENT)
    assert (B1.reportedArgument, E.assertsContent, B1.riskClaim) in changed
    assert (B1.researchReport, RDF.type, E.SourceVersion) in changed
    assert (B7.networkEntry, E.financialNetworkLiabilityEntryObligation, B1.loanObligation) in changed


def test_rdfs_infers_actual_named_types_from_properties_without_adding_bank_types(schema):
    # The instances are deliberately untyped. OWL/RDFS domain and range axioms
    # supply the classification, showing an inference rather than mere lookup.
    g = Graph()
    unknown = URIRef('urn:effo:banking:b7:untyped:oversight')
    rule = URIRef('urn:effo:banking:b7:untyped:rule')
    statement = URIRef('urn:effo:banking:b7:untyped:statement')
    line = URIRef('urn:effo:banking:b7:untyped:line')
    unit = URIRef('urn:effo:banking:b7:untyped:unit')
    sector = URIRef('urn:effo:banking:b7:untyped:sector')
    g.add((unknown, E.oversightRule, rule))
    g.add((statement, E.accountingFinancialStatementLine, line))
    g.add((unit, E.institutionalAccountingUnitSector, sector))
    derived = rdfs_types(schema, g)
    for claim in [
        (unknown, E.InstitutionalOversightSpecification),
        (unknown, E.InformationContent),
        (rule, E.InstitutionalRule),
        (statement, E.AccountingFinancialStatement),
        (statement, E.InformationContent),
        (line, E.AccountingStatementLine),
        (unit, E.InstitutionalAccountingUnit),
        (sector, E.InstitutionalAccountingSector),
    ]:
        assert claim in derived, claim
    assert (unknown, E.EconomicAgent) not in derived
    assert (statement, E.FinancialAssetPosition) not in derived


def test_cross_domain_statistical_reporting_not_owl_identity(bank, schema):
    asserted = (B7.case, B7.unit, B7.statisticalUnit)
    assert asserted in bank
    assert B7.statisticalUnit != B1.mutual
    assert not list(bank.triples((None, OWL.sameAs, None)))
    inferred = rdfs_types(schema, bank)
    assert (B7.statisticalUnit, E.InstitutionalAccountingUnit) in inferred
    assert (B1.mutual, E.Organisation) in inferred
    assert (B7.statement, E.InformationContent) in inferred
    assert (B7.sectorBalance, E.NationalAccount) in inferred
    assert (B7.networkSnapshot, E.InformationContent) in inferred


def test_attributed_network_and_model_descriptions_not_executed_activities(schema, bank):
    kinds = rdfs_types(schema, bank)
    descriptions = (B3.scenario, B4.transmission, B5.proposedFundingResponse,
                    B6.oversight, B7.statement, B7.networkSnapshot, B7.case)
    for subject in descriptions:
        assert (subject, E.InformationContent) in kinds
        for outcome in (E.PaymentActivity, E.SettlementActivity,
                        E.FinancialLossEvent, E.RealisedOutcomeRecord):
            assert (subject, outcome) not in kinds
    assert not list(bank.subjects(RDF.type, E.PaymentActivity))
    assert not list(bank.subjects(RDF.type, E.FinancialLossEvent))


def test_unfamiliar_ecology_uses_identical_general_semantics(unseen, schema):
    assert rows(unseen, ECOLOGY_ALIGNMENT) == {(
        U7.ecologicalCase, U4.upstreamWetland, U4.ecologicalPath,
        U5.ecologicalResponse, U6.ecologicalOversight)}
    kinds = rdfs_types(schema, unseen)
    assert (U6.ecologicalOversight, E.InformationContent) in kinds
    assert (U5.ecologicalResponse, E.InformationContent) in kinds
    for unsupported in (E.EconomicAgent, E.Firm, E.DepositInstrument):
        assert (U4.upstreamWetland, unsupported) not in kinds
    assert (U7.ecologicalCase, U7.newWatershedTerm,
            U7.unfamiliarBiologicalProcess) in unseen


@pytest.mark.parametrize('subject,predicate,object_', [
    (U7.ecologicalCase, U7.context, U1.changedSeason),
    (U7.ecologicalCase, U7.source, U7.versionA),
    (U5.ecologicalResponse, E.responseContext, U1.changedSeason),
    (U6.ecologicalOversight, E.oversightSource, U7.versionA),
])
def test_unfamiliar_path_is_context_and_source_sensitive(
        unseen, subject, predicate, object_):
    perturbed = copy(unseen)
    perturbed.set((subject, predicate, object_))
    assert not rows(perturbed, ECOLOGY_ALIGNMENT)
    assert (U7.assertionA, E.assertsContent, U7.novelHypothesis) in perturbed
    assert (U7.assertionB, E.assertsContent, U7.competingHypothesis) in perturbed


def test_competing_claims_keep_sources_and_inconclusive_evidence(bank, unseen):
    assert (B7.assertion, E.assertsContent, B7.attributedClaim) in bank
    assert (B7.assertion, E.hasProvenance, B7.provenance) in bank
    assert (B7.provenance, E.sourceVersion, B1.researchReport) in bank
    assert (B7.assessment, E.assessmentConclusion, E.Inconclusive) in bank
    assert (U7.assertionA, E.assertsContent, U7.novelHypothesis) in unseen
    assert (U7.assertionB, E.assertsContent, U7.competingHypothesis) in unseen
    assert (U7.provenanceA, E.sourceVersion, U1.studySource) in unseen
    assert (U7.provenanceB, E.sourceVersion, U7.versionA) in unseen
    assert (U7.assessmentA, E.assessmentConclusion, E.Inconclusive) in unseen
    assert U7.novelHypothesis != U7.competingHypothesis
    assert not list(unseen.triples((None, OWL.sameAs, None)))


def test_incomplete_case_is_open_not_automatically_false(unseen):
    assert (U7.futureCase, U7.context, U1.changedSeason) in unseen
    assert not list(unseen.objects(U7.futureCase, U7.response))
    assert not list(unseen.objects(U7.futureCase, U7.oversight))
    # Absence means 'not supplied in this KG', never formal negation.
    assert (U7.futureCase, U7.newProcess, U7.unexaminedMechanism) in unseen


def test_existing_documentary_review_remains_explicit_opt_in_only():
    for file in REVIEWS:
        g = graph(file)
        focus = list(g.objects(None, SH.targetClass))
        assert focus, file
        assert all(not str(target).startswith(str(E)) for target in focus)
        assert not list(g.triples((None, SH.closed, None)))
    # No SHACL constraints are imported by the B7 ontology profile.
    p = graph(PROFILE)
    assert not list(p.triples((None, SH.targetClass, None)))


def test_external_terms_never_need_new_effo_owl_declarations(unseen):
    g = graph(UNSEEN_FILES[-1])
    external = {predicate for _, predicate, _ in g
                if str(predicate).startswith(str(U7))}
    assert {U7.newWatershedTerm, U7.newProcess} <= external
    assert not any((predicate, RDF.type, OWL.ObjectProperty) in g
                   for predicate in external)
    assert (U7.ecologicalCase, U7.newWatershedTerm,
            U7.unfamiliarBiologicalProcess) in unseen
