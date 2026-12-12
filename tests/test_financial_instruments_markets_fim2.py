"""FIM2: an optional, theory-neutral issuance bridge, not a KG or truth engine.

The RDFS fragment below implements domain/range/subclass types only; it is NOT
complete OWL 2 DL reasoning. SPARQL returns explicitly linked data; joins are
not empirical confirmation, legal ownership, performance or causal inference.
All financial and ecological examples are artificial.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fim1:finance:')
U = Namespace('urn:effo:fim1:unseen:')
M = Namespace('urn:effo:fim2:finance:')
V = Namespace('urn:effo:fim2:unseen:')
P = Namespace('urn:effo:fim2:review:')
X = Namespace('urn:effo:fim1:local:')
MODULE = Path('ontology/domains/financial-instruments-markets/instrument-issuance.ttl')
REVIEW = Path('constraints/domains/financial-instruments-markets/instrument-issuance-review.ttl')
CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim2-competencies.json')
FIM1_FINANCE = Path('tests/fixtures/domains/financial-instruments-markets/fim1_instruments_and_markets.ttl')
FIM1_UNSEEN = Path('tests/fixtures/domains/financial-instruments-markets/fim1_unseen_markets.ttl')
FIM2_FINANCE = Path('tests/fixtures/domains/financial-instruments-markets/fim2_issuance_ownership.ttl')
FIM2_UNSEEN = Path('tests/fixtures/domains/financial-instruments-markets/fim2_unseen_issuance.ttl')
FIM1_CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim1-competencies.json')

NEW_PROPERTIES = {
    E.issuanceInstrument, E.issuanceOriginator, E.issuanceTerms,
    E.issuancePosition, E.issuanceRight, E.issuanceMarket,
    E.issuanceContext, E.issuanceSource, E.issuanceProposition,
    E.issuanceModel, E.issuanceRelatedActivity,
}


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def combined(*paths: Path) -> Graph:
    g = Graph()
    for path in paths:
        g += load(path)
    return g


def copied(g: Graph) -> Graph:
    c = Graph()
    c += g
    return c


def query(g: Graph, sparql: str) -> set[tuple]:
    return {tuple(row) for row in g.query(sparql)}


@pytest.fixture(scope='module')
def finance():
    return combined(FIM1_FINANCE, FIM2_FINANCE)


@pytest.fixture(scope='module')
def unseen():
    return combined(FIM1_UNSEEN, FIM2_UNSEEN)


@pytest.fixture(scope='module')
def schema():
    paths = json.loads((ROOT / FIM1_CONTRACT).read_text(encoding='utf-8'))['ontology_modules_reused']
    return combined(*(Path(p) for p in paths), MODULE)


@pytest.fixture(scope='module')
def review():
    return load(REVIEW)


def rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Finite domain/range/subclass-only forward closure, no closed-world negation."""
    found = set(data.subject_objects(RDF.type))
    for subj, prop, obj in data:
        for domain in tbox.objects(prop, RDFS.domain):
            found.add((subj, domain))
        if isinstance(obj, (BNode, URIRef)):
            for range_ in tbox.objects(prop, RDFS.range):
                found.add((obj, range_))
    parents = {}
    for child, parent in tbox.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    agenda = list(found)
    while agenda:
        instance, cl = agenda.pop()
        for parent in parents.get(cl, ()):
            added = (instance, parent)
            if added not in found:
                found.add(added)
                agenda.append(added)
    return found


ISSUANCE_POSITIONS = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?issue ?position WHERE {
  ?issue e:issuanceInstrument ?instrument ; e:issuancePosition ?position ;
         e:issuanceContext ?context .
  ?position e:positionInstrument ?instrument ; e:positionContext ?context .
}'''

ISSUANCE_RIGHTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?issue ?position ?right ?holder WHERE {
  ?issue e:issuanceInstrument ?instrument ; e:issuancePosition ?position ;
         e:issuanceRight ?right ; e:issuanceContext ?context .
  ?position e:positionInstrument ?instrument ; e:positionBearer ?holder ;
            e:positionContext ?context .
  ?right e:rightHolder ?holder ; e:rightContext ?context .
}'''

