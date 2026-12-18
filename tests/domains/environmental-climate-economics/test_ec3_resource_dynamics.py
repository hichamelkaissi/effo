from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-resource-dynamics.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec3:test:')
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


def test_unseen_subsurface_brine_harvest(ec_schema):
    g = ec_schema
    g.add((X.harvest, E.extractedNaturalResource, X.brine))
    g.add((X.recharge, E.regeneratedResource, X.brine))
    closure(g)
    for s, c in ((X.harvest, E.NaturalResourceExtraction), (X.harvest, E.EconomicActivity),
                 (X.recharge, E.ResourceRegeneration), (X.recharge, E.Process), (X.brine, E.NaturalResource)):
        assert (s, RDF.type, c) in g
    assert (X.harvest, RDF.type, E.ResourceSustainabilityAccount) not in g
    assert (X.brine, RDF.type, E.ResourceEntitlement) not in g


def test_unseen_rival_sustainability_criteria(ec_schema):
    g = ec_schema
    for a, criterion in ((X.weak, X.substitution), (X.strong, X.ecologicalFloor)):
        g.add((a, E.resourceSustainabilityCriterion, criterion))
        g.add((a, E.environmentalReferent, X.novelResource))
        g.add((a, E.resourceDynamicsModel, X.model))
    closure(g)
    for a in (X.weak, X.strong):
        for c in (E.ResourceSustainabilityAccount, E.ResourceDynamicsAccount, E.EnvironmentEconomyInteractionAccount, E.InformationContent):
            assert (a, RDF.type, c) in g
        assert (a, RDF.type, E.EconomicActivity) not in g
    assert (X.substitution, RDF.type, E.Proposition) in g
    assert (X.substitution, RDF.type, E.AssertionRecord) not in g
    assert (X.model, RDF.type, E.ModelSpecification) in g
    assert (X.weak, OWL.sameAs, X.strong) not in g


def test_partial_information_and_no_reverse_classification(ec_schema):
    g = ec_schema
    g.add((X.partial, RDF.type, E.ResourceDynamicsAccount))
    g.add((X.generic, RDF.type, E.NaturalResource))
    closure(g)
    assert (X.partial, RDF.type, E.ResourceSustainabilityAccount) not in g
    assert not list(g.objects(X.partial, E.resourceDynamicsModel))
    assert not list(g.objects(X.partial, E.environmentalInteractionProposition))
    assert (X.generic, RDF.type, E.ResourceRegeneration) not in g


def test_no_duplicate_declarations():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path != MODULE:
            other = Graph().parse(path, format='turtle')
            assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)
