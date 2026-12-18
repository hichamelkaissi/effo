"""C6: cross-domain reuse, inference boundaries and unfamiliar-context competencies.

Fixtures are synthetic KG data, not new EFFO axioms. RDFS materialisation and
SPARQL/SHACL-SELECT checks test bounded behaviour, not full OWL 2 DL reasoning,
scientific truth, legal enforceability or empirical validation. The repository's
existing reasoner and evidence workflows remain authoritative for their scope.
"""
from pathlib import Path
import importlib.util
import json

import pytest
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
C = Namespace('urn:effo:cf6:corporate:')
U = Namespace('urn:effo:cf6:unseen:')
APP = Namespace('urn:effo:contextual-applicability-review:')
P2 = Namespace('urn:effo:cf2:review:')
P3 = Namespace('urn:effo:cf3:review:')
P4 = Namespace('urn:effo:cf4:review:')
P5 = Namespace('urn:effo:cf5:review:')
FIXTURES = Path('tests/fixtures/domains/corporate-finance')
COMPANY = FIXTURES / 'c6_integrated_corporate.ttl'
UNSEEN = FIXTURES / 'c6_unseen_interdisciplinary.ttl'
SCHEMAS = [
    'ontology/domains/corporate-finance/corporate-finance-allocation.ttl',
    'ontology/domains/corporate-finance/corporate-finance-claims.ttl',
    'ontology/domains/corporate-finance/corporate-finance-valuation-scenarios.ttl',
    'ontology/domains/corporate-finance/corporate-finance-governance.ttl',
]
PROFILES = [
    ('constraints/domains/corporate-finance/corporate-finance-allocation-review.ttl',
     P2.ReadyForDecisionReview),
    ('constraints/domains/corporate-finance/corporate-finance-valuation-review.ttl',
     P4.ReadyForValuationReview),
    ('constraints/domains/corporate-finance/corporate-finance-governance-review.ttl',
     P5.ReadyForGovernanceReview),
    ('constraints/domains/corporate-finance/corporate-finance-claims-review.ttl',
     P3.DocumentedRelationReview),
    ('constraints/profiles/epistemology/contextual-applicability-review.ttl',
     APP.ContextApplicationReview),
]


def parse(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def company():
    return parse(COMPANY)


@pytest.fixture(scope='module')
def novel():
    return parse(UNSEEN)


def _violations(data, profile, target):
    """Review selected SHACL property controls and the profile's actual SELECTs.

    This is a lightweight SPARQL agreement check, not a substitute for pySHACL.
    """
    shapes = parse(profile)
    affected = set(data.subjects(RDF.type, target))
    problems = []
    for shape in shapes.subjects(SH.targetClass, target):
        for subject in affected:
            for constraint in shapes.objects(shape, SH.property):
                predicate = shapes.value(constraint, SH.path)
                values = list(data.objects(subject, predicate))
                lower = shapes.value(constraint, SH.minCount)
                upper = shapes.value(constraint, SH.maxCount)
                if lower is not None and len(values) < int(lower):
                    problems.append((subject, predicate, 'minCount'))
                if upper is not None and len(values) > int(upper):
                    problems.append((subject, predicate, 'maxCount'))
                for value in values:
                    clazz = shapes.value(constraint, SH['class'])
                    dtype = shapes.value(constraint, SH.datatype)
                    kind = shapes.value(constraint, SH.nodeKind)
                    allowed = shapes.value(constraint, SH['in'])
                    minimum = shapes.value(constraint, SH.minLength)
                    if clazz is not None and (value, RDF.type, clazz) not in data:
                        problems.append((subject, predicate, 'class'))
                    if dtype is not None and (not isinstance(value, Literal)
                                             or value.datatype != dtype):
                        problems.append((subject, predicate, 'datatype'))
                    if kind == SH.BlankNodeOrIRI and not isinstance(value, (URIRef, BNode)):
                        problems.append((subject, predicate, 'nodeKind'))
                    if allowed is not None and value not in set(shapes.items(allowed)):
                        problems.append((subject, predicate, 'in'))
                    if minimum is not None and len(str(value)) < int(minimum):
                        problems.append((subject, predicate, 'minLength'))
            for constraint in shapes.objects(shape, SH.sparql):
                raw = shapes.value(constraint, SH.select)
                assert raw is not None
                query = str(raw).replace('$this', '?this')
                if any(True for _ in data.query(query, initBindings={'this': subject})):
                    problems.append((subject, constraint, 'SPARQL'))
    return problems


def _all_profiles_valid(data):
    return all(not _violations(data, file, target) for file, target in PROFILES)


@pytest.mark.parametrize('file', [COMPANY, UNSEEN])
def test_fixture_is_nontrivial_parseable_instance_data(file):
    g = parse(file)
    assert len(g) > 100
    assert not list(g.subjects(RDF.type, OWL.Ontology))
    assert not any(str(s).startswith(str(E)) for s in g.subjects(RDF.type, OWL.Class))
    assert not any(str(s).startswith(str(E)) for s in g.subjects(RDF.type, OWL.ObjectProperty))


@pytest.mark.parametrize('file', SCHEMAS)
def test_existing_c2_c5_schema_is_opt_in_and_theory_neutral(file):
    g = parse(file)
    assert len(set(g.subjects(RDF.type, OWL.Class))) == 1
    assert not list(g.triples((None, OWL.equivalentClass, None)))
    assert not list(g.triples((None, OWL.propertyChainAxiom, None)))
    assert not list(g.triples((None, OWL.someValuesFrom, None)))
    assert not list(g.triples((None, OWL.allValuesFrom, None)))
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))