ACTUAL_PRIMARY_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX x: <urn:effo:fim1:local:>
SELECT DISTINCT ?issue ?activity WHERE {
  ?issue e:issuanceInstrument ?instrument ; e:issuanceContext ?context ;
         e:issuanceRelatedActivity ?activity .
  ?activity a e:MarketTransaction ; x:tradedInstrument ?instrument ;
            e:activityContext ?context .
}'''

EVIDENCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?issue ?claim ?source WHERE {
  ?issue e:issuanceProposition ?claim ; e:issuanceSource ?source .
  ?record a e:AssertionRecord ; e:assertsContent ?claim ;
          e:hasProvenance ?provenance .
  ?provenance e:sourceVersion ?source .
  ?review a e:EvidenceAssessment ; e:assessmentTarget ?claim ;
          e:hasEvidence ?evidence .
  ?evidence e:evidenceSource ?source .
}'''


def test_contract_is_additive_reuse_first_and_source_qualified():
    d = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert d['stage'] == 'FIM2'
    assert d['workstream'] == 'financial-instruments-markets'
    assert d['baseline_commit'].startswith('1c580770')
    assert d['module'] == str(MODULE)
    assert d['optional_review'] == str(REVIEW)
    assert d['replaces_existing_files'] is False
    assert d['new_vocabulary']['classes'] == ['InstrumentIssuanceSpecification']
    assert {E[k] for k in d['new_vocabulary']['properties']} == NEW_PROPERTIES
    assert 'open-world' in d['policy'] and 'theory-neutral' in d['policy']
    assert len(d['competencies']) >= 12
    assert len({item['id'] for item in d['competencies']}) == len(d['competencies'])
    assert all(x['question'] and x['boundary'] for x in d['competencies'])
    assert {'legal_title', 'empirical_truth', 'secondary_resale_proceeds',
            'payment_or_settlement', 'complete_owl_reasoning'} <= set(d['not_established'])
    for value in [d['module'], d['optional_review'], *d['fixtures'], *d['reused_fixtures']]:
        p = Path(value)
        assert not p.is_absolute() and '..' not in p.parts and (ROOT / p).is_file(), value


def test_owl_module_import_is_correct_and_non_mandatory(schema):
    m = load(MODULE)
    ontology = URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/instrument-issuance')
    assert (ontology, RDF.type, OWL.Ontology) in m
    assert (ontology, OWL.imports, URIRef('https://w3id.org/effo/ontology/core/financial-instruments')) in m
    assert (E.InstrumentIssuanceSpecification, RDFS.subClassOf, E.InformationContent) in m
    assert (E.InstrumentIssuanceSpecification, RDFS.subClassOf, E.EconomicActivity) not in m
    for prop in NEW_PROPERTIES:
        assert (prop, RDF.type, OWL.ObjectProperty) in m
        assert (prop, RDFS.domain, E.InstrumentIssuanceSpecification) in m
    assert (E.FinancialPosition, RDF.type, OWL.Class) in schema


def test_only_one_class_and_no_prescriptive_owl_axioms():
    g = load(MODULE)
    declared = set(g.subjects(RDF.type, OWL.Class))
    assert declared == {E.InstrumentIssuanceSpecification}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == NEW_PROPERTIES
    for predicate in (OWL.disjointWith, OWL.equivalentClass, OWL.propertyChainAxiom,
                      OWL.hasKey, OWL.sameAs, OWL.allValuesFrom, OWL.someValuesFrom,
                      OWL.cardinality, OWL.minCardinality, OWL.maxCardinality):
        assert not list(g.triples((None, predicate, None))), predicate
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))
    assert not list(g.subjects(RDF.type, OWL.Restriction))


@pytest.mark.parametrize('prop,expected', [
    (E.issuanceInstrument, E.FinancialInstrument),
    (E.issuanceOriginator, E.Entity),
    (E.issuanceTerms, E.InstrumentTerms),
    (E.issuancePosition, E.FinancialPosition),
    (E.issuanceRight, E.EconomicRight),
    (E.issuanceMarket, E.Market),
    (E.issuanceContext, E.Context),
    (E.issuanceSource, E.SourceVersion),
    (E.issuanceProposition, E.Proposition),
    (E.issuanceModel, E.ModelSpecification),
    (E.issuanceRelatedActivity, E.EconomicActivity),
], ids=lambda x: str(x).split('/')[-1])
def test_declared_property_range_is_reusable(prop, expected):
    g = load(MODULE)
    assert (prop, RDFS.range, expected) in g


