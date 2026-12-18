from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-valuation-welfare.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec4:test:')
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
    assert (E.EnvironmentalValuationAccount, OWL.disjointWith, E.EconomicValueRecord) in g


def test_unseen_subsurface_ecosystem_valuation(ec_schema):
    g = ec_schema
    g.add((X.appraisal, E.environmentalValuationResult, X.estimate))
    g.add((X.appraisal, E.environmentalReferent, X.subsurfaceEcosystem))
    g.add((X.appraisal, E.environmentalValuationEvidenceAssessment, X.uncertainEvidence))
    closure(g)
    for c in (E.EnvironmentalValuationAccount, E.EnvironmentEconomyInteractionAccount, E.InformationContent):
        assert (X.appraisal, RDF.type, c) in g
    assert (X.estimate, RDF.type, E.EconomicValueRecord) in g
    assert (X.uncertainEvidence, RDF.type, E.EvidenceAssessment) in g
    for c in (E.MonetaryValueRecord, E.PriceRecord, E.EconomicValueRecord, E.EconomicActivity):
        assert (X.appraisal, RDF.type, c) not in g
    assert (X.estimate, RDF.type, E.MonetaryValueRecord) not in g
    assert (X.subsurfaceEcosystem, RDF.type, E.EconomicResource) not in g


def test_rival_future_cohort_appraisals(ec_schema):
    g = ec_schema
    for a, rule, p in ((X.first, X.decliningSchedule, X.claimA), (X.second, X.otherSchedule, X.claimB)):
        g.add((a, E.intergenerationalWelfareReferent, X.futureCohort))
        g.add((a, E.environmentalValuationTimeConvention, rule))
        g.add((a, E.environmentalInteractionProposition, p))
    closure(g)
    for a in (X.first, X.second):
        for c in (E.IntergenerationalWelfareAccount, E.EnvironmentalValuationAccount, E.WelfareEvaluationSpecification, E.InformationContent):
            assert (a, RDF.type, c) in g
    for r in (X.decliningSchedule, X.otherSchedule):
        assert (r, RDF.type, E.FinancialTimeValueConvention) in g
    assert (X.claimA, RDF.type, E.Proposition) in g
    assert (X.claimA, RDF.type, E.AssertionRecord) not in g
    assert (X.first, OWL.sameAs, X.second) not in g
    assert (X.futureCohort, RDF.type, E.EconomicAgent) not in g


def test_partial_nonmonetary_appraisal(ec_schema):
    g = ec_schema
    g.add((X.partial, RDF.type, E.EnvironmentalValuationAccount))
    g.add((X.genericWelfare, RDF.type, E.WelfareEvaluationSpecification))
    closure(g)
    assert not list(g.objects(X.partial, E.environmentalValuationResult))
    assert not list(g.objects(X.partial, E.environmentalValuationTimeConvention))
    assert (X.partial, RDF.type, E.IntergenerationalWelfareAccount) not in g
    assert (X.genericWelfare, RDF.type, E.EnvironmentalValuationAccount) not in g


def test_no_duplicate_declarations():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path != MODULE:
            other = Graph().parse(path, format='turtle')
            assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)
