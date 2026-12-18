"""Check the actual step-2 consolidation against the preceding release.

Finite RDFS consequences over all six retired aliases are compared in the
retained vocabulary, not just the existence of a new declaration.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
from scripts.ief1_competency import closure

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
D = Namespace("urn:effo:consolidation:step2:")
PREFIX = "ontology/domains/international-economics-finance/"
ARCHIVE = "docs/validation/archive/ontology-consolidation-step2/"
CASES = [
    ("trade-production-networks", "iefProductionComparisonItem", "iefComparisonItem", "TradeProductionComparison"),
    ("external-accounts-positions-valuation", "ief3SnapshotReferenceInstant", "iefPositionReferenceTime", "ExternalPositionSnapshotDescription"),
    ("exchange-rates-parity-arbitrage", "ief4AssessmentAssumption", "iefMechanismPremise", "InterestParityAssessment"),
    ("exchange-rates-parity-arbitrage", "ief4AssessmentModel", "iefModel", "InterestParityAssessment"),
    ("international-financial-markets-exposures", "ief5AssessmentPremise", "iefMechanismPremise", "CurrencyMismatchAssessmentDescription"),
    ("international-financial-markets-exposures", "ief5AssessmentResult", "iefMechanismConclusion", "CurrencyMismatchAssessmentDescription"),
]


@pytest.mark.parametrize("module,retired,canonical,kind", CASES)
def test_retired_alias_preserves_common_vocabulary_consequences(module, retired, canonical, kind):
    old, new = Graph(), Graph()
    for file in sorted((ROOT / PREFIX).glob("*.ttl")):
        path = file.relative_to(ROOT).as_posix()
        historical = ROOT / (ARCHIVE + path + ".txt")
        old.parse(historical if historical.is_file() else file, format="turtle")
        new.parse(file, format="turtle")
    alias, parent = E[retired], E[canonical]
    assert set(old.objects(alias, RDFS.subPropertyOf)) == {parent}
    assert not any(new.triples((alias, None, None)))
    assert (parent, RDF.type, OWL.ObjectProperty) in new
    before, after = Graph(), Graph()
    for g, p in ((before, alias), (after, parent)):
        g.add((D.record, RDF.type, E[kind]))
        g.add((D.record, p, D.value))
    retired_set = {E[case[1]] for case in CASES}
    expected = {t for t in closure(old, before) if not retired_set.intersection(t)}
    assert (D.record, parent, D.value) in expected
    assert set(closure(new, after)) == expected
    assert (D.record, E.applicationPremise, D.value) not in expected
    assert (D.record, E.assertsContent, D.value) not in expected
    assert (D.record, RDF.type, E.ScientificResult) not in expected


def test_direction_and_epistemic_roles_still_distinct():
    schema = Graph().parse(ROOT / PREFIX / "international-relations-foundations.ttl", format="turtle")
    data = Graph()
    data.add((D.mechanism, E.iefMechanismPremise, D.premise))
    data.add((D.flow, E.iefFlowOrigin, D.origin))
    data.add((D.relation, E.iefReferenceArea, D.area))
    result = closure(schema, data)
    assert (D.mechanism, E.iefRelatedProposition, D.premise) in result
    assert (D.flow, E.iefFlowParticipant, D.origin) in result
    assert (D.relation, E.iefAreaInScope, D.area) in result
    assert (D.mechanism, E.iefMechanismConclusion, D.premise) not in result
    assert (D.flow, E.iefFlowDestination, D.origin) not in result
    assert (D.relation, E.iefCounterpartArea, D.area) not in result