@pytest.mark.parametrize('path', [FIM2_FINANCE, FIM2_UNSEEN], ids=['finance', 'unseen'])
def test_examples_are_instance_graphs_not_schema(path):
    g = load(path)
    assert len(g) >= 15
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
        assert not list(g.subjects(RDF.type, kind))
    for rel in (OWL.equivalentClass, OWL.sameAs, OWL.disjointWith):
        assert not list(g.triples((None, rel, None)))


def test_every_canonical_term_in_fim2_fixtures_is_declared(schema):
    all_terms = {v for t in schema for v in t if isinstance(v, URIRef) and str(v).startswith(str(E))}
    for path in (FIM2_FINANCE, FIM2_UNSEEN):
        used = {v for t in load(path) for v in t if isinstance(v, URIRef) and str(v).startswith(str(E))}
        assert not (used - all_terms), (path, used - all_terms)


def test_finance_issues_join_positions_by_identity_and_context(finance):
    assert query(finance, ISSUANCE_POSITIONS) == {
        (M.issueBond, F.issuerBondLiability),
        (M.issueBond, F.subscriberBondAsset),
        (M.proposedEquityIssuance, F.sharePosition),
    }


def test_rights_join_respects_holder_context_and_instrument(finance):
    assert query(finance, ISSUANCE_RIGHTS) == {
        (M.issueBond, F.subscriberBondAsset, F.bondClaim, F.subscriber),
        (M.proposedEquityIssuance, F.sharePosition, F.shareholderRight, F.subscriber),
    }
    assert F.issuerBondLiability not in {x[1] for x in query(finance, ISSUANCE_RIGHTS)}


def test_bond_issuance_and_secondary_resale_remain_distinct(finance):
    assert query(finance, ACTUAL_PRIMARY_JOIN) == {(M.issueBond, F.primaryTransaction)}
    assert (M.issueBond, E.issuanceRelatedActivity, F.secondaryTransaction) not in finance
    assert (F.secondaryTransaction, E.activityParticipant, F.issuer) not in finance
    assert not list(finance.subjects(RDF.type, E.PaymentActivity))
    assert not list(finance.subjects(RDF.type, E.SettlementActivity))


def test_planned_equity_issue_is_not_an_actual_trade(finance):
    assert (M.proposedEquityIssuance, RDF.type, E.InstrumentIssuanceSpecification) in finance
    assert not list(finance.objects(M.proposedEquityIssuance, E.issuanceRelatedActivity))
    assert not list(finance.objects(M.proposedEquityIssuance, E.issuanceMarket))
    assert (F.shareholderRight, RDF.type, E.OwnershipRight) in finance
    assert (F.share, RDF.type, E.EquityInstrument) in finance
    assert F.share != F.shareholderRight != F.sharePosition != F.issuer


def test_matching_issuer_source_supports_documentary_join_not_truth(finance):
    assert query(finance, EVIDENCE_JOIN) == {
        (M.issueBond, M.bondIssuanceClaim, F.issuerReport)
    }
    assert (M.bondIssuanceAssessment, E.assessmentConclusion, E.Inconclusive) in finance
    assert (M.bondIssuanceClaim, RDF.type, E.Proposition) in finance
    assert (M.bondIssuanceClaim, RDF.type, E.EconomicActivity) not in finance


def test_context_mutation_removes_only_corresponding_position_join(finance):
    g = copied(finance)
    g.remove((M.issueBond, E.issuanceContext, F.primaryContext))
    g.add((M.issueBond, E.issuanceContext, F.secondaryContext))
    assert (M.issueBond, F.issuerBondLiability) not in query(g, ISSUANCE_POSITIONS)
    assert (M.issueBond, F.subscriberBondAsset) not in query(g, ISSUANCE_POSITIONS)
    assert (M.proposedEquityIssuance, F.sharePosition) in query(g, ISSUANCE_POSITIONS)
    assert (M.issueBond, RDF.type, E.InstrumentIssuanceSpecification) in g
    assert (M.issueBond, M.bondIssuanceClaim, F.issuerReport) in query(g, EVIDENCE_JOIN)


