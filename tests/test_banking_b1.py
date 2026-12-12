"""B1 banking: reuse-first competencies over two synthetic instance graphs.

This tests explicit RDF/SPARQL joins and a sound, stated subset of RDFS
(class hierarchy plus domain/range), not arbitrary OWL 2 DL entailment,
banking-regulatory compliance, the truth of scientific claims, or automatic
extraction from papers. Existing HermiT/OWL CI remains independently responsible
for its specified import-closure reasoning checks.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
B = Namespace('urn:effo:banking:b1:bank:')
U = Namespace('urn:effo:banking:b1:unseen:')
FIXTURES = Path('tests/fixtures/domains/banking')
MANIFEST = Path('docs/specifications/domains/banking-b1-competencies.json')
SCHEMA_PATHS = [
    'ontology/foundations/entity.ttl',
    'ontology/foundations/relation.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/foundations/context.ttl',
    'ontology/core/agents.ttl',
    'ontology/core/resources.ttl',
    'ontology/core/rights-obligations.ttl',
    'ontology/core/value-money.ttl',
    'ontology/core/activities.ttl',
    'ontology/core/financial-instruments.ttl',
    'ontology/core/measurement.ttl',
    'ontology/core/decisions.ttl',
]


def load(relative: str | Path) -> Graph:
    return Graph().parse(ROOT / relative, format='turtle')


@pytest.fixture(scope='module')
def banking():
    return load(FIXTURES / 'b1_intermediation.ttl')


@pytest.fixture(scope='module')
def unfamiliar():
    return load(FIXTURES / 'b1_unseen_intermediary.ttl')


@pytest.fixture(scope='module')
def schema():
    """Mandatory integration with the real EFFO foundations and core.

    No skip or substitute vocabulary: the strict CI must detect missing modules.
    """
    g = Graph()
    for path in SCHEMA_PATHS:
        g.parse(ROOT / path, format='turtle')
    return g


def rdfs_type_consequences(schema: Graph, instance: Graph) -> set[tuple]:
    """Compute sound RDFS subClassOf and property domain/range type consequences.

    Deliberately bounded, not an OWL reasoner or a claim to implement full RDFS.
    The schema itself supplies ALL rules; no finance-specific rules are coded.
    """
    types = set(instance.subject_objects(RDF.type))
    for subject, predicate, obj in instance:
        for clazz in schema.objects(predicate, RDFS.domain):
            types.add((subject, clazz))
        if isinstance(obj, (URIRef, BNode)):
            for clazz in schema.objects(predicate, RDFS.range):
                types.add((obj, clazz))

    parents = {}
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    agenda = list(types)
    while agenda:
        subject, clazz = agenda.pop()
        for parent in parents.get(clazz, ()):
            pair = (subject, parent)
            if pair not in types:
                types.add(pair)
                agenda.append(pair)
    return types


def agent_position_rows(data: Graph):
    query = '''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?org ?position ?instrument ?ctx WHERE {
      ?role e:roleBearer ?org ; e:roleType e:IntermediaryRole ;
            e:assignmentContext ?ctx .
      ?position e:positionBearer ?org ; e:positionInstrument ?instrument ;
                e:positionContext ?ctx .
    }'''
    return set(map(tuple, data.query(query)))


def attributed_claim_rows(data: Graph):
    query = '''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?claim ?source ?setting WHERE {
      ?record e:assertsContent ?claim ;
              e:hasProvenance/e:sourceVersion ?source .
      ?claim e:hasApplicability ?setting .
    }'''
    return set(map(tuple, data.query(query)))


def test_b1_machine_contract_names_only_existing_instance_graphs():
    document = json.loads((ROOT / MANIFEST).read_text(encoding='utf-8'))
    assert document['stage'] == 'B1'
    assert document['domain'] == 'banking'
    assert document['policy'] == 'reuse-before-minting'
    assert document['canonical_owl_changes'] == 0
    assert document['new_vocabulary'] == []
    cases = document['competencies']
    identifiers = [case['id'] for case in cases]
    assert len(identifiers) >= 8 and len(identifiers) == len(set(identifiers))
    assert all(case['question'] and case['expected_boundary'] for case in cases)
    assert set(document['inputs']) == {
        str(FIXTURES / 'b1_intermediation.ttl'),
        str(FIXTURES / 'b1_unseen_intermediary.ttl'),
    }
    for filename in document['inputs']:
        assert not Path(filename).is_absolute()
        assert '..' not in Path(filename).parts
        assert (ROOT / filename).is_file()


@pytest.mark.parametrize('file', ['b1_intermediation.ttl', 'b1_unseen_intermediary.ttl'])
def test_examples_are_instance_data_not_axioms(file):
    data = load(FIXTURES / file)
    assert len(data) > 25
    assert not list(data.subjects(RDF.type, OWL.Ontology))
    # External teams may introduce local classes in later unfamiliar fixtures.
    # Only EFFO's authoritative TBox must remain untouched by instance data.
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not any(str(x).startswith(str(E)) for x in data.subjects(RDF.type, kind))
    assert not list(data.triples((None, OWL.sameAs, None)))


def test_intermediary_role_is_contextual_not_institutional_identity(banking, unfamiliar):
    assert (B.intermediaryAssignment, E.roleBearer, B.mutual) in banking
    assert (B.intermediaryAssignment, E.roleType, E.IntermediaryRole) in banking
    assert (B.intermediaryAssignment, E.assignmentContext, B.operatingContext) in banking
    assert (U.roleAssignment, E.roleBearer, U.waterTrust) in unfamiliar
    assert (U.roleAssignment, E.roleType, E.IntermediaryRole) in unfamiliar
    assert (U.roleAssignment, E.assignmentContext, U.drySeason) in unfamiliar


def test_bank_positions_and_contracts_preserve_bearer_and_instrument(banking):
    assert (B.depositLiability, E.positionBearer, B.mutual) in banking
    assert (B.householdDepositAsset, E.positionBearer, B.household) in banking
    assert (B.depositLiability, E.positionInstrument, B.customerDeposit) in banking
    assert (B.householdDepositAsset, E.positionInstrument, B.customerDeposit) in banking
    assert (B.depositClaim, E.claimCounterparty, B.mutual) in banking
    assert (B.depositObligation, E.obligor, B.mutual) in banking
    assert (B.bankLoanAsset, E.positionBearer, B.mutual) in banking
    assert (B.borrowerLoanLiability, E.positionBearer, B.enterprise) in banking
    assert (B.loanObligation, E.obligor, B.enterprise) in banking
    assert B.depositLiability != B.customerDeposit
    assert B.bankLoanAsset != B.customerLoan


def test_genuine_bounded_rdfs_type_entailments_from_live_schema(schema, banking, unfamiliar):
    known = rdfs_type_consequences(schema, banking)
    novel = rdfs_type_consequences(schema, unfamiliar)
    for fact in [
        (B.mutual, E.EconomicAgent),
        (B.customerDeposit, E.DebtInstrument),
        (B.customerDeposit, E.FinancialInstrument),
        (B.customerLoan, E.FinancialInstrument),
        (B.depositLiability, E.FinancialPosition),
        (B.householdDepositAsset, E.FinancialPosition),
        (B.intermediaryAssignment, E.RoleAssignment),
        (B.promisedWithdrawal, E.ContractualCashFlow),
        (B.reportedDepositStock, E.EconomicMeasurementRecord),
        (B.estimatedLoss, E.InformationContent),
    ]:
        assert fact in known, fact
    for fact in [
        (U.waterTrust, E.EconomicAgent),
        (U.roleAssignment, E.RoleAssignment),
        (U.conditionalCover, E.FinancialInstrument),
        (U.memberPosition, E.FinancialPosition),
        (U.targetClaim, E.InformationContent),
    ]:
        assert fact in novel, fact
    for excluded in (E.DepositInstrument, E.LoanInstrument, E.DebtInstrument,
                     E.PaymentActivity, E.SettlementActivity, E.RealisedOutcomeRecord):
        assert (U.conditionalCover, excluded) not in novel
    for excluded in (E.PaymentActivity, E.SettlementActivity, E.FinancialLossEvent):
        assert (B.promisedWithdrawal, excluded) not in known


def test_funding_alternatives_and_scheduled_cash_flow_are_not_payments(banking):
    assert set(banking.objects(B.fundingDecision, E.feasibleAlternative)) == {
        B.reserveOption, B.marketFundingOption, B.otherOption,
    }
    assert (B.promisedWithdrawal, RDF.type, E.ContingentCashFlow) in banking
    assert (B.proposedReallocation, RDF.type, E.ActivityPlan) in banking
    for actual in (E.PaymentActivity, E.SettlementActivity, E.EconomicTransaction):
        assert not list(banking.subjects(RDF.type, actual))


def test_risk_estimate_exposure_realised_loss_and_stock_measurement_are_distinct(banking):
    assert (B.estimatedLoss, E.potentialLossExposure, B.liquidityExposure) in banking
    assert (B.liquidityExposure, E.exposurePosition, B.depositLiability) in banking
    assert (B.reportedDepositStock, E.measurementSubject, B.depositLiability) in banking
    assert B.reportedDepositStock != B.depositLiability
    assert not list(banking.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(banking.subjects(RDF.type, E.RealisedLossRecord))


def test_provenance_keeps_competing_bank_claims_separate(banking):
    assert attributed_claim_rows(banking) == {
        (B.riskClaim, B.researchReport, B.researchContext),
        (B.alternativeRiskClaim, B.alternativeReport, B.futureContext),
    }
    assert (B.assessment, E.assessmentConclusion, E.Inconclusive) in banking
    assert (B.assessment, E.hasEvidence, B.reportEvidence) in banking
    assert (B.riskClaim, OWL.sameAs, B.alternativeRiskClaim) not in banking
    g = Graph() + banking
    g.remove((B.sourceTrail, E.sourceVersion, B.researchReport))
    assert attributed_claim_rows(g) == {
        (B.alternativeRiskClaim, B.alternativeReport, B.futureContext)
    }
    assert (B.reportedArgument, E.assertsContent, B.riskClaim) in g


def test_same_general_query_composes_banking_and_unseen_case(banking, unfamiliar):
    assert agent_position_rows(banking) == {
        (B.mutual, B.depositLiability, B.customerDeposit, B.operatingContext),
        (B.mutual, B.bankLoanAsset, B.customerLoan, B.operatingContext),
    }
    assert agent_position_rows(unfamiliar) == {
        (U.waterTrust, U.trustPosition, U.conditionalCover, U.drySeason),
    }
    assert attributed_claim_rows(unfamiliar) == {
        (U.preliminaryClaim, U.studySource, U.researchSetting),
    }


def test_join_respects_context_mutation_without_dropping_original_position(banking):
    modified = Graph() + banking
    modified.set((B.depositLiability, E.positionContext, B.futureContext))
    assert agent_position_rows(modified) == {
        (B.mutual, B.bankLoanAsset, B.customerLoan, B.operatingContext),
    }
    assert (B.depositLiability, RDF.type, E.FinancialLiabilityPosition) in modified
    assert (B.depositLiability, E.positionInstrument, B.customerDeposit) in modified


def test_unseen_case_does_not_assume_bank_licence_or_standard_instrument(unfamiliar):
    assert (U.conditionalCover, RDF.type, E.FinancialInstrument) in unfamiliar
    assert (U.conditionalCover, RDF.type, E.DepositInstrument) not in unfamiliar
    assert (U.conditionalCover, RDF.type, E.LoanInstrument) not in unfamiliar
    assert (U.waterTrust, RDF.type, E.Firm) not in unfamiliar
    assert (U.publishedAssertion, E.assertsContent, U.preliminaryClaim) in unfamiliar
    assert (U.publishedAssertion, E.assertsContent, U.targetClaim) not in unfamiliar
    assert (U.targetAssessment, E.assessmentConclusion, E.Inconclusive) in unfamiliar


def test_reused_effo_terms_are_actually_declared_in_canonical_modules(schema, banking, unfamiliar):
    classes = set(schema.subjects(RDF.type, OWL.Class))
    properties = set(schema.subjects(RDF.type, OWL.ObjectProperty))
    properties.update(schema.subjects(RDF.type, OWL.DatatypeProperty))
    named = set(schema.subjects(RDF.type, OWL.NamedIndividual))
    for data in (banking, unfamiliar):
        for _, p, obj in data:
            if str(p).startswith(str(E)):
                assert p in properties, ('Missing EFFO property', p)
            if p == RDF.type and str(obj).startswith(str(E)):
                assert obj in classes or obj in named, ('Missing EFFO type', obj)
            if str(obj).startswith(str(E)) and p != RDF.type:
                # EFFO controlled values such as IntermediaryRole and Inconclusive
                # are declared individuals; other EFFO objects can be classes.
                assert obj in named or obj in classes or obj in properties, ('Missing EFFO term', obj)
