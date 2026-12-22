from pyshacl import validate
from rdflib import Graph, Namespace, OWL, RDF, RDFS, SH, URIRef


EFFO = Namespace("https://w3id.org/effo/")
EXAMPLE = Namespace("urn:effo:actuarial-evidence-authoring:")
AUTHORING = "ontology/profiles/effo-actuarial-finance-and-insurance-authoring.ttl"
DOMAIN = "ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance"
SHARED_QUERIES = "ontology/profiles/effo-shared-knowledge-graph-queries.ttl"
ROLES = (
    ("loss-models", EFFO.lossModelAdequacyAssessmentEvidence, EFFO.LossModelAdequacyAssessment),
    ("claims-reserving", EFFO.claimsDevelopmentPatternAssessmentEvidence, EFFO.ClaimsDevelopmentPatternAssessment),
    ("pensions-longevity", EFFO.pensionSponsorSupportAssessmentEvidence, EFFO.PensionSponsorSupportAssessment),
    ("enterprise-risk-capital", EFFO.insuranceDiversificationAssessmentEvidence, EFFO.InsuranceDiversificationAssessment),
)


def test_authoring_profile_excludes_only_the_retired_actuarial_properties(schema_for):
    active = schema_for(AUTHORING)
    published = schema_for(f"{DOMAIN}.ttl")
    for kind in (OWL.Class, OWL.DatatypeProperty, OWL.ObjectProperty):
        legacy_only = {predicate for _, predicate, _ in ROLES} if kind == OWL.ObjectProperty else set()
        assert set(published.subjects(RDF.type, kind)) - legacy_only == set(active.subjects(RDF.type, kind))
    for _, predicate, _ in ROLES:
        assert not any(active.triples((predicate, None, None)))
        assert not any(active.triples((None, predicate, None)))
        assert not any(active.triples((None, None, predicate)))


def test_published_imports_and_queries_preserve_legacy_evidence(schema_for, materialise_roles):
    query_schema = schema_for(SHARED_QUERIES)
    for topic, legacy, assessment in ROLES:
        original_schema = schema_for(f"{DOMAIN}-{topic}.ttl")
        assert (legacy, OWL.deprecated, None) in original_schema
        original_fact = (EXAMPLE.record, legacy, EXAMPLE.evidence)
        for schema in (original_schema, query_schema):
            result = materialise_roles(schema, [original_fact])
            assert original_fact in result
            assert (EXAMPLE.record, RDF.type, assessment) in result
            assert (EXAMPLE.evidence, RDF.type, EFFO.EvidenceItem) in result
        assert (EXAMPLE.record, EFFO.hasEvidence, EXAMPLE.evidence) in result
        generic = materialise_roles(query_schema, [(EXAMPLE.record, EFFO.hasEvidence, EXAMPLE.evidence)])
        assert original_fact not in generic


def test_canonical_evidence_preserves_results_and_asserted_validation(
    repository_root, schema_for, materialise_roles,
):
    active = schema_for(AUTHORING)
    legacy_queries = schema_for(SHARED_QUERIES)
    hierarchy = Graph()
    for child, parent in active.subject_objects(RDFS.subClassOf):
        if isinstance(child, URIRef) and isinstance(parent, URIRef):
            hierarchy.add((child, RDFS.subClassOf, parent))

    shapes = Graph().parse(repository_root / "constraints/provenance.ttl")
    for path in sorted((repository_root / "constraints/domains/actuarial-finance-insurance").glob("*.ttl")):
        shapes.parse(path)

    canonical = hierarchy + Graph()
    for index, (_, legacy, assessment) in enumerate(ROLES):
        record = EXAMPLE[f"record/{index}"]
        evidence = EXAMPLE[f"evidence/{index}"]
        shared_fact = (record, EFFO.hasEvidence, evidence)
        before = materialise_roles(legacy_queries, [(record, legacy, evidence)])
        after = materialise_roles(active, [shared_fact, (record, RDF.type, assessment)])
        assert shared_fact in before and shared_fact in after
        for node in (record, evidence):
            assert set(before.objects(node, RDF.type)) == set(after.objects(node, RDF.type))

        for fact in (
            shared_fact,
            (record, RDF.type, assessment),
            (evidence, RDF.type, EFFO.EvidenceItem),
            (record, EFFO.assessmentTarget, EXAMPLE.claim),
            (record, EFFO.assessor, EXAMPLE.reviewer),
            (record, EFFO.assessmentMethod, EXAMPLE.method),
            (EXAMPLE.method, RDF.type, EFFO.AssessmentMethod),
            (record, EFFO.assessmentConclusion, EFFO.Inconclusive),
            (record, EFFO.assessmentKind, EFFO.EpistemicEvaluation),
        ):
            canonical.add(fact)

    conforms, _, detail = validate(canonical, shacl_graph=shapes, inference="none")
    assert conforms, detail
    canonical.remove((EXAMPLE["record/0"], EFFO.assessmentMethod, EXAMPLE.method))
    conforms, report, detail = validate(canonical, shacl_graph=shapes, inference="none")
    assert not conforms, detail
    assert (None, SH.resultPath, EFFO.assessmentMethod) in report