CORPORATE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX app: <urn:effo:contextual-applicability-review:>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT DISTINCT ?issuer ?arrangement ?allocation ?scenario ?entry ?game ?statement ?review
WHERE {
  ?arrangement e:governanceParticipant ?issuer ;
       e:governanceDecision ?decision ; e:governanceContent ?claim ;
       e:governanceContent ?conclusion ;
       e:governanceContext ?scope ; e:governanceSource ?source .
  ?allocation e:allocationDecision ?decision ;
       e:allocationContext ?scope ; e:allocationAlternative ?alternative .
  ?decision e:feasibleAlternative ?alternative .
  ?scenario e:scenarioSubject ?issuer ; e:scenarioContext ?scope ;
       e:scenarioFinancing ?allocation ; e:scenarioValuation ?valuation ;
       e:scenarioSource ?source .
  ?valuation e:valueSubject ?issuer ; e:valueContext ?scope ; e:valueTime ?period .
  ?entry e:financialNetworkLiabilityEntryDebtor ?issuer ; e:financialNetworkLiabilityEntryClaim ?liabilityClaim ;
       e:financialNetworkLiabilityEntrySource ?source .
  ?snapshot e:financialNetworkSnapshotEntry ?entry ; e:financialNetworkSnapshotMember ?issuer .
  ?claimRelation e:claimRelationAllocation ?allocation ;
       e:claimRelationFirst ?liabilityClaim .
  ?game e:gameSpecificationClaim ?claim .
  ?statement e:accountingFinancialStatementSource ?source ; e:accountingFinancialStatementPeriod ?period ; e:accountingFinancialStatementLine ?line .
  ?line e:accountingStatementLineMeasurement/e:measurementSubject ?issuer .
  ?review app:targetProposition ?conclusion ;
       app:independentDisposition "supported"^^xsd:string .
}'''


def _company_join(g):
    return set(map(tuple, g.query(CORPORATE_JOIN)))


def test_corporate_case_composes_nine_concept_families(company):
    results = _company_join(company)
    assert results == {(
        C.issuer, C.arrangement, C.fundingPlan, C.scenario,
        C.liabilityEntry, C.game, C.statement, C.applicabilityReview)}


@pytest.mark.parametrize('old,new,predicate', [
    (C.fundingPlan, C.otherPlan, E.scenarioFinancing),
    (C.issuer, C.bank, E.financialNetworkLiabilityEntryDebtor),
    (C.conditionalDecision, C.otherDecision, E.governanceDecision),
    (C.targetSource, C.unrelatedSource, E.accountingFinancialStatementSource),
])
def test_cross_domain_join_rejects_wrong_relationships(company, old, new, predicate):
    g = Graph()
    g += company
    assert _company_join(g)
    # Mutate only the relevant edge. No repair through unrelated path labels.
    if predicate == E.scenarioFinancing:
        subject = C.scenario
    elif predicate == E.financialNetworkLiabilityEntryDebtor:
        subject = C.liabilityEntry
    elif predicate == E.governanceDecision:
        subject = C.arrangement
    else:
        subject = C.statement
    g.remove((subject, predicate, old))
    g.add((subject, predicate, new))
    assert not _company_join(g)


UNSEEN_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX app: <urn:effo:contextual-applicability-review:>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?organisation ?governance ?allocation ?scenario ?game ?review
WHERE {
  ?organisation a e:Organisation .
  ?governance e:governanceParticipant ?organisation ;
       e:governanceDecision ?decision ; e:governanceContext ?setting ;
       e:governanceContent ?claim .
  ?allocation e:allocationDecision ?decision ;
       e:allocationContext ?setting ; e:allocationUse ?subject .
  ?scenario e:scenarioSubject ?subject ; e:scenarioContext ?setting ;
       e:scenarioFinancing ?allocation ; e:scenarioCondition ?bridge .
  ?game e:gameSpecificationClaim ?claim .
  ?review app:bridgeProposition ?bridge ; app:transferDisposition "supported"^^xsd:string .
}'''


