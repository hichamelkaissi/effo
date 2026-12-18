from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/environmental-climate-economics/environmental-climate-economics-foundations.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec1:test:')


def closure(g):
    # Bounded RDFS entailment for the explicit subclass/domain/range contract.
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


def module():
    return Graph().parse(MODULE, format='turtle')


def test_declarations():
    g = module()
    for kind in (OWL.Class, OWL.ObjectProperty):
        for term in g.subjects(RDF.type, kind):
            assert g.value(term, RDFS.label) and g.value(term, RDFS.comment)


def test_unseen_dependency_and_pressure(ec_schema):
    g = ec_schema
    g.add((X.orbitalFarm, RDF.type, E.EnvironmentalDependencyAccount))
    g.add((X.orbitalFarm, E.environmentalReferent, X.syntheticWetland))
    g.add((X.thermalDischarge, RDF.type, E.EnvironmentalPressureAccount))
    g.add((X.thermalDischarge, E.environmentalInteractionProposition, X.hypothesis))
    closure(g)
    for a in (X.orbitalFarm, X.thermalDischarge):
        assert (a, RDF.type, E.EnvironmentEconomyInteractionAccount) in g
        assert (a, RDF.type, E.InformationContent) in g
        assert (a, RDF.type, E.EnvironmentalChange) not in g
    assert (X.syntheticWetland, RDF.type, E.Entity) in g
    assert (X.syntheticWetland, RDF.type, E.NaturalResource) not in g
    assert (X.hypothesis, RDF.type, E.Proposition) in g
    assert (X.hypothesis, RDF.type, E.AssertionRecord) not in g


def test_actual_contribution_distinct_from_claim(ec_schema):
    g = ec_schema
    g.add((X.contribution, E.ecosystemContributionSystem, X.novelSystem))
    closure(g)
    assert (X.contribution, RDF.type, E.Occurrence) in g
    assert (X.novelSystem, RDF.type, E.PersistentEntity) in g
    assert (X.novelSystem, RDF.type, E.EconomicResource) not in g
    assert (X.contribution, RDF.type, E.EnvironmentEconomyInteractionAccount) not in g


def test_open_world_and_multiple_roles(ec_schema):
    g = ec_schema
    g.add((X.account, RDF.type, E.EnvironmentalDependencyAccount))
    g.add((X.account, RDF.type, E.EnvironmentalPressureAccount))
    closure(g)
    assert (X.account, RDF.type, E.EnvironmentEconomyInteractionAccount) in g
    assert not list(g.objects(X.account, E.environmentalInteractionSource))
    assert (E.EnvironmentalDependencyAccount, OWL.disjointWith, E.EnvironmentalPressureAccount) not in g


def test_no_duplicate_declarations_in_repository():
    g = module()
    kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)
    terms = {s for kind in kinds for s in g.subjects(RDF.type, kind)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path == MODULE:
            continue
        other = Graph().parse(path, format='turtle')
        assert not (terms & {s for kind in kinds for s in other.subjects(RDF.type, kind)}), str(path)
