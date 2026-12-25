"""Regression cases for the selective restoration and the five context-transfer wrappers."""
import subprocess

from rdflib import Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef
from rdflib.compare import isomorphic

from scripts.effo_migrate import (
    AUTHORING_LEDGER, DEFAULT, EFFO, META, ROOT, TRANSFER_TYPES, catalog,
    generalise, graph_at, legacy_view, read_schema, record_triple, restore,
)

BASE = "90a75453bac36271a2df6cde5af5dee53f17df1f"
CROSS_DOMAIN_FAMILIES = {
    EFFO.AlternativeExplanationAccount: (
        EFFO.ActuarialAlternativeExplanationAccount,
        EFFO.DevelopmentAlternativeExplanationAccount,
    ),
    EFFO.EvidenceSynthesisAssessment: (
        EFFO.DigitalFinanceEvidenceSynthesis,
        EFFO.HistoricalEvidenceSynthesis,
    ),
    EFFO.SensitivityAssessment: (
        EFFO.SolowSensitivityAssessment,
        EFFO.FinancialTimeValueSensitivityAssessment,
        EFFO.FinancialRateRiskSensitivityAssessment,
        EFFO.PensionStressAndSensitivityAssessment,
    ),
}
EX = Namespace("urn:effo:test:transfer:")


def test_only_five_class_declarations_changed_from_pre_pruning():
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", BASE, "HEAD", "--", "ontology"], cwd=ROOT, text=True
    ).splitlines()
    extensions = {
        "ontology/epistemology/faithfulness.ttl": {EFFO.FaithfulnessAssessment},
        "ontology/epistemology/question-xray.ttl": {EFFO.QuestionRecord, EFFO.QuestionAssessment},
    }
    seen = set()
    for path in changed:
        if path in extensions:
            current = Graph().parse(ROOT / path, format="turtle")
            assert set(current.subjects(RDF.type, OWL.Class)) == extensions[path]
            continue
        old = Graph().parse(data=subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT),
                            format="turtle")
        current = Graph().parse(ROOT / path, format="turtle")
        for wrapper, domain in TRANSFER_TYPES.items():
            if (wrapper, RDF.type, OWL.Class) in old:
                assert set(old.objects(wrapper, RDFS.subClassOf)) == {domain, EFFO.ContextTransferAssessment}
                old.remove((wrapper, None, None))
                seen.add(wrapper)
        if path == "ontology/effo-general-consolidation.ttl":
            root = URIRef("urn:effo:general-consolidation:complete")
            old.add((root, OWL.versionInfo, Literal("1.2.0")))
            old.add((root, OWL.versionIRI, URIRef(
                "https://raw.githubusercontent.com/hichamelkaissi/effo/v1.2.0/ontology/effo-general-consolidation.ttl")))
            for module in ("faithfulness", "question-xray"):
                old.add((root, OWL.imports, URIRef("urn:effo:general-consolidation:epistemology/" + module)))
        if path == "ontology/alignments/growth-and-network-models.ttl":
            old.add((EFFO.FinancialNetworkStrategicBankParameters, RDFS.subClassOf, EFFO.ModelParameterSpecification))
            old.add((EFFO.FinancialNetworkStressTransmissionHypothesis, RDFS.subClassOf, EFFO.RiskTransmissionSpecification))
            old.add((URIRef("urn:effo:general-consolidation:alignments/growth-and-network-models"), OWL.imports,
                     URIRef("urn:effo:general-consolidation:domains/banking-risk-transmission")))
        for parent, specialists in CROSS_DOMAIN_FAMILIES.items():
            if path == "ontology/foundations/epistemology.ttl":
                assert (parent, RDF.type, OWL.Class) in current
                current.remove((parent, None, None))
            for specialist in specialists:
                if (specialist, RDF.type, OWL.Class) in old:
                    old.add((specialist, RDFS.subClassOf, parent))
        assert isomorphic(old, current), path
    assert seen == set(TRANSFER_TYPES) and len(seen) == 5
    schema = read_schema([catalog()["entry_points"]["lean"]], "lean")
    assert not any(seen.intersection(t) for t in schema)
    for kind, expected in [(OWL.Class, 1908), (OWL.ObjectProperty, 495), (OWL.DatatypeProperty, 252)]:
        assert len({s for s in schema.subjects(RDF.type, kind)
                    if isinstance(s, URIRef) and str(s).startswith(str(EFFO))}) == expected