def test_unseen_problem_composes_same_schema_without_corporate_presumptions(novel):
    assert set(map(tuple, novel.query(UNSEEN_JOIN))) == {(
        U.cooperative, U.governance, U.resourceAllocation,
        U.engineeringScenario, U.coordinationGame, U.applicabilityReview)}
    assert (U.newModel, RDF.type, U.UnfamiliarControlModel) in novel
    assert (U.UnfamiliarControlModel, RDFS.subClassOf, E.ModelSpecification) in novel
    assert (U.coastalBarrier, U.hasNovelControlMechanism, U.newModel) in novel
    for cls in (E.Firm, E.DebtInstrument, E.EquityInstrument,
                E.GameEquilibriumCandidate, E.EconomicTransaction):
        assert not list(novel.subjects(RDF.type, cls))


@pytest.mark.parametrize('scenario', ['company', 'novel'])
@pytest.mark.parametrize('profile', range(len(PROFILES)))
def test_existing_opt_in_profiles_accept_cross_domain_positive_cases(
        company, novel, scenario, profile):
    g = company if scenario == 'company' else novel
    file, target = PROFILES[profile]
    assert not _violations(g, file, target)


def test_independent_target_support_does_not_repair_obsolete_transfer(company):
    assert (C.obsoleteTransferWarrant, E.guardianWarrantDisposition,
            Literal('challenged', datatype=XSD.string)) in company
    assert (C.materialChangeChallenge, E.guardianChallengeWarrant,
            C.obsoleteTransferWarrant) in company
    assert (C.targetWarrant, E.guardianWarrantDisposition,
            Literal('supported', datatype=XSD.string)) in company
    assert not _violations(company, PROFILES[-1][0], APP.ContextApplicationReview)
    assert (C.sourceWarrant, E.guardianWarrantDisposition,
            Literal('supported', datatype=XSD.string)) in company


@pytest.mark.parametrize('predicate,subject', [
    (E.guardianWarrantEvidence, C.targetWarrant),
    (E.guardianWarrantPremise, C.targetWarrant),
    (APP.targetWarrant, C.applicabilityReview),
])
def test_target_support_loses_review_readiness_without_its_own_grounds(
        company, predicate, subject):
    g = Graph()
    g += company
    for obj in list(g.objects(subject, predicate)):
        g.remove((subject, predicate, obj))
    assert _violations(g, PROFILES[-1][0], APP.ContextApplicationReview)
    assert (C.sourceWarrant, E.guardianWarrantConclusion, C.projectClaim) in g


def test_defeater_specific_to_independent_warrant_changes_conclusion_review(company):
    g = Graph()
    g += company
    g.add((C.newTargetDefeater, RDF.type, E.GuardianInferenceChallenge))
    g.add((C.newTargetDefeater, E.guardianChallengeWarrant, C.targetWarrant))
    g.add((C.applicabilityReview, APP.openDefeater, C.newTargetDefeater))
    assert _violations(g, PROFILES[-1][0], APP.ContextApplicationReview)
    assert (C.materialChangeChallenge, E.guardianChallengeWarrant,
            C.obsoleteTransferWarrant) in g


def test_supported_bridge_justifies_review_despite_nonessential_context_difference(novel):
    assert U.sourceInquiry != U.targetInquiry
    assert (U.changedCoating, RDF.type, E.Proposition) in novel
    assert (U.bridgeWarrant, E.guardianWarrantConclusion, U.mechanismStable) in novel
    assert not _violations(novel, PROFILES[-1][0], APP.ContextApplicationReview)


