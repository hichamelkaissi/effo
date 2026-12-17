"""Vocabulary-label and identical-signature safeguards.

Labels guide humans and KG extractors; OWL entailments depend on IRIs and axioms.
Identical domain/range signatures are review candidates, not property equivalence.
"""
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS

from scripts.check_ontology_coherence import audit

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")


def _parse(*files):
    graph = Graph()
    for path in files:
        graph.parse(ROOT / path, format="turtle")
    return graph


def test_no_remaining_casefolded_label_ambiguities_across_ontology():
    findings = audit(ROOT)
    assert findings["ontology_files"] > 200
    # Historical rdfs:label triples remain unchanged because profile releases
    # explicitly pin the original module bytes.
    assert len(findings["shared_labels_review"]) == 38
    assert findings["display_label_overrides_count"] == 49
    assert findings["display_label_override_errors"] == []
    assert findings["display_label_collisions_review"] == []
    assert findings["duplicate_term_declarations"] == []
    assert findings["property_kind_conflicts"] == []


def test_equal_signatures_are_review_only_not_axioms():
    findings = audit(ROOT)
    pairs = [{x, y} for group in findings["same_signature_review"]
             for x in group["iris"] for y in group["iris"] if x != y]
    assert {str(E.transferFrom), str(E.transferTo)} in pairs
    assert {str(E.assessmentTarget), str(E.assessor)} in pairs
    assert not any("equivalent" in key for key in findings)


def test_direction_and_agent_roles_are_not_equivalences_or_inverses():
    graph = _parse("ontology/core/activities.ttl",
                   "ontology/foundations/context.ttl")
    for left, right in ((E.transferFrom, E.transferTo),
                        (E.assessmentTarget, E.assessor)):
        assert set(graph.objects(left, RDFS.domain)) == set(graph.objects(right, RDFS.domain))
        assert set(graph.objects(left, RDFS.range)) == set(graph.objects(right, RDFS.range))
        for a, b in ((left, right), (right, left)):
            assert (a, OWL.inverseOf, b) not in graph
            assert (a, OWL.equivalentProperty, b) not in graph
            assert (a, RDFS.subPropertyOf, b) not in graph
    # Both transfer relations describe roles in the SAME transfer activity.
    # Reversing them would instead swap a ResourceTransfer and an EconomicAgent.


def test_scoped_assessment_contexts_not_equated():
    graph = _parse(
        "ontology/domains/industrial-organisation/industrial-organisation-epistemic-generalisation.ttl",
        "ontology/domains/international-economics-finance/exchange-rates-parity-arbitrage.ttl",
        "ontology/domains/international-economics-finance/international-financial-markets-exposures.ttl")
    props = (E.io7AssessmentContext, E.ief4AssessmentContext, E.ief5AssessmentContext)
    # The original local labels intentionally remain shared; presentation
    # labels in the external registry distinguish their interpretation.
    import json
    labels = json.loads((ROOT / "registry/ontology-display-labels.json").read_text())["labels"]
    assert len({labels[str(p).removeprefix(str(E))].casefold() for p in props}) == 3
    for p in props:
        assert (p, RDF.type, OWL.ObjectProperty) in graph
        assert not list(graph.objects(p, OWL.equivalentProperty))
        assert not list(graph.objects(p, RDFS.subPropertyOf))
    assert set(graph.objects(E.io7AssessmentContext, RDFS.domain)) != set(
        graph.objects(E.ief4AssessmentContext, RDFS.domain))


def test_class_property_labels_separate_without_changing_term_identity():
    graph = _parse("ontology/foundations/context.ttl")
    a = next(graph.objects(E.SourceVersion, RDFS.label))
    b = next(graph.objects(E.sourceVersion, RDFS.label))
    assert str(a).casefold() == str(b).casefold()  # historically locked raw labels
    import json
    overrides = json.loads((ROOT / "registry/ontology-display-labels.json").read_text())["labels"]
    assert overrides["sourceVersion"].casefold() != str(a).casefold()
    assert (E.SourceVersion, RDF.type, OWL.Class) in graph
    assert (E.sourceVersion, RDF.type, OWL.ObjectProperty) in graph


def test_fm8_ranges_preserve_open_world_symbolic_descriptions():
    graph = _parse(
        "ontology/domains/financial-mathematics/financial-mathematics-portfolio-risk-stochastic-control.ttl"
    )
    for p in (E.fm8AllocationWeight, E.fm8AllocationHorizon):
        assert set(graph.objects(p, RDFS.domain)) == {E.FinancialPortfolioAllocationAccount}
        assert set(graph.objects(p, RDFS.range)) == {E.InformationContent}
        assert (p, RDF.type, OWL.ObjectProperty) in graph


def test_synthetic_same_signature_not_treated_as_ontological_duplicate(tmp_path):
    folder = tmp_path / "ontology"
    folder.mkdir()
    (folder / "roles.ttl").write_text(
        """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
e:fromRole a owl:ObjectProperty ; rdfs:domain e:Transfer ; rdfs:range e:Agent ;
 rdfs:label "source role"@en .
e:toRole a owl:ObjectProperty ; rdfs:domain e:Transfer ; rdfs:range e:Agent ;
 rdfs:label "destination role"@en .
""", encoding="utf-8")
    findings = audit(tmp_path)
    assert findings["duplicate_term_declarations"] == []
    assert findings["shared_labels_review"] == []
    assert len(findings["same_signature_review"]) == 1
    assert set(findings["same_signature_review"][0]["iris"]) == {
        str(E.fromRole), str(E.toRole)
    }


def test_synthetic_duplicate_label_is_reported_without_class_equivalence(tmp_path):
    folder = tmp_path / "ontology"
    folder.mkdir()
    (folder / "labels.ttl").write_text(
        """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
e:Idea a owl:Class ; rdfs:label "concept"@en .
e:relatedIdea a owl:ObjectProperty ; rdfs:label "Concept"@en .
""", encoding="utf-8")
    findings = audit(tmp_path)
    assert findings["display_label_collisions_review"] == [{
        "label": "concept",
        "iris": [str(E.Idea), str(E.relatedIdea)]
    }]
    assert findings["property_kind_conflicts"] == []
