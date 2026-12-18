from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/environmental-climate-economics'
MODULE = DOMAIN / 'environmental-climate-economics-accounting-finance-assessment.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ec8:test:')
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
    for c in (E.EnvironmentalAccountingAccount, E.EnvironmentalFinanceAllocationAccount,
              E.IntegratedEnvironmentEconomyAssessment):
        assert (c, OWL.disjointWith, E.Occurrence) in g


def test_unseen_physical_account(ec_schema):
    g = ec_schema
    g.add((X.cavernAccount, E.environmentalAccountingEntry, X.microbialExtent))
    g.add((X.cavernAccount, E.environmentalAccountingFramework, X.newFramework))
    closure(g)
    assert (X.cavernAccount, RDF.type, E.EnvironmentalAccountingAccount) in g
    assert (X.cavernAccount, RDF.type, E.InformationContent) in g
    assert (X.microbialExtent, RDF.type, E.InformationContent) in g
    assert (X.newFramework, RDF.type, E.AccountingFramework) in g
    assert (X.microbialExtent, RDF.type, E.MonetaryMeasurement) not in g
    assert (X.cavernAccount, RDF.type, E.ValuationRecord) not in g


def test_finance_without_execution(ec_schema):
    g = ec_schema
    g.add((X.fundPlan, E.environmentalFinanceResponse, X.recoveryPlan))
    g.add((X.fundPlan, E.allocationSource, X.novelFundingPool))
    closure(g)
    assert (X.fundPlan, RDF.type, E.ResourceAllocationSpecification) in g
    assert (X.recoveryPlan, RDF.type, E.EnvironmentalResponseAccount) in g
    assert (X.fundPlan, RDF.type, E.PaymentActivity) not in g
    assert (X.recoveryPlan, RDF.type, E.Occurrence) not in g


def test_competing_integrated_models(ec_schema):
    g = ec_schema
    for model in (X.modelA, X.modelB):
        g.add((X.assessment, E.integratedEnvironmentEconomyModel, model))
    g.add((X.assessment, E.integratedEnvironmentEconomyComponent, X.futureScenario))
    g.add((X.partial, RDF.type, E.IntegratedEnvironmentEconomyAssessment))
    closure(g)
    assert (X.assessment, RDF.type, E.EnvironmentEconomyInteractionAccount) in g
    assert (X.modelA, RDF.type, E.ModelSpecification) in g
    assert (X.modelA, OWL.sameAs, X.modelB) not in g
    assert (X.futureScenario, RDF.type, E.Occurrence) not in g
    assert not list(g.objects(X.partial, E.integratedEnvironmentEconomyModel))


def test_no_duplicate_declarations():
    g = Graph().parse(MODULE, format='turtle')
    terms = {s for k in KINDS for s in g.subjects(RDF.type, k)}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        if path != MODULE:
            other = Graph().parse(path, format='turtle')
            assert not (terms & {s for k in KINDS for s in other.subjects(RDF.type, k)}), str(path)


def test_domain_entrypoint_reaches_all_modules():
    heads = {}
    for path in DOMAIN.glob('*.ttl'):
        g = Graph().parse(path, format='turtle')
        head, = g.subjects(RDF.type, OWL.Ontology)
        assert head not in heads
        heads[head] = set(g.objects(head, OWL.imports))
    root = E['ontology/domains/environmental-climate-economics']
    seen, pending = set(), [root]
    while pending:
        head = pending.pop()
        if head in seen:
            continue
        seen.add(head)
        for target in heads[head]:
            if str(target).startswith(str(root)):
                assert target in heads, target
                pending.append(target)
    assert seen == set(heads)
