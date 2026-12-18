from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-externalities-collective-action.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec2:test:')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)


def closure(g):
    # Bounded RDFS checks, not a substitute for OWL DL consistency checking.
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


def test_unseen_orbital_cooling_spillover(ec_schema):
    g = ec_schema
    g.add((X.cooling, RDF.type, E.EnvironmentalExternalityAccount))
    g.add((X.cooling, E.environmentalReferent, X.orbitalThermalSystem))
    g.add((X.cooling, E.environmentalInteractionProposition, X.disputedHypothesis))
    closure(g)
    for c in (E.EnvironmentalCollectiveProvisionAccount, E.CollectiveProvisionAssessmentSpecification,
              E.EnvironmentEconomyInteractionAccount, E.InformationContent):
        assert (X.cooling, RDF.type, c) in g
    assert (X.disputedHypothesis, RDF.type, E.Proposition) in g
    assert (X.cooling, RDF.type, E.EnvironmentalPressureAccount) not in g
    assert (X.cooling, RDF.type, E.EnvironmentalChange) not in g
    assert (X.disputedHypothesis, RDF.type, E.AssertionRecord) not in g


def test_novel_shared_resource_bargaining(ec_schema):
    g = ec_schema
    g.add((X.bargain, E.environmentalInternalisationTarget, X.spillover))
    g.add((X.bargain, E.environmentalInternalisationMechanism, X.mechanism))
    g.add((X.bargain, E.environmentalProvisionRightsArrangement, X.rights))
    closure(g)
    assert (X.bargain, RDF.type, E.EnvironmentalInternalisationAccount) in g
    assert (X.spillover, RDF.type, E.EnvironmentalExternalityAccount) in g
    assert (X.mechanism, RDF.type, E.EconomicMechanismRecord) in g
    assert (X.rights, RDF.type, E.InstitutionalRightsArrangementAccount) in g
    assert (X.rights, RDF.type, E.EconomicRight) not in g
    assert (X.mechanism, RDF.type, E.CausalMechanismHypothesis) not in g
    assert (X.bargain, RDF.type, E.EconomicActivity) not in g


def test_no_reverse_classification_or_required_fields(ec_schema):
    g = ec_schema
    g.add((X.generic, RDF.type, E.CollectiveProvisionAssessmentSpecification))
    g.add((X.partial, RDF.type, E.EnvironmentalExternalityAccount))
    closure(g)
    assert (X.generic, RDF.type, E.EnvironmentalCollectiveProvisionAccount) not in g
    assert not list(g.objects(X.partial, E.environmentalInteractionProposition))
    assert not list(g.objects(X.partial, E.environmentalProvisionRightsArrangement))
    assert not list(g.objects(X.partial, E.provisionAffectedParty))


def test_no_duplicate_declarations_in_available_repository():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path == MODULE:
            continue
        other = Graph().parse(path, format='turtle')
        assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)
