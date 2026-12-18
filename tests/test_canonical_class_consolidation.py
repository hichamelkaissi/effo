"""Class naming and shared regulatory applicability vocabulary acceptance."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
from rdflib.compare import isomorphic
from scripts.ief1_competency import closure
from scripts.ontology_consolidation_v1 import canonical_iri

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:class-consolidation:')
CORE = 'ontology/core/rights-obligations.ttl'
BE = 'ontology/domains/behavioural-economics/behavioural-economics-finance-policy.ttl'
IO = 'ontology/domains/industrial-organisation/industrial-organisation-competition-policy.ttl'
ARCHIVE = 'docs/validation/archive/class-consolidation-v1/'


def test_all_active_classes_have_labels_and_definitions():
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        graph = Graph().parse(path, format='turtle')
        for term in graph.subjects(RDF.type, OWL.Class):
            if str(term).startswith(str(E)):
                assert any(str(x).strip() for x in graph.objects(term, RDFS.label)), (path, term)
                assert any(str(x).strip() for x in graph.objects(term, RDFS.comment)), (path, term)


def test_regulatory_consolidation_preserves_non_annotation_axioms():
    old, new = Graph(), Graph()
    for path in (CORE, BE, IO):
        old.parse(ROOT / (ARCHIVE + path + '.txt'), format='turtle')
        new.parse(ROOT / path, format='turtle')
    rename = {E.RegulatoryRuleApplicabilityAssessment: E.RegulatoryApplicabilityAssessment,
              E.regulatoryRuleApplicabilityAssessmentClaim: E.regulatoryAssessmentClaim}
    expected, actual = Graph(), Graph()
    for t in old:
        if t[1] not in (RDFS.label, RDFS.comment, OWL.versionIRI):
            expected.add(tuple(canonical_iri(ROOT, rename.get(n, n)) if isinstance(n, URIRef) else n for n in t))
    expected.add((E.regulatoryAssessmentSourceVersion, RDF.type, OWL.ObjectProperty))
    expected.add((E.regulatoryAssessmentSourceVersion, RDFS.domain, E.RegulatoryApplicabilityAssessment))
    expected.add((E.regulatoryAssessmentSourceVersion, RDFS.range, E.SourceVersion))
    for t in new:
        if t[1] not in (RDFS.label, RDFS.comment, OWL.versionIRI):
            actual.add(t)
    assert isomorphic(expected, actual)


def test_canonical_assessment_is_reusable_without_specialist_modules():
    core = Graph().parse(ROOT / CORE, format='turtle')
    assert (E.RegulatoryApplicabilityAssessment, RDF.type, OWL.Class) in core
    assert (E.RegulatoryApplicabilityAssessment, RDFS.subClassOf, E.InformationContent) in core
    data = Graph()
    for record, context in ((H.reviewA,H.contextA),(H.reviewB,H.contextB)):
        data.add((record, E.regulatoryAssessmentRule, H.rule))
        data.add((record, E.regulatoryAssessmentContext, context))
        data.add((record, E.regulatoryAssessmentClaim, H.claim))
    data.add((H.reviewA, E.regulatoryRuleApplicabilityAssessmentLegalText, H.text))
    data.add((H.reviewA, E.regulatoryRuleApplicabilityAssessmentJurisdiction, H.jurisdictionA))
    data.add((H.reviewB, E.regulatoryRuleApplicabilityAssessmentJurisdiction, H.jurisdictionB))
    data.add((H.reviewB, E.regulatoryAssessmentSourceVersion, H.sourceVersion))
    result = closure(core, data)
    for record in (H.reviewA,H.reviewB):
        assert (record, RDF.type, E.RegulatoryApplicabilityAssessment) in result
        assert (record, RDF.type, E.InformationContent) in result
        assert (record, RDF.type, E.LegalApplicabilityRecord) not in result
        assert (record, RDF.type, E.LegalEnforceabilityAssessment) not in result
    assert (H.claim, RDF.type, E.Proposition) in result
    assert (H.rule, RDF.type, E.InstitutionalRule) in result
    assert (H.text, RDF.type, E.LegalRuleText) in result
    assert (H.text, RDF.type, E.InstitutionalRule) not in result
    assert (H.sourceVersion, RDF.type, E.SourceVersion) in result
    assert (H.sourceVersion, RDF.type, E.LegalRuleText) not in result
    assert (H.reviewA, OWL.sameAs, H.reviewB) not in result
    assert (H.reviewA, E.regulatoryRuleApplicabilityAssessmentJurisdiction, H.jurisdictionB) not in result


def test_epistemic_evaluation_imports_its_referenced_types_directly():
    graph = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl', format='turtle')
    ontology = URIRef(str(E) + 'ontology/epistemic-evaluation')
    assert (ontology, OWL.imports, URIRef(str(E) + 'ontology/context')) in graph
    context = Graph().parse(ROOT / 'ontology/foundations/context.ttl', format='turtle')
    for name in ('EvidenceItem','ModelSpecification','SourceVersion'):
        assert (E[name], RDF.type, OWL.Class) in context
