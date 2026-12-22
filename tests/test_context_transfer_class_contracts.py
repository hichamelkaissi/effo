"""Keep domain transfer classifications one-way on incomplete reviews."""

from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from rdflib import Graph, Namespace, RDF, RDFS

from scripts.inspect_ontology_modules import inventory, plan

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
X = Namespace("https://example.org/context-transfer-class-contract/")
MODULES = {
    "information-economics": (E.InformationEconomicsContextTransferAssessment, E.InformationEconomicsAssessment),
    "law-and-economics": (E.LawAndEconomicsContextTransferAssessment, E.LawAndEconomicsAssessment),
    "political-economy": (E.PoliticalEconomyContextTransferAssessment, E.PoliticalEconomyAssessment),
    "spatial-economics": (E.SpatialEconomicsContextTransferAssessment, E.SpatialEconomicsAssessment),
    "systemic-risk": (E.SystemicRiskContextTransferAssessment, E.SystemicRiskAssessment),
}


def test_named_transfer_review_generalises_but_parent_typing_does_not_select_specialism():
    graph = Graph()
    roots = [str(E) + f"ontology/domains/{slug}-context-transfer" for slug in MODULES]
    for module in plan(inventory(ROOT), roots):
        graph.parse(ROOT / module["path"], format="turtle")

    # This check isolates the RDFS class hierarchy. Empirical status and
    # qualification are validated separately on asserted graph records.
    class_hierarchy = Graph()
    for triple in graph.triples((None, RDFS.subClassOf, None)):
        class_hierarchy.add(triple)
    for slug, (specialised, domain_assessment) in MODULES.items():
        explicit = X[f"{slug}/explicit"]
        incomplete = X[f"{slug}/incomplete"]
        class_hierarchy.add((explicit, RDF.type, specialised))
        class_hierarchy.add((incomplete, RDF.type, domain_assessment))
        class_hierarchy.add((incomplete, RDF.type, E.ContextTransferAssessment))

    DeductiveClosure(RDFS_Semantics).expand(class_hierarchy)
    for slug, (specialised, domain_assessment) in MODULES.items():
        explicit = X[f"{slug}/explicit"]
        incomplete = X[f"{slug}/incomplete"]
        for parent in (domain_assessment, E.ContextTransferAssessment, E.EvidenceAssessment):
            assert (explicit, RDF.type, parent) in class_hierarchy, (slug, parent)
            assert (incomplete, RDF.type, parent) in class_hierarchy, (slug, parent)
        assert (incomplete, RDF.type, specialised) not in class_hierarchy, slug
