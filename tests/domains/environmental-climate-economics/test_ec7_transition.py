from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-transition.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec7:test:')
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
        for term in g.subjects(RDF.type, k):
            assert g.value(term, RDFS.label) and g.value(term, RDFS.comment)
    for c in (E.EnvironmentalResponseAccount, E.EnvironmentalTransitionPathwayAccount):
        assert (c, OWL.disjointWith, E.Occurrence) in g


def test_unseen_pathway(ec_schema):
    g = ec_schema
    g.add((X.subseaCoolingPathway, E.environmentalPathwayResponse, X.thermalBuffer))
    g.add((X.subseaCoolingPathway, E.environmentalPathwayMechanism, X.novelDiffusion))
    g.add((X.thermalBuffer, E.environmentalResponseObjective, X.avoidHeatStress))
    closure(g)
    assert (X.subseaCoolingPathway, RDF.type, E.EnvironmentalTransitionPathwayAccount) in g
    assert (X.thermalBuffer, RDF.type, E.EnvironmentalResponseAccount) in g
    assert (X.thermalBuffer, RDF.type, E.InformationContent) in g
    assert (X.novelDiffusion, RDF.type, E.EconomicMechanismRecord) in g
    assert (X.avoidHeatStress, RDF.type, E.Proposition) in g
    assert (X.subseaCoolingPathway, RDF.type, E.Occurrence) not in g
    assert (X.novelDiffusion, RDF.type, E.CausalMechanismHypothesis) not in g


def test_overlapping_objectives_and_risk(ec_schema):
    g = ec_schema
    for objective in (X.reduceEmissions, X.reduceVulnerability, X.avoidDisplacement):
        g.add((X.measure, E.environmentalResponseObjective, objective))
    g.add((X.measure, E.environmentalResponseRisk, X.risk))
    g.add((X.risk, RDF.type, E.ClimateRiskSituationSpecification))
    closure(g)
    assert len(set(g.objects(X.measure, E.environmentalResponseObjective))) == 3
    assert (X.risk, RDF.type, E.RiskSituationSpecification) in g
    assert (X.measure, RDF.type, E.EnvironmentalPolicyInstrumentAccount) not in g
    assert (X.measure, RDF.type, E.EnvironmentalChange) not in g
    assert (X.reduceEmissions, RDF.type, E.AssertionRecord) not in g


def test_partial_and_competing_pathways(ec_schema):
    g = ec_schema
    g.add((X.partial, RDF.type, E.EnvironmentalTransitionPathwayAccount))
    g.add((X.a, E.environmentalPathwayResponse, X.shared))
    g.add((X.b, E.environmentalPathwayResponse, X.shared))
    closure(g)
    assert not list(g.objects(X.partial, E.environmentalPathwayResponse))
    assert (X.a, OWL.sameAs, X.b) not in g
    assert (X.a, OWL.differentFrom, X.b) not in g
    assert (X.shared, RDF.type, E.EconomicActivity) not in g


def test_no_duplicate_declarations():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path != MODULE:
            other = Graph().parse(path, format='turtle')
            assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)