@pytest.mark.parametrize('predicate,subject', [
    (APP.bridgeWarrant, U.applicabilityReview),
    (E.guardianWarrantEvidence, U.bridgeWarrant),
    (E.guardianWarrantPremise, U.transferWarrant),
])
def test_supported_transfer_must_name_bridge_and_document_target_grounds(
        novel, predicate, subject):
    g = Graph()
    g += novel
    if predicate == E.guardianWarrantPremise:
        g.remove((subject, predicate, U.mechanismStable))
    else:
        for obj in list(g.objects(subject, predicate)):
            g.remove((subject, predicate, obj))
    assert _violations(g, PROFILES[-1][0], APP.ContextApplicationReview)


def test_unresolved_transfer_is_permitted_without_the_bridge(novel):
    g = Graph()
    g += novel
    g.remove((U.bridgeWarrant, E.guardianWarrantEvidence, U.mechanismEvidence))
    g.set((U.applicabilityReview, APP.transferDisposition,
           Literal('unresolved', datatype=XSD.string)))
    g.set((U.applicabilityReview, APP.reviewOutcome,
           Literal('hold', datatype=XSD.string)))
    assert not _violations(g, PROFILES[-1][0], APP.ContextApplicationReview)
    assert (U.originalResult, RDF.type, E.Proposition) in g


def test_opt_in_constraints_do_not_regulate_unreviewed_ontology_instances(company):
    g = Graph()
    g += company
    # Incompletely described future governance scenarios are allowed as data.
    g.add((C.unknownArrangement, RDF.type, E.GovernanceArrangementSpecification))
    g.add((C.unknownArrangement, E.governanceContent, C.unknownClaim))
    assert _all_profiles_valid(g)
    assert (C.unknownArrangement, RDF.type, E.GovernanceArrangementSpecification) in g


def test_review_mutation_detects_missing_c2_grounding_and_wrong_c5_context(company):
    g = Graph()
    g += company
    # C2 intentionally requires a source for opt-in review, but does not
    # impose identity between the decision and allocation contexts.
    g.remove((C.fundingPlan, E.allocationSource, C.liquidResources))
    assert _violations(g, PROFILES[0][0], P2.ReadyForDecisionReview)
    g2 = Graph()
    g2 += company
    g2.set((C.arrangement, E.governanceContext, C.otherSetting))
    assert _violations(g2, PROFILES[2][0], P5.ReadyForGovernanceReview)


def test_rdfs_entailments_keep_plan_distinct_from_actual_transaction(company):
    g = Graph()
    for file in SCHEMAS:
        g += parse(file)
    g += company
    # Exercise RDFS domain/range and subclass entailment on a newly described
    # but initially untyped scenario. This is not a full OWL reasoner.
    g.add((C.untestedScenario, E.scenarioFinancing, C.untestedFunding))
    g.add((C.untestedGovernance, E.governanceDecision, C.untestedChoice))
    while True:
        old = len(g)
        for predicate, domain in list(g.subject_objects(RDFS.domain)):
            for subject in list(g.subjects(predicate, None)):
                g.add((subject, RDF.type, domain))
        for predicate, range_cls in list(g.subject_objects(RDFS.range)):
            for obj in list(g.objects(None, predicate)):
                if isinstance(obj, (URIRef, BNode)):
                    g.add((obj, RDF.type, range_cls))
        for cls, parent in list(g.subject_objects(RDFS.subClassOf)):
            for subject in list(g.subjects(RDF.type, cls)):
                g.add((subject, RDF.type, parent))
        if len(g) == old:
            break
    for triple in [
        (C.untestedScenario, RDF.type, E.ValuationScenarioSpecification),
        (C.untestedScenario, RDF.type, E.InformationContent),
        (C.untestedFunding, RDF.type, E.ResourceAllocationSpecification),
        (C.untestedChoice, RDF.type, E.DecisionSituation),
        (C.untestedGovernance, RDF.type, E.GovernanceArrangementSpecification),
    ]:
        assert triple in g
    for cls in (E.PaymentActivity, E.EconomicTransaction, E.RealisedOutcomeRecord,
                E.GameEquilibriumCandidate, E.LegalEnforceabilityAssessment):
        assert (C.untestedScenario, RDF.type, cls) not in g
        assert (C.untestedFunding, RDF.type, cls) not in g


