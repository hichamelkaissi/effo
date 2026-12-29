import pytest
from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, SH, XSD


E = Namespace("https://w3id.org/effo/")
EX = Namespace("urn:effo:composed-transfer:fixture:")
ADOPT = Namespace("urn:effo:empirical-adoption:")
SUPPORT = Namespace("urn:effo:supported-transfer-asserted-evidence:")


@pytest.fixture
def transfer_profiles(repository_root):
    constraints = repository_root / "constraints"
    base = Graph().parse(
        constraints / "extensions/epistemology/epistemic-evaluation.ttl", format="turtle",
    )
    overlay = Graph().parse(
        constraints / "profiles/epistemology/supported-transfer-asserted-evidence.ttl",
        format="turtle",
    )
    return base, base + overlay


@pytest.fixture
def supported_transfer():
    return Graph().parse(
        data="""
            @prefix e: <https://w3id.org/effo/> .
            @prefix ex: <urn:effo:composed-transfer:fixture:> .
            @prefix adopt: <urn:effo:empirical-adoption:> .
            @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
            ex:review a e:ContextTransferAssessment ;
                e:empiricalTransferStatus "supported"^^xsd:string ;
                adopt:targetProposition ex:target ;
                e:epistemicContext ex:context ;
                e:empiricalTransferPremise ex:premise ;
                e:transferBridgePremise ex:bridge ;
                e:empiricalTransferWarrant ex:warrant ;
                e:hasEvidence ex:item .
            ex:context a e:EpistemicEvaluationContext ;
                e:evaluationQuestion "Does the relation travel to the new population?"^^xsd:string .
            ex:target a e:Proposition .
            ex:premise a e:Proposition .
            ex:bridge a e:Proposition .
            ex:warrant a e:GuardianInferenceWarrant ;
                e:guardianWarrantConclusion ex:target ;
                e:guardianWarrantContext ex:context ;
                e:guardianWarrantPremise ex:premise, ex:bridge ;
                e:guardianWarrantEvidence ex:item ;
                e:guardianWarrantDisposition "supported"^^xsd:string .
            ex:item a e:EvidenceItem ; e:evidenceSource ex:edition .
            ex:edition a e:SourceVersion .
        """,
        format="turtle",
    )


def validate_asserted(graph, shapes):
    return validate(graph, shacl_graph=shapes, inference="none", advanced=True)


def assert_witness_violation(graph, shapes):
    conforms, report, text = validate_asserted(graph, shapes)
    assert not conforms, text
    assert {
        (
            report.value(node, SH.focusNode),
            report.value(node, SH.sourceShape),
            report.value(node, SH.sourceConstraintComponent),
        )
        for node in report.subjects(RDF.type, SH.ValidationResult)
    } == {
        (EX.review, SUPPORT.SupportedAdoptionTypedWitnessShape, SH.SPARQLConstraintComponent),
    }, text


def test_composed_profile_accepts_fully_typed_transfer_and_unresolved_record(
    supported_transfer, transfer_profiles,
):
    _, composed = transfer_profiles
    unresolved = Graph().add(
        (EX.review, E.empiricalTransferStatus, Literal("unresolved", datatype=XSD.string)),
    )
    for graph in (supported_transfer, unresolved):
        conforms, report, text = validate_asserted(graph, composed)
        assert conforms, text
        assert not set(report.subjects(RDF.type, SH.ValidationResult)), text


def test_composed_profile_rejects_witness_free_plain_supported_status(transfer_profiles):
    _, composed = transfer_profiles
    data = Graph().add((EX.review, E.empiricalTransferStatus, Literal("supported")))
    # The composed gate must fail whether the engine rejects the status term or
    # recognises it as supported and requires the corresponding witness.
    conforms, report, text = validate_asserted(data, composed)
    assert not conforms, text
    assert any(
        (result, SH.focusNode, EX.review) in report
        and (
            (result, SH.resultPath, E.empiricalTransferStatus) in report
            or report.value(result, SH.sourceShape)
            in (E.EmpiricalTransferAdoptionShape, SUPPORT.SupportedAdoptionTypedWitnessShape)
        )
        for result in report.subjects(RDF.type, SH.ValidationResult)
    ), text


def test_composed_profile_rejects_warrant_reusing_its_own_conclusion(
    supported_transfer, transfer_profiles,
):
    base, composed = transfer_profiles
    supported_transfer.add((EX.warrant, E.guardianWarrantPremise, EX.target))
    assert validate_asserted(supported_transfer, base)[0]
    assert_witness_violation(supported_transfer, composed)


def test_asserted_transfer_checks_run_before_range_typing(
    supported_transfer, transfer_profiles, schema_for,
):
    base, composed = transfer_profiles
    supported_transfer.remove((EX.edition, RDF.type, E.SourceVersion))
    assert validate_asserted(supported_transfer, base)[0]
    assert_witness_violation(supported_transfer, composed)
    assert (EX.edition, RDF.type, E.SourceVersion) not in supported_transfer

    # Isolate range materialisation from the live schema in a second graph.
    schema = schema_for("ontology/profiles/effo-epistemic-evaluation-context.ttl")
    materialised = supported_transfer + Graph()
    materialised += schema.triples((E.evidenceSource, RDFS.range, None))
    DeductiveClosure(RDFS_Semantics).expand(materialised)
    assert (EX.edition, RDF.type, E.SourceVersion) in materialised
    assert validate_asserted(materialised, composed)[0]


def test_query_rollup_leaves_the_asserted_evidence_path_in_force(
    supported_transfer, transfer_profiles, schema_for, materialise_roles,
):
    _, composed = transfer_profiles
    assert validate_asserted(supported_transfer, composed)[0]
    asserted_link = (EX.review, E.hasEvidence, EX.item)
    specialised_link = (EX.review, E.financialClaimTransferAssessmentEvidence, EX.item)
    supported_transfer.remove(asserted_link)
    supported_transfer.add(specialised_link)
    conforms, report, detail = validate_asserted(supported_transfer, composed)
    assert not conforms, detail
    results = set(report.subjects(RDF.type, SH.ValidationResult))
    assert {report.value(node, SH.focusNode) for node in results} == {EX.review}, detail
    assert {report.value(node, SH.sourceShape) for node in results} == {
        E.EmpiricalTransferAdoptionShape,
        SUPPORT.SupportedAdoptionTypedWitnessShape,
    }, detail

    schema = schema_for("ontology/profiles/effo-shared-knowledge-graph-queries.ttl")
    query_view = materialise_roles(schema, supported_transfer)
    assert asserted_link not in supported_transfer
    assert asserted_link in query_view
    assert specialised_link in query_view
