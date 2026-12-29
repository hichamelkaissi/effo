from pyshacl import validate
from rdflib import Graph, Namespace, OWL, RDF, RDFS, SH
from rdflib.compare import isomorphic


EFFO = Namespace("https://w3id.org/effo/")
CASE = Namespace("urn:effo:research-account-query:")
MAPPING = "ontology/extensions/epistemology/research-account-query-mappings.ttl"
OWNING_MODULES = (
    "ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-evidence-reasoning.ttl",
    "ontology/domains/real-estate-urban-economics/real-estate-urban-economics-evidence-reasoning.ttl",
    "ontology/extensions/epistemology/shared-reference-properties.ttl",
)
SHARED_ROLES = {
    EFFO.hasSubjectMatter: (EFFO.resourceResearchSubject, EFFO.spatialResearchSubject, EFFO.Entity),
    EFFO.hasScopeContext: (EFFO.resourceResearchContext, EFFO.spatialResearchContext, EFFO.Context),
    EFFO.referencesProposition: (EFFO.resourceResearchClaim, EFFO.spatialResearchClaim, EFFO.Proposition),
}
QUERY_RESULTS = {
    EFFO.hasSubjectMatter: {
        (CASE.resource, CASE.riverBasin), (CASE.spatial, CASE.transitCorridor), (CASE.generic, CASE.market),
    },
    EFFO.hasScopeContext: {
        (CASE.resource, CASE.droughtScenario), (CASE.spatial, CASE.planningArea), (CASE.generic, CASE.region),
    },
    EFFO.referencesProposition: {
        (CASE.resource, CASE.waterClaim), (CASE.spatial, CASE.accessClaim), (CASE.generic, CASE.otherClaim),
    },
    EFFO.hasDocumentarySource: {
        (CASE.resource, CASE.resourceDocument), (CASE.spatial, CASE.spatialDocument),
        (CASE.generic, CASE.genericDocument),
    },
}


def research_records():
    return Graph().parse(data="""
        @prefix e: <https://w3id.org/effo/> .
        @prefix ex: <urn:effo:research-account-query:> .

        ex:resource e:resourceResearchSubject ex:riverBasin ;
            e:resourceResearchContext ex:droughtScenario ;
            e:resourceResearchClaim ex:waterClaim ;
            e:resourceResearchSource ex:relatedResourceMaterial ;
            e:hasDocumentarySource ex:resourceDocument .
        ex:spatial e:spatialResearchSubject ex:transitCorridor ;
            e:spatialResearchContext ex:planningArea ;
            e:spatialResearchClaim ex:accessClaim ;
            e:spatialResearchSource ex:relatedSpatialMaterial ;
            e:hasDocumentarySource ex:spatialDocument .
        ex:generic e:hasSubjectMatter ex:market ;
            e:hasScopeContext ex:region ;
            e:referencesProposition ex:otherClaim ;
            e:hasDocumentarySource ex:genericDocument .
        ex:waterClaim e:hasExpression ex:waterExpression .
        ex:waterExpression a e:AtomicContent ;
            e:subjectResource ex:riverBasin ;
            e:predicateDesignator ex:reductionDesignator ;
            e:objectResource ex:forecastAllocation .
        ex:reductionDesignator e:predicateIRI "urn:effo:research-account-query:reducesAllocation"^^
            <http://www.w3.org/2001/XMLSchema#anyURI> .
        ex:recordedAssertion a e:AssertionRecord ;
            e:assertsContent ex:recordedProposition ;
            e:stance e:Reported ;
            e:reviewStatus e:Candidate .
        ex:recordedProposition a e:Proposition .
    """, format="turtle")


def query_role(graph, role):
    return {
        (row.account, row.value)
        for row in graph.query("SELECT ?account ?value WHERE { ?account ?role ?value }",
                               initBindings={"role": role})
    }