def test_source_mutation_removes_its_own_evidence_join_only(finance):
    g = copied(finance)
    g.remove((M.issueBond, E.issuanceSource, F.issuerReport))
    g.add((M.issueBond, E.issuanceSource, F.pricingStudy))
    assert not query(g, EVIDENCE_JOIN)
    assert (M.issueBond, F.issuerBondLiability) in query(g, ISSUANCE_POSITIONS)
    assert (M.issueBond, RDF.type, E.InstrumentIssuanceSpecification) in g


def test_mutating_right_holder_does_not_delete_instrument_or_position(finance):
    g = copied(finance)
    g.remove((F.shareholderRight, E.rightHolder, F.subscriber))
    g.add((F.shareholderRight, E.rightHolder, F.dealer))
    assert (M.proposedEquityIssuance, F.sharePosition, F.shareholderRight, F.subscriber) not in query(g, ISSUANCE_RIGHTS)
    assert (M.issueBond, F.subscriberBondAsset, F.bondClaim, F.subscriber) in query(g, ISSUANCE_RIGHTS)
    assert (F.share, RDF.type, E.EquityInstrument) in g


def test_competing_report_not_collapsed_into_certain_issuance(finance):
    assert (M.competingBondAccount, E.issuanceSource, F.pricingStudy) in finance
    assert (M.competingBondAccount, E.issuanceProposition, M.alternativeInterpretation) in finance
    assert M.alternativeInterpretation != M.bondIssuanceClaim
    assert not list(finance.objects(M.competingBondAccount, E.issuanceRelatedActivity))


def test_unseen_instrument_without_debt_equity_derivative_taxonomy(schema, unseen):
    inferred = rdfs_types(schema, unseen)
    assert (V.futureHybridIssue, E.InstrumentIssuanceSpecification) in inferred
    assert (V.futureHybridIssue, E.InformationContent) in inferred
    assert (V.hybridCertificate, E.FinancialInstrument) in inferred
    for typ in (E.DebtInstrument, E.EquityInstrument, E.DerivativeInstrument):
        assert (V.hybridCertificate, typ) not in inferred
    assert (U.wetland, E.FinancialInstrument) not in inferred
    assert (V.futureHybridIssue, E.EconomicActivity) not in inferred


def test_unseen_community_certificate_reuses_composition_and_actual_trade(unseen):
    assert (V.certificateIssue, U.holding) in query(unseen, ISSUANCE_POSITIONS)
    assert (V.certificateIssue, U.exchange) in query(unseen, ACTUAL_PRIMARY_JOIN)
    assert (V.futureHybridIssue, U.exchange) not in query(unseen, ACTUAL_PRIMARY_JOIN)
    assert (U.exchange, RDF.type, E.MarketTransaction) in unseen


def test_unseen_source_qualified_disagreements_remain_separate(unseen):
    assert (V.certificateIssue, U.favourableClaim, U.reportOne) in query(unseen, EVIDENCE_JOIN)
    assert (V.futureHybridIssue, E.issuanceProposition, U.competingClaim) in unseen
    assert (U.competingClaim, RDF.type, E.Proposition) in unseen
    assert (U.favourableClaim, RDF.type, E.Proposition) in unseen
    assert U.favourableClaim != U.competingClaim