def test_all_five_migrate_in_place_and_reverse_even_with_overlapping_types():
    data = Dataset()
    for i, wrapper in enumerate(TRANSFER_TYPES):
        graph = graph_at(data, DEFAULT if i == 0 else EX.paper)
        graph.add((EX.assessment, RDF.type, wrapper))
    graph_at(data, EX.paper).add((EX.assessment, RDF.type, EFFO.ContextTransferAssessment))
    graph_at(data, EX.unseen).add((EX.other, RDF.type, EFFO.ContextTransferAssessment))
    initial = set(data.quads())
    assert generalise(data)["retired_type_assertions"] == 5
    for subject, predicate, obj, graph_id in initial:
        if obj in TRANSFER_TYPES:
            graph = graph_at(data, graph_id)
            assert (subject, predicate, obj) not in graph
            assert (subject, predicate, TRANSFER_TYPES[obj]) in graph
            assert (subject, predicate, EFFO.ContextTransferAssessment) in graph
    assert len(graph_at(data, EX.unseen)) == 1
    snapshot = set(data.quads())
    generalise(data)
    assert set(data.quads()) == snapshot
    legacy_view(data)
    assert all(q in set(data.quads()) for q in initial)
    restore(data, authoring_only=True)
    assert set(data.quads()) == initial


def test_previous_release_ledger_restores_specialist_type_before_selective_migration():
    data = Dataset()
    ledger = graph_at(data, AUTHORING_LEDGER)
    ledger.add((META.manifest, META.version, Literal(1)))
    graph = graph_at(data, EX.paper)
    original = [(EX.condition, RDF.type, EFFO.RamseyEulerCondition),
                (EX.review, RDF.type, EFFO.SystemicRiskContextTransferAssessment)]
    for triple in original:
        record_triple(ledger, META.RemovedTriple, EX.paper, triple)
    projection = (EX.condition, RDF.type, EFFO.ModelOptimalityCondition)
    graph.add(projection)
    record_triple(ledger, META.AddedTriple, EX.paper, projection)
    graph.add((EX.other, RDF.type, EFFO.AssertionRecord))
    generalise(data)
    assert original[0] in graph and projection not in graph
    assert (EX.review, RDF.type, EFFO.SystemicRiskAssessment) in graph
    restore(data, authoring_only=True)
    assert set(graph) == set(original) | {(EX.other, RDF.type, EFFO.AssertionRecord)}


def test_shared_role_queries_retrieve_specialists_without_implying_a_domain():
    schema = read_schema([catalog()["entry_points"]["lean"]], "lean")
    query = """SELECT DISTINCT ?item WHERE {
        ?item a ?type . ?type rdfs:subClassOf* ?parent .
    }"""
    for parent, specialists in CROSS_DOMAIN_FAMILIES.items():
        data = Graph()
        for triple in schema.triples((None, RDFS.subClassOf, None)):
            data.add(triple)
        for specialist in specialists:
            data.add((EX[str(specialist).split("/")[-1]], RDF.type, specialist))
        data.add((EX.unseen, RDF.type, parent))
        data.add((EX.genericEvidence, RDF.type, EFFO.EvidenceAssessment))
        def matches(target):
            return {row.item for row in data.query(query, initBindings={"parent": target},
                                                    initNs={"rdfs": RDFS})}
        assert matches(parent) == {EX.unseen} | {EX[str(term).split("/")[-1]] for term in specialists}
        for specialist in specialists:
            assert EX.unseen not in matches(specialist)
    assert EFFO.EvidenceAssessment not in set(schema.transitive_objects(EFFO.SolowSensitivityAssessment, RDFS.subClassOf))
