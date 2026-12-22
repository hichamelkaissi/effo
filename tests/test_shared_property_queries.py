"""Check cross-domain queries and preserve the types of existing assertions."""
from functools import lru_cache
from pathlib import Path

from rdflib import Graph, Namespace, OWL, RDF, RDFS

from scripts.inspect_ontology_modules import inventory, plan

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
EX = Namespace("https://example.org/shared-property-queries/")
MAPPING_MODULE = str(E) + "ontology/extensions/epistemology/shared-property-query-mappings"
FOUNDATION = str(E) + "ontology/extensions/epistemology/shared-reference-properties"
FAMILIES = {E.hasScopeContext, E.hasDocumentarySource, E.referencesProposition, E.hasSubjectMatter}


@lru_cache(maxsize=1)
def mapping_graphs():
    modules = inventory(ROOT)
    imports = Graph()
    for item in plan(modules, [MAPPING_MODULE]):
        if item["iri"] != MAPPING_MODULE:
            imports.parse(ROOT / item["path"], format="turtle")
    mappings = Graph().parse(ROOT / modules[MAPPING_MODULE]["path"], format="turtle")
    return modules, imports, mappings


def test_shared_reference_vocabulary_can_load_without_domain_modules():
    modules, imports, _ = mapping_graphs()
    paths = [item["path"] for item in plan(modules, modules[FOUNDATION]["imports"])]
    assert all(path.startswith("ontology/foundations/") for path in paths)
    for prop in FAMILIES:
        assert (prop, RDF.type, OWL.ObjectProperty) in imports
        assert (prop, RDFS.domain, None) not in imports


def test_mappings_do_not_narrow_declared_domains_or_ranges():
    _, imports, mappings = mapping_graphs()
    for child, parent in mappings.subject_objects(RDFS.subPropertyOf):
        for prop in (child, parent):
            assert (prop, RDF.type, OWL.ObjectProperty) in imports
        for constraint in (RDFS.domain, RDFS.range):
            implied_types = {
                ancestor
                for cls in imports.objects(child, constraint)
                for ancestor in imports.transitive_objects(cls, RDFS.subClassOf)
            }
            assert set(imports.objects(parent, constraint)) <= implied_types, (child, parent, constraint)


def test_shared_query_finds_legacy_and_canonical_assertions():
    _, imports, mappings = mapping_graphs()
    graph = imports + mappings
    records = (
        (EX.valuation, E.actuarialValuationResultAssessmentContext, EX.valuationDate, E.hasScopeContext),
        (EX.dynamics, E.financialDynamicModelAccountContext, EX.interpretation, E.hasScopeContext),
        (EX.governance, E.developmentGovernanceAssessmentContext, EX.jurisdiction, E.hasScopeContext),
        (EX.inquiry, E.actuarialFinancialValuationInquirySource, EX.researchReport, E.hasDocumentarySource),
        (EX.history, E.developmentHistoricalTransmissionAccountSource, EX.archive, E.hasDocumentarySource),
        (EX.governance, E.developmentGovernanceAssessmentClaim, EX.policyHypothesis, E.referencesProposition),
        (EX.condition, E.financialEvolutionConditionAccountClaim, EX.assumption, E.referencesProposition),
        (EX.dynamics, E.financialDynamicModelAccountSubject, EX.modelledProcess, E.hasSubjectMatter),
        (EX.inquiry, E.actuarialFinancialValuationInquirySubject, EX.portfolio, E.hasSubjectMatter),
        (EX.newRecord, E.hasScopeContext, EX.newScope, E.hasScopeContext),
    )
    for subject, specialised, value, _ in records:
        graph.add((subject, specialised, value))
    graph.add((EX.transfer, E.financialDynamicGeneralisationAssessmentSource, EX.dynamics))
    graph.add((EX.transformation, E.financialDynamicTransformationAccountTransformSource, EX.inputStructure))

    for shared in FAMILIES:
        result = graph.query(
            """
            SELECT DISTINCT ?subject ?value WHERE {
                ?subject ?property ?value .
                ?property rdfs:subPropertyOf* ?shared .
            }
            """,
            initNs={"rdfs": RDFS},
            initBindings={"shared": shared},
        )
        expected = {(subject, value) for subject, _, value, role in records if role == shared}
        assert set(result) == expected


def test_inference_over_specialised_assertions_preserves_classifications():
    from owlrl import DeductiveClosure, RDFS_Semantics

    _, imports, mappings = mapping_graphs()
    legacy = Graph()
    individuals = set()
    for child in mappings.subjects(RDFS.subPropertyOf):
        local_name = str(child).removeprefix(str(E))
        subject = EX[f"{local_name}/subject"]
        value = EX[f"{local_name}/value"]
        individuals.update((subject, value))
        legacy.add((subject, child, value))
    legacy.add((EX.newRecord, E.hasScopeContext, EX.newScope))
    baseline = imports + legacy
    expanded = baseline + mappings
    for graph in (baseline, expanded):
        DeductiveClosure(RDFS_Semantics).expand(graph)

    def effo_types(graph, individual):
        return {cls for cls in graph.objects(individual, RDF.type) if str(cls).startswith(str(E))}

    for individual in individuals:
        assert effo_types(expanded, individual) == effo_types(baseline, individual)
    assert effo_types(expanded, EX.newRecord) == set()
    assert (EX.newScope, RDF.type, E.Context) in expanded

    for subject, child, value in legacy:
        for parent in mappings.transitive_objects(child, RDFS.subPropertyOf):
            if parent in FAMILIES:
                assert (subject, parent, value) in expanded
        assert (subject, E.assertsContent, value) not in expanded
        assert (subject, E.representationDenotes, value) not in expanded

    assert (EX.newRecord, E.actuarialValuationResultAssessmentContext, EX.newScope) not in expanded
    assert (EX.newRecord, E.developmentGovernanceAssessmentContext, EX.newScope) not in expanded