def test_full_repository_declares_all_reused_e_terms_when_available(company, novel):
    """Runs in the real checkout; the additive ZIP can also run independently."""
    ontology_dir = ROOT / 'ontology'
    if not (ontology_dir / 'foundations/context.ttl').is_file():
        pytest.skip('Full canonical EFFO module checkout is not present in the ZIP smoke-test')
    # The full repository is authoritative about where a reusable term lives.
    # Avoid a fixed domain-class enumeration or a hard-coded set of source files.
    module_paths = sorted(ontology_dir.rglob('*.ttl'))
    assert len(module_paths) >= 5
    schema = Graph()
    for file in module_paths:
        schema += parse(file.relative_to(ROOT))
    classes = set(schema.subjects(RDF.type, OWL.Class))
    properties = set(schema.subjects(RDF.type, OWL.ObjectProperty))
    properties.update(schema.subjects(RDF.type, OWL.DatatypeProperty))
    for case in (company, novel):
        for obj in case.objects(None, RDF.type):
            if str(obj).startswith(str(E)):
                assert obj in classes or (obj, RDF.type, OWL.NamedIndividual) in schema, obj
        for pred in case.predicates():
            if str(pred).startswith(str(E)):
                assert pred in properties, pred


def combined_review_shapes():
    manifest = ROOT / 'docs/specifications/domains/corporate-finance-c6-review-profile.json'
    paths = json.loads(manifest.read_text())['shapes']
    assert set(paths) == {file for file, _ in PROFILES} | {
        'constraints/extensions/epistemology/epistemic-guardian.ttl'}
    shapes = Graph()
    for path in paths:
        shapes += parse(path)
    return shapes


def test_real_pyshacl_agrees_on_review_status_when_available(company, novel):
    if importlib.util.find_spec('pyshacl') is None:
        pytest.skip('pySHACL engine not installed locally; GitHub CI supplies it')
    from pyshacl import validate
    for data in (company, novel):
        shapes = combined_review_shapes()
        valid, _, report = validate(data_graph=data, shacl_graph=shapes,
                                    inference='none', advanced=True)
        assert valid, str(report)


@pytest.mark.parametrize('subject,period,expected', [
    (C.issuer, C.reportingPeriod, True), (C.bank, C.reportingPeriod, False),
    (C.issuer, C.priorPeriod, False), (C.bank, C.priorPeriod, False),
])
def test_accounting_join_selects_measurement_subject_and_period(company, subject, period, expected):
    g = Graph() + company
    g.add((C.otherStatement, E.accountingFinancialStatementSource, C.targetSource))
    g.add((C.otherStatement, E.accountingFinancialStatementPeriod, period))
    g.add((C.otherStatement, E.accountingFinancialStatementLine, C.otherLine))
    g.add((C.otherLine, E.accountingStatementLineMeasurement, C.otherMeasurement))
    g.add((C.otherMeasurement, E.measurementSubject, subject))
    statements = {row[6] for row in _company_join(g)}
    assert statements == ({C.statement, C.otherStatement} if expected else {C.statement})


@pytest.mark.parametrize('case', ['governance_incentive_without_decision', 'wrong_claim_context',
                                  'warrant_without_limitations'])
def test_c6_combined_guardian_profile_rejects_mismatches(company, case):
    from pyshacl import validate
    data = Graph() + company
    if case == 'governance_incentive_without_decision':
        data.remove((C.governanceReview, P5.reviewDecision, None))
        data.set((C.governanceReview, P5.reviewIncentive, C.unrelatedIncentive))
    elif case == 'wrong_claim_context':
        data.set((C.claimReview, P3.reviewContext, C.originalSetting))
    else:
        data.remove((C.targetWarrant, E.guardianWarrantLimitation, None))
    shapes = combined_review_shapes()
    assert not validate(data, shacl_graph=shapes, inference='none', advanced=True)[0]


def test_governance_incentive_can_be_reviewed_without_repeating_its_decision(company):
    from pyshacl import validate
    data = Graph() + company
    data.remove((C.governanceReview, P5.reviewDecision, None))
    assert validate(data, shacl_graph=combined_review_shapes(), inference='none', advanced=True)[0]