def test_research_mapping_is_an_opt_in_schema_with_unchanged_role_signatures(ontology_modules, schema_for):
    module = ontology_modules[MAPPING]
    identifier = next(module.subjects(RDF.type, OWL.Ontology))
    owning_identifiers = {
        next(ontology_modules[path].subjects(RDF.type, OWL.Ontology))
        for path in OWNING_MODULES
    }
    assert set(module.objects(identifier, OWL.imports)) == owning_identifiers
    mappings = {
        (legacy, shared)
        for shared, (resource, spatial, _) in SHARED_ROLES.items()
        for legacy in (resource, spatial)
    }
    assert set(module.subject_objects(RDFS.subPropertyOf)) == mappings
    default = schema_for("ontology/effo.ttl")
    assert identifier not in set(default.subjects(RDF.type, OWL.Ontology))
    assert all((legacy, RDFS.subPropertyOf, shared) not in default for legacy, shared in mappings)

    schema = schema_for(MAPPING)
    for shared, (resource, spatial, target_class) in SHARED_ROLES.items():
        assert set(schema.objects(shared, RDFS.domain)) == set()
        assert set(schema.objects(shared, RDFS.range)) == {target_class}
        assert set(schema.objects(resource, RDFS.domain)) == {EFFO.ResourceResearchAccount}
        assert set(schema.objects(spatial, RDFS.domain)) == {EFFO.SpatialResearchAccount}
        assert set(schema.objects(resource, RDFS.range)) == {target_class}
        assert set(schema.objects(spatial, RDFS.range)) == {target_class}


def test_research_queries_share_roles_without_changing_types_or_claim_stance(
    schema_for, repository_root, materialise_roles,
):
    records = research_records()
    before = materialise_roles(schema_for(*OWNING_MODULES), records)
    after = materialise_roles(schema_for(MAPPING), records)

    for role, expected in QUERY_RESULTS.items():
        baseline = expected if role == EFFO.hasDocumentarySource else {
            pair for pair in expected if pair[0] == CASE.generic
        }
        assert query_role(before, role) == baseline
        assert query_role(after, role) == expected

    endpoints = {node for node in records.all_nodes() if str(node).startswith(str(CASE))}
    for endpoint in endpoints:
        assert set(after.objects(endpoint, RDF.type)) == set(before.objects(endpoint, RDF.type)), endpoint

    assert (CASE.resource, RDF.type, EFFO.ResourceResearchAccount) in after
    assert (CASE.spatial, RDF.type, EFFO.SpatialResearchAccount) in after
    assert {EFFO.ResourceResearchAccount, EFFO.SpatialResearchAccount}.isdisjoint(
        after.objects(CASE.generic, RDF.type)
    )
    for resource, spatial, _ in SHARED_ROLES.values():
        for role in (resource, spatial):
            assert not list(after.objects(CASE.generic, role))
            assert query_role(after, role) == query_role(before, role) == query_role(records, role)

    for account, source_slot, related in (
        (CASE.resource, EFFO.resourceResearchSource, CASE.relatedResourceMaterial),
        (CASE.spatial, EFFO.spatialResearchSource, CASE.relatedSpatialMaterial),
    ):
        assert set(after.objects(account, source_slot)) == {related}
        assert (account, EFFO.hasDocumentarySource, related) not in after
        assert (related, RDF.type, EFFO.SourceVersion) in after

    for predicate in (EFFO.assertsContent, EFFO.stance, EFFO.reviewStatus, EFFO.hasProvenance):
        assert set(after.subject_objects(predicate)) == set(records.subject_objects(predicate))
    assert (CASE.riverBasin, CASE.reducesAllocation, CASE.forecastAllocation) not in after

    shapes = Graph().parse(repository_root / "constraints/provenance.ttl", format="turtle")
    for status, expected in ((EFFO.Candidate, True), (EFFO.Unknown, False)):
        reports = []
        for dataset in (before, after):
            dataset.set((CASE.recordedAssertion, EFFO.reviewStatus, status))
            conforms, report, details = validate(dataset, shacl_graph=shapes, inference="none", advanced=True)
            assert conforms == expected, details
            results = set(report.subjects(RDF.type, SH.ValidationResult))
            assert {report.value(node, SH.focusNode) for node in results} == (
                set() if expected else {CASE.recordedAssertion}
            )
            reports.append(report)
        assert isomorphic(*reports)
