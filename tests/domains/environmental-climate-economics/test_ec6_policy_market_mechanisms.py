from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-policy-market-mechanisms.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec6:test:')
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
    for c in (E.Occurrence, E.QuantityValue, E.EconomicRight):
        assert (E.EnvironmentalUnitAccount, OWL.disjointWith, c) in g


def test_unseen_shared_resource_instrument(ec_schema):
    g = ec_schema
    g.add((X.orbitalDebrisScheme, E.environmentalPolicyUnitAccount, X.recoveryUnit))
    g.add((X.orbitalDebrisScheme, E.environmentalPolicyArrangement, X.cooperativeArrangement))
    g.add((X.orbitalDebrisScheme, E.environmentalPolicyRuleAccount, X.proposedRuleInterpretation))
    g.add((X.recoveryUnit, E.environmentalUnitReferent, X.unitIdentifier))
    closure(g)
    for c in (E.EnvironmentalPolicyInstrumentAccount, E.EnvironmentEconomyInteractionAccount, E.InformationContent):
        assert (X.orbitalDebrisScheme, RDF.type, c) in g
    assert (X.recoveryUnit, RDF.type, E.EnvironmentalUnitAccount) in g
    assert (X.proposedRuleInterpretation, RDF.type, E.InstitutionalRuleInterpretationAccount) in g
    assert (X.orbitalDebrisScheme, RDF.type, E.EnvironmentalInternalisationAccount) not in g
    assert (X.unitIdentifier, RDF.type, E.EconomicRight) not in g
    assert (X.cooperativeArrangement, RDF.type, E.PublicFinanceArrangementSpecification) not in g


def test_integrity_claim_not_outcome(ec_schema):
    g = ec_schema
    g.add((X.credit, E.environmentalUnitBasisClaim, X.additionalityClaim))
    g.add((X.credit, E.environmentalUnitContext, X.registryVintage))
    closure(g)
    assert (X.additionalityClaim, RDF.type, E.Proposition) in g
    assert (X.registryVintage, RDF.type, E.Context) in g
    for c in (E.AssertionRecord, E.EnvironmentalChange, E.Occurrence):
        assert (X.additionalityClaim, RDF.type, c) not in g
    assert (X.credit, RDF.type, E.QuantityValue) not in g
    assert (X.credit, RDF.type, E.EconomicRight) not in g


def test_partial_nonmarket_policy_and_distinct_units(ec_schema):
    g = ec_schema
    g.add((X.standard, RDF.type, E.EnvironmentalPolicyInstrumentAccount))
    g.add((X.allowance, E.environmentalUnitContext, X.complianceScheme))
    g.add((X.credit, E.environmentalUnitContext, X.voluntaryScheme))
    closure(g)
    assert not list(g.objects(X.standard, E.environmentalPolicyUnitAccount))
    assert not list(g.objects(X.standard, E.environmentalPolicyRuleAccount))
    assert (X.allowance, OWL.sameAs, X.credit) not in g
    assert (X.allowance, OWL.differentFrom, X.credit) not in g


def test_no_duplicate_declarations():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path != MODULE:
            other = Graph().parse(path, format='turtle')
            assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)
