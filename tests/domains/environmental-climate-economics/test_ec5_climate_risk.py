from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-climate-risk.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec5:test:')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)


def closure(g):
    while True:
        new = set()
        for s, p, o in list(g):
            if p == RDF.type:
                new.update((s, RDF.type, c) for c in g.objects(o, RDFS.subClassOf))
            new.update((s, RDF.type, c) for c in g.objects(p, RDFS.domain))
            if isinstance(o, URIRef):
                new.update((o, RDF.type, c) for c in g.objects(p, RDFS.range))
        new.difference_update(g)
        if not new:
            return g
        for triple in new:
            g.add(triple)


def test_declarations():
    g = Graph().parse(MODULE, format='turtle')
    for k in KINDS:
        for t in g.subjects(RDF.type, k):
            assert g.value(t, RDFS.label) and g.value(t, RDFS.comment)
    assert (E.ClimateRiskSituationSpecification, OWL.disjointWith, E.Occurrence) in g


def test_unseen_compound_risk(ec_schema):
    g = ec_schema
    g.add((X.risk, E.climateExposureReferent, X.underseaDataNetwork))
    g.add((X.risk, E.climateRiskImpactAccount, X.possibleServiceInterruption))
    g.add((X.risk, E.climateTransmissionMechanism, X.candidateLiquidityChannel))
    g.add((X.risk, E.environmentalInteractionProposition, X.compoundClaim))
    closure(g)
    for c in (E.ClimateRiskSituationSpecification, E.RiskSituationSpecification, E.EnvironmentEconomyInteractionAccount, E.InformationContent):
        assert (X.risk, RDF.type, c) in g
    assert (X.possibleServiceInterruption, RDF.type, E.ClimateImpactAccount) in g
    assert (X.candidateLiquidityChannel, RDF.type, E.EconomicMechanismRecord) in g
    assert (X.candidateLiquidityChannel, RDF.type, E.CausalMechanismHypothesis) not in g
    assert (X.risk, RDF.type, E.Occurrence) not in g
    assert (X.possibleServiceInterruption, RDF.type, E.EnvironmentalChange) not in g
    assert (X.underseaDataNetwork, RDF.type, E.EconomicAgent) not in g


def test_vulnerability_without_realised_harm(ec_schema):
    g = ec_schema
    g.add((X.risk, E.climateVulnerabilityClaim, X.susceptibility))
    closure(g)
    assert (X.susceptibility, RDF.type, E.Proposition) in g
    assert (X.susceptibility, RDF.type, E.AssertionRecord) not in g
    assert not list(g.objects(X.risk, E.climateRiskImpactAccount))
    assert not list(g.objects(X.risk, E.riskScenario))


def test_generic_risk_not_climate_and_partial_account(ec_schema):
    g = ec_schema
    g.add((X.generic, RDF.type, E.RiskSituationSpecification))
    g.add((X.partial, RDF.type, E.ClimateRiskSituationSpecification))
    closure(g)
    assert (X.generic, RDF.type, E.ClimateRiskSituationSpecification) not in g
    assert not list(g.objects(X.partial, E.climateExposureReferent))
    assert not list(g.objects(X.partial, E.climateVulnerabilityClaim))


def test_no_duplicate_declarations():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path != MODULE:
            other = Graph().parse(path, format='turtle')
            assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)
