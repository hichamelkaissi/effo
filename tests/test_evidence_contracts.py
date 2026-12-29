import pytest
from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, SH, XSD


EFFO = Namespace("https://w3id.org/effo/")
RECORD = Namespace("urn:effo:recorded-evidence:example:")
REVIEW = Namespace("urn:effo:contextual-applicability-review:")
SUPPORT = Namespace("urn:effo:supported-transfer-asserted-evidence:")
GROUNDS = Namespace("urn:effo:contextual-review-recorded-grounds:")


def parse(body):
    return Graph().parse(data="""
        @prefix e: <https://w3id.org/effo/> .
        @prefix x: <urn:effo:recorded-evidence:example:> .
        @prefix a: <urn:effo:empirical-adoption:> .
        @prefix r: <urn:effo:contextual-applicability-review:> .
    """ + body, format="turtle")


def profile(root, name):
    return Graph().parse(root / f"constraints/profiles/epistemology/{name}.ttl", format="turtle")


def issue(graph, shapes, focus, shape):
    passed, report, message = validate(graph, shacl_graph=shapes, inference="none", advanced=True)
    assert not passed, message
    assert {
        (report.value(node, SH.focusNode), report.value(node, SH.sourceShape))
        for node in report.subjects(RDF.type, SH.ValidationResult)
    } == {(focus, shape)}, message


def test_assumption_source_is_checked_before_domain_inference(repository_root, schema_for):
    shapes = profile(repository_root, "documentary-source-role-review")
    asserted = parse("""
        x:review a e:RegulatoryApplicabilityAssessment ; e:hasDocumentarySource x:edition .
        x:edition a e:SourceVersion .
    """)
    assert validate(asserted, shacl_graph=shapes, inference="none", advanced=True)[0]
    asserted.remove((RECORD.review, EFFO.hasDocumentarySource, RECORD.edition))
    asserted.add((RECORD.review, EFFO.assessmentSource, RECORD.edition))
    issue(asserted, shapes, RECORD.review, EFFO.AssumptionAssessmentSourceRoleShape)

    schema = schema_for("ontology/profiles/effo-epistemic-evaluation-context.ttl")
    materialised = asserted + Graph()
    materialised += schema.triples((EFFO.assessmentSource, RDFS.domain, None))
    DeductiveClosure(RDFS_Semantics).expand(materialised)
    assert (RECORD.review, RDF.type, EFFO.AssumptionAssessment) in materialised
    assert validate(materialised, shacl_graph=shapes, inference="none", advanced=True)[0]

    asserted.add((RECORD.review, RDF.type, EFFO.AssumptionAssessment))
    assert validate(asserted, shacl_graph=shapes, inference="none", advanced=True)[0]


@pytest.mark.parametrize("corruption", ["target-untyped", "edition-untyped", "circular", "conflicting-warrant"])
def test_supported_transfer_requires_qualified_non_circular_witnesses(corruption, repository_root):
    shapes = profile(repository_root, "supported-transfer-asserted-evidence")
    asserted = parse("""
        x:review a e:ContextTransferAssessment ; e:empiricalTransferStatus "supported" ;
            a:targetProposition x:claim ; e:epistemicContext x:context ; e:empiricalTransferPremise x:premise ;
            e:empiricalTransferWarrant x:warrant ; e:hasEvidence x:evidence .
        x:warrant a e:GuardianInferenceWarrant ; e:guardianWarrantConclusion x:claim ;
            e:guardianWarrantContext x:context ; e:guardianWarrantPremise x:premise ;
            e:guardianWarrantDisposition "supported" ; e:guardianWarrantEvidence x:evidence .
        x:context a e:EpistemicEvaluationContext .
        x:claim a e:Proposition . x:premise a e:Proposition .
        x:evidence a e:EvidenceItem ; e:evidenceSource x:edition . x:edition a e:SourceVersion .
    """)
    # RDFLib distinguishes a simple literal from explicit xsd:string in term joins.
    for node, predicate in ((RECORD.review, EFFO.empiricalTransferStatus), (RECORD.warrant, EFFO.guardianWarrantDisposition)):
        asserted.set((node, predicate, Literal("supported", datatype=XSD.string)))
    assert validate(asserted, shacl_graph=shapes, inference="none", advanced=True)[0]
    if corruption == "target-untyped":
        asserted.remove((RECORD.claim, RDF.type, EFFO.Proposition))
    elif corruption == "edition-untyped":
        asserted.remove((RECORD.edition, RDF.type, EFFO.SourceVersion))
    elif corruption == "circular":
        asserted.add((RECORD.warrant, EFFO.guardianWarrantPremise, RECORD.claim))
    else:
        asserted.add((RECORD.warrant, EFFO.guardianWarrantConclusion, RECORD.premise))
    issue(asserted, shapes, RECORD.review, SUPPORT.SupportedAdoptionTypedWitnessShape)


def test_new_support_can_share_a_source_but_not_challenged_evidence(repository_root):
    shapes = profile(repository_root, "contextual-review-recorded-grounds")
    asserted = parse("""
        @prefix dt: <http://www.w3.org/2001/XMLSchema#> .
        x:review a r:ContextApplicationReview ;
            r:reviewOutcome "ready-for-human-review"^^dt:string ;
            r:transferDisposition "challenged"^^dt:string ; r:independentDisposition "supported"^^dt:string ;
            r:targetWarrant x:newWarrant ; r:transferWarrant x:oldWarrant .
        x:oldWarrant r:premiseWarrant x:intermediateWarrant .
        x:intermediateWarrant e:guardianWarrantEvidence x:oldObservation .
        x:newWarrant e:guardianWarrantEvidence x:newObservation .
        x:oldObservation a e:EvidenceItem ; e:evidenceSource x:edition .
        x:newObservation a e:EvidenceItem ; e:evidenceSource x:edition .
    """)
    assert validate(asserted, shacl_graph=shapes, inference="none", advanced=True)[0]
    asserted.set((RECORD.newWarrant, EFFO.guardianWarrantEvidence, RECORD.oldObservation))
    issue(asserted, shapes, RECORD.review, GROUNDS.IndependentRecordedEvidenceShape)