def test_added_external_novel_names_and_unrelated_facts_do_not_change_results(schema, unseen):
    orig = rdfs_types(schema, unseen)
    expected = query(unseen, ISSUANCE_POSITIONS)
    g = copied(unseen)
    newcomer = URIRef('urn:otherdiscipline:unfamiliar:lifecycle:entry-982')
    newinstrument = URIRef('urn:otherdiscipline:unfamiliar:token-163')
    g.add((newcomer, E.issuanceInstrument, newinstrument))
    g.add((newcomer, E.issuanceOriginator, URIRef('urn:otherdiscipline:unfamiliar:actor')))
    g.add((URIRef('urn:otherdiscipline:climate:research'), URIRef('urn:otherdiscipline:method'), URIRef('urn:otherdiscipline:experiment')))
    after = rdfs_types(schema, g)
    assert orig <= after
    assert (newcomer, E.InstrumentIssuanceSpecification) in after
    assert (newinstrument, E.FinancialInstrument) in after
    assert query(g, ISSUANCE_POSITIONS) == expected


def test_schema_rdfs_infers_types_but_not_empirical_outcomes(schema, finance):
    facts = rdfs_types(schema, finance)
    assert (M.issueBond, E.InformationContent) in facts
    assert (M.issueBond, E.InstrumentIssuanceSpecification) in facts
    assert (F.bond, E.FinancialInstrument) in facts
    assert (F.primaryTransaction, E.EconomicActivity) in facts
    assert (M.bondIssuanceClaim, E.Proposition) in facts
    assert (M.issueBond, E.MarketTransaction) not in facts
    assert (M.issueBond, E.PaymentActivity) not in facts
    assert (M.issueBond, E.SettlementActivity) not in facts


def test_shacl_review_is_separate_opt_in_not_owl_assertion(review):
    assert (P.IssuanceReviewShape, RDF.type, SH.NodeShape) in review
    assert (P.IssuanceReviewShape, SH.targetClass, P.ReadyForIssuanceReview) in review
    assert not list(review.subjects(RDF.type, OWL.Ontology))
    for select in review.objects(None, SH.select):
        assert 'VALUES' not in str(select)
        assert '$this' in str(select)
        # Check query syntax with rdflib without requiring pySHACL locally.
        Graph().query(str(select).replace('$this', '?this'))


def validate_review(data: Graph):
    # CI installs pySHACL through requirements-dev; no skip is permitted in strict CI.
    from pyshacl import validate
    return validate(data_graph=data, shacl_graph=load(REVIEW),
                    inference='none', advanced=False, abort_on_first=False)


def test_pyshacl_optional_issuance_review_accepts_complete_finance(finance):
    conforms, _, report = validate_review(finance)
    assert conforms, report


def test_pyshacl_optional_review_detects_source_mismatch(finance):
    g = copied(finance)
    g.set((M.reviewIssue, P.source, F.pricingStudy))
    conforms, _, report = validate_review(g)
    assert not conforms and 'source/context' in report


def test_pyshacl_optional_review_detects_instrument_mismatch(finance):
    g = copied(finance)
    g.set((M.reviewIssue, P.instrument, F.share))
    conforms, _, report = validate_review(g)
    assert not conforms and 'instrument' in report


def test_pyshacl_optional_review_does_not_reject_unreviewed_incompleteness(unseen):
    g = copied(unseen)
    g.remove((V.certificateReview, RDF.type, P.ReadyForIssuanceReview))
    assert (V.futureHybridIssue, E.issuanceInstrument, V.hybridCertificate) in g
    conforms, _, report = validate_review(g)
    assert conforms, report


def review_query_violations(data: Graph, shapes: Graph) -> set[tuple]:
    """Test raw SPARQL clauses independently of the unavailable local pySHACL engine."""
    out = set()
    for sparql in shapes.objects(None, SH.select):
        out.update(query(data, str(sparql).replace('$this', '?this')))
    return out


def test_review_sparql_does_not_flag_matching_financial_issuance(finance, review):
    assert review_query_violations(finance, review) == set()


@pytest.mark.parametrize('pred,replacement', [
    (P.context, F.secondaryContext),
    (P.source, F.pricingStudy),
    (P.instrument, F.share),
], ids=['context', 'source', 'instrument'])
def test_review_sparql_reports_explicitly_misaligned_selected_fields(finance, review, pred, replacement):
    g = copied(finance)
    g.set((M.reviewIssue, pred, replacement))
    assert (M.reviewIssue,) in review_query_violations(g, review)
    assert (M.issueBond, RDF.type, E.InstrumentIssuanceSpecification) in g
