from functools import cache

from pyshacl import validate
from rdflib import Graph, Namespace, RDF, RDFS, URIRef


EFFO = Namespace("https://w3id.org/effo/")
EXAMPLE = Namespace("urn:effo:shared-query-consolidation:")
PROFILE = "ontology/profiles/effo-shared-knowledge-graph-queries.ttl"
MODULES = (
    "ontology/extensions/epistemology/recorded-scope-query-mappings.ttl",
    "ontology/extensions/epistemology/proposition-reference-query-mappings.ttl",
    "ontology/extensions/epistemology/source-and-subject-query-mappings.ttl",
    "ontology/extensions/epistemology/analytical-reference-query-mappings.ttl",
    "ontology/compatibility/actuarial-finance-insurance/evidence-query-mappings.ttl",
    "ontology/compatibility/actuarial-finance-insurance/assessment-and-challenge-evidence-query-mappings.ttl",
    "ontology/compatibility/institutional-economics-economic-history/historical-assessment-evidence-query-mappings.ttl",
)


def named_signature_lookup(schema):
    @cache
    def superclasses(class_iri):
        return {value for value in schema.transitive_objects(class_iri, RDFS.subClassOf) if isinstance(value, URIRef)}

    def signature(prop, relation):
        return {
            class_iri
            for ancestor in schema.transitive_objects(prop, RDFS.subPropertyOf)
            for named_type in schema.objects(ancestor, relation)
            for class_iri in superclasses(named_type)
        }

    return signature


def test_consolidation_preserves_every_legacy_role_signature(ontology_modules, schema_for):
    schema = schema_for(PROFILE)
    baseline = schema + Graph()
    mappings = {pair for path in MODULES for pair in ontology_modules[path].subject_objects(RDFS.subPropertyOf)}
    for legacy, common in mappings:
        assert (legacy, RDFS.subPropertyOf, common) in schema
        baseline.remove((legacy, RDFS.subPropertyOf, common))

    before = named_signature_lookup(baseline)
    after = named_signature_lookup(schema)
    for legacy, common in sorted(mappings):
        signatures = [(relation, before(legacy, relation), after(legacy, relation))
                      for relation in (RDFS.domain, RDFS.range)]
        for relation, original, mapped in signatures:
            assert mapped == original, (legacy, common, relation, mapped - original)
        assert common not in set(baseline.transitive_objects(legacy, RDFS.subPropertyOf)), (legacy, common)
        assert legacy not in set(schema.transitive_objects(common, RDFS.subPropertyOf)), (legacy, common)


def test_shared_query_profile_preserves_distinct_scope_claim_and_evidence_roles(schema_for, materialise_roles):
    schema = schema_for(PROFILE)
    reviewed_pairs = {
        EFFO.healthServiceAccountSubject: EFFO.hasSubjectMatter,
        EFFO.historicalEvidenceAppraisalContext: EFFO.hasScopeContext,
        EFFO.ledgerArchitectureSource: EFFO.hasDocumentarySource,
        EFFO.transferBridgePremise: EFFO.referencesProposition,
        EFFO.transferEvaluationClaim: EFFO.referencesProposition,
        EFFO.financialClaimTransferAssessmentEvidence: EFFO.hasEvidence,
        EFFO.historicalEvidenceSynthesisMethod: EFFO.assessmentMethod,
        EFFO.evaluationModel: EFFO.referencesModelSpecification,
    }
    role_boundaries = {
        EFFO.transferSourceContext: EFFO.hasScopeContext,
        EFFO.transferTargetContext: EFFO.hasScopeContext,
        EFFO.positionClaim: EFFO.referencesProposition,
        EFFO.agreementClaim: EFFO.referencesProposition,
        EFFO.assessmentSource: EFFO.hasDocumentarySource,
        EFFO.resourceResearchSource: EFFO.hasDocumentarySource,
        EFFO.spatialResearchSource: EFFO.hasDocumentarySource,
        EFFO.actuarialCandidateKGStatementEvidence: EFFO.hasEvidence,
        EFFO.financialAITransferEvidence: EFFO.hasEvidence,
        EFFO.specifiesModel: EFFO.referencesModelSpecification,
    }
    nodes = {
        legacy: (EXAMPLE[f"record/{index}"], EXAMPLE[f"value/{index}"])
        for index, legacy in enumerate((*reviewed_pairs, *role_boundaries))
    }
    facts = [(subject, legacy, value) for legacy, (subject, value) in nodes.items()]
    graph = materialise_roles(schema, facts)
    for legacy, common in reviewed_pairs.items():
        assert (nodes[legacy][0], common, nodes[legacy][1]) in graph, legacy
    for legacy, common in role_boundaries.items():
        assert (nodes[legacy][0], common, nodes[legacy][1]) not in graph, legacy

    assert (nodes[EFFO.positionClaim][1], RDF.type, EFFO.DirectedClaim) in graph
    assert (nodes[EFFO.positionClaim][1], RDF.type, EFFO.Proposition) not in graph
    assert (nodes[EFFO.specifiesModel][1], RDF.type, EFFO.ScientificModel) in graph
    assert (nodes[EFFO.specifiesModel][1], RDF.type, EFFO.ModelSpecification) not in graph
    assert not list(graph.objects(nodes[EFFO.transferBridgePremise][0], EFFO.assertsContent))


def test_canonical_authoring_preserves_scope_queries_and_record_types(repository_root, schema_for, materialise_roles):
    roles = {
        EFFO.resourceResearchSubject: EFFO.hasSubjectMatter,
        EFFO.resourceResearchContext: EFFO.hasScopeContext,
        EFFO.resourceResearchClaim: EFFO.referencesProposition,
        EFFO.spatialResearchSubject: EFFO.hasSubjectMatter,
        EFFO.spatialResearchContext: EFFO.hasScopeContext,
        EFFO.spatialResearchClaim: EFFO.referencesProposition,
    }
    schema = schema_for(PROFILE)
    legacy = Graph().parse(data="""
        @prefix e: <https://w3id.org/effo/> .
        @prefix ex: <urn:effo:shared-query-consolidation:> .
        ex:watershed e:resourceResearchSubject ex:river;
            e:resourceResearchContext ex:summer;
            e:resourceResearchClaim ex:hypothesis .
        ex:rail e:spatialResearchSubject ex:corridor;
            e:spatialResearchContext ex:planningArea;
            e:spatialResearchClaim ex:accessHypothesis .
    """, format="turtle")
    canonical = Graph()
    for subject, predicate, obj in legacy:
        canonical.add((subject, roles[predicate], obj))
    canonical.add((EXAMPLE.watershed, RDF.type, EFFO.ResourceResearchAccount))
    canonical.add((EXAMPLE.rail, RDF.type, EFFO.SpatialResearchAccount))
    before = materialise_roles(schema, legacy)
    after = materialise_roles(schema, canonical)
    assert {predicate for _, predicate, _ in canonical if predicate != RDF.type} == set(roles.values())
    for common in set(roles.values()):
        assert set(before.subject_objects(common)) == set(after.subject_objects(common))
    for node in legacy.all_nodes():
        assert set(before.objects(node, RDF.type)) == set(after.objects(node, RDF.type))

    shapes = Graph().parse(repository_root / "constraints/provenance.ttl", format="turtle")
    for graph in (before, after):
        conforms, _, detail = validate(graph, shacl_graph=shapes, inference="none", advanced=True)
        assert conforms, detail
