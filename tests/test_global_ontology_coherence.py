"""Repository-wide exact-IRI audit and regressions for formerly colliding property domains.

These checks assert bounded RDFS consequences. They do not claim that absence
from a finite graph disproves a real-world event or establishes OWL 2 DL non-entailment.
Independent OWL acceptance remains the responsibility of the existing CI job.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from scripts.check_ontology_coherence import audit

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
CORE_MECHANISMS = "ontology/core/decisions.ttl"
MARKET = "ontology/domains/market-microstructure/market-mechanisms.ttl"
CORE_RISK = "ontology/core/financial-instruments.ttl"
RISK = "ontology/domains/risk-management/risk-situations.ttl"


def _load(path):
    return Graph().parse(ROOT / path, format="turtle")


@pytest.fixture(scope="module")
def schema():
    graph = Graph()
    for path in (CORE_MECHANISMS, MARKET, CORE_RISK, RISK):
        graph += _load(path)
    return graph


def test_no_accidental_redeclarations_across_all_ontology_modules():
    result = audit(ROOT)
    assert result["ontology_files"] > 200
    assert result["duplicate_term_declarations"] == []
    assert result["property_kind_conflicts"] == []
    assert result["class_datatype_conflicts"] == []
    assert result["unresolved_imports"] == []
    assert result["closure_declaration_review"] == []
    assert result["historical_closure_exceptions"] == []


def test_duplicate_declaration_checker_rejects_same_iri_twice(tmp_path):
    a = tmp_path / "ontology" / "core"
    b = tmp_path / "ontology" / "domains"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    term = """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
e:Shared a owl:ObjectProperty .
"""
    (a / "first.ttl").write_text(term, encoding="utf-8")
    (b / "second.ttl").write_text(term, encoding="utf-8")
    found = audit(tmp_path)["duplicate_term_declarations"]
    assert found == [{"iri": str(E.Shared), "kind": "object_property",
                      "modules": ["ontology/core/first.ttl", "ontology/domains/second.ttl"]}]


@pytest.mark.parametrize("property_name,expected_domain,not_expected,expected_range", [
    ("mechanismContext", "EconomicMechanismRecord", "MarketMechanismSpecification", "Context"),
    ("marketMechanismContext", "MarketMechanismSpecification", "EconomicMechanismRecord", "Context"),
    ("riskOutcome", "FinancialRiskEstimate", "RiskSituationSpecification", "Proposition"),
    ("riskSituationOutcome", "RiskSituationSpecification", "FinancialRiskEstimate", "Proposition"),
    ("riskHorizon", "FinancialRiskEstimate", "RiskSituationSpecification", "TemporalContext"),
    ("riskSituationHorizon", "RiskSituationSpecification", "FinancialRiskEstimate", "TemporalContext"),
])
def test_each_contextual_property_has_exactly_one_intended_domain_and_range(
    schema, property_name, expected_domain, not_expected, expected_range
):
    prop = E[property_name]
    assert (prop, RDF.type, OWL.ObjectProperty) in schema
    assert set(schema.objects(prop, RDFS.domain)) == {E[expected_domain]}
    assert set(schema.objects(prop, RDFS.range)) == {E[expected_range]}
    assert (prop, RDFS.domain, E[not_expected]) not in schema
    assert not list(schema.objects(prop, OWL.equivalentProperty))


@pytest.mark.parametrize("a,b", [
    ("mechanismContext", "marketMechanismContext"),
    ("riskOutcome", "riskSituationOutcome"),
    ("riskHorizon", "riskSituationHorizon"),
])
def test_no_unsafe_property_equivalence_or_subproperty_bridge(schema, a, b):
    for left, right in ((E[a], E[b]), (E[b], E[a])):
        assert (left, RDFS.subPropertyOf, right) not in schema
        assert (left, OWL.equivalentProperty, right) not in schema
        assert (left, OWL.sameAs, right) not in schema


def _bounded_rdfs_type_closure(schema: Graph, prop: URIRef):
    """Use positive RDFS domain/range and subclass rules only."""
    subject, obj = URIRef("urn:effo:audit:subject"), URIRef("urn:effo:audit:object")
    inferred = set()
    for domain in schema.objects(prop, RDFS.domain):
        inferred.add((subject, domain))
    for range_ in schema.objects(prop, RDFS.range):
        inferred.add((obj, range_))
    pending = list(inferred)
    while pending:
        node, cls = pending.pop()
        for superclass in schema.objects(cls, RDFS.subClassOf):
            triple = (node, superclass)
            if triple not in inferred:
                inferred.add(triple)
                pending.append(triple)
    return subject, obj, inferred


@pytest.mark.parametrize("property_name,expected,excluded,range_name", [
    ("mechanismContext", "EconomicMechanismRecord", "MarketMechanismSpecification", "Context"),
    ("marketMechanismContext", "MarketMechanismSpecification", "EconomicMechanismRecord", "Context"),
    ("riskOutcome", "FinancialRiskEstimate", "RiskSituationSpecification", "Proposition"),
    ("riskSituationOutcome", "RiskSituationSpecification", "FinancialRiskEstimate", "Proposition"),
    ("riskHorizon", "FinancialRiskEstimate", "RiskSituationSpecification", "TemporalContext"),
    ("riskSituationHorizon", "RiskSituationSpecification", "FinancialRiskEstimate", "TemporalContext"),
])
def test_positive_rdfs_inference_without_cross_domain_misclassification(
    schema, property_name, expected, excluded, range_name
):
    subject, obj, types = _bounded_rdfs_type_closure(schema, E[property_name])
    assert (subject, E[expected]) in types
    assert (subject, E[excluded]) not in types
    assert (obj, E[range_name]) in types
    assert (subject, E.PaymentActivity) not in types
    assert (subject, E.SettlementActivity) not in types


def test_mixed_market_microstructure_fixture_preserves_two_mechanism_senses():
    data = _load("tests/fixtures/domains/market-microstructure/mm6_financial.ttl")
    F = Namespace("urn:effo:mm6:financial:")
    assert (F.mechanismLit, E.marketMechanismContext, F.contextLit) in data
    assert (F.mechanismDealer, E.marketMechanismContext, F.contextDealer) in data
    assert (F.pricingTheory, E.mechanismContext, F.contextLit) in data
    assert (F.pricingTheory, E.marketMechanismContext, F.contextLit) not in data

def test_unseen_market_fixture_uses_scoped_market_mechanism_context():
    data = _load("tests/fixtures/domains/market-microstructure/mm6_unseen.ttl")
    U = Namespace("urn:effo:mm6:unseen:")
    assert (U.mechanismA, E.marketMechanismContext, U.contextA) in data
    assert (U.mechanismB, E.marketMechanismContext, U.contextB) in data
    assert (U.mechanismA, E.mechanismContext, U.contextA) not in data
    assert (U.mechanismB, E.mechanismContext, U.contextB) not in data


def test_a1_structural_diagnostics(tmp_path):
    folder = tmp_path / "ontology"
    folder.mkdir()
    (folder / "a.ttl").write_text("""
@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
e:A a owl:Class, owl:NamedIndividual ; rdfs:label "Example"@en ; rdfs:subClassOf e:B .
e:B a owl:Class ; rdfs:label "example"@fr ; rdfs:subClassOf e:A .
e:C a owl:Class ; rdfs:label "EXAMPLE"@en .
e:Bad a owl:ObjectProperty, owl:AnnotationProperty .
e:BadType a owl:Class, rdfs:Datatype .
e:p a owl:ObjectProperty ; rdfs:domain e:A ; rdfs:range e:A, e:B .
e:q a owl:ObjectProperty ; rdfs:subPropertyOf e:p ; rdfs:domain e:C .
e:r a owl:ObjectProperty ; rdfs:subPropertyOf e:s .
e:s a owl:ObjectProperty ; rdfs:subPropertyOf e:r .
""", encoding="utf-8")
    result = audit(tmp_path)
    assert [v["iri"] for v in result["property_kind_conflicts"]] == [str(E.Bad)]
    assert [v["iri"] for v in result["class_datatype_conflicts"]] == [str(E.BadType)]
    assert result["named_class_cycles_review"] == [[str(E.A), str(E.B)]]
    assert result["named_property_cycles_review"] == [[str(E.r), str(E.s)]]
    assert result["shared_labels_review"] == [
        {"label": "example", "language": "en", "iris": [str(E.A), str(E.C)]}]
    assert result["multiple_property_ranges_review"] == [
        {"iri": str(E.p), "ranges": [str(E.A), str(E.B)]}]
    assert result["inherited_property_signatures_review"] == [
        {"iri": str(E.q), "domains": [str(E.A), str(E.C)],
         "ranges": [str(E.A), str(E.B)]}]
    assert result["closure_declaration_review"] == []


def test_a1_import_closure_does_not_forbid_interdisciplinary_reuse(tmp_path):
    folder = tmp_path / "ontology"
    folder.mkdir()
    prefixes = """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""
    (folder / "b.ttl").write_text(prefixes + """
e:ontologyB a owl:Ontology ; owl:versionIRI e:versionB .
e:Shared a owl:Class .
""", encoding="utf-8")
    a = folder / "a.ttl"
    content = "e:ontologyA a owl:Ontology .\ne:Local a owl:Class ; rdfs:subClassOf e:Shared ."
    a.write_text(prefixes + content, encoding="utf-8")
    assert audit(tmp_path)["closure_declaration_review"] == [
        {"module": "ontology/a.ttl", "iri": str(E.Shared), "expected_kind": "class"}]
    a.write_text(prefixes + content + "\ne:ontologyA owl:imports e:versionB .", encoding="utf-8")
    assert audit(tmp_path)["closure_declaration_review"] == []
    assert audit(tmp_path)["unresolved_imports"] == []
    a.write_text(prefixes + content + "\ne:ontologyA owl:imports e:missing .", encoding="utf-8")
    assert audit(tmp_path)["unresolved_imports"] == [
        {"module": "ontology/a.ttl", "import": str(E.missing)}]


def test_a1_repaired_modules_import_canonical_dependencies():
    cases = (
        ("ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-pensions-longevity.ttl",
         "ontology/domains/actuarial-finance-insurance-life-contingencies"),
        ("ontology/profiles/effo-epistemic-evaluation-context.ttl",
         "ontology/context"),
        ("ontology/profiles/effo-epistemic-evaluation-context.ttl",
         "ontology/epistemic-evaluation"),
    )
    for path, dependency in cases:
        graph = _load(path)
        ontology = next(graph.subjects(RDF.type, OWL.Ontology))
        assert (ontology, OWL.imports, E[dependency]) in graph


def test_a1_historical_exception_requires_exact_bytes_and_complete_profile(tmp_path):
    from shutil import copyfile
    from scripts.ontology_consolidation_v1 import historical_bytes
    paths = (
        "ontology/extensions/epistemology/epistemic-evaluation.ttl",
        "ontology/profiles/effo-epistemic-evaluation-context.ttl",
        "ontology/foundations/context.ttl",
        "ontology/foundations/epistemology.ttl",
        "ontology/foundations/relation.ttl",
        "ontology/foundations/entity.ttl",
    )
    for path in paths:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if path == paths[0]:
            target.write_bytes(historical_bytes(ROOT, path))
        else:
            copyfile(ROOT / path, target)
    assert len(audit(tmp_path)["historical_closure_exceptions"]) == 3
    profile = tmp_path / paths[1]
    original = profile.read_text(encoding="utf-8")
    profile.write_text(original.replace(
        ", <https://w3id.org/effo/ontology/context>", ""), encoding="utf-8")
    report = audit(tmp_path)
    assert report["historical_closure_exceptions"] == []
    assert len(report["closure_declaration_review"]) >= 3
    profile.write_text(original, encoding="utf-8")
    historical = tmp_path / paths[0]
    with historical.open("a", encoding="utf-8") as stream:
        stream.write("\n# unreviewed change\n")
    report = audit(tmp_path)
    assert report["historical_closure_exceptions"] == []
    assert len(report["closure_declaration_review"]) >= 3


def test_a14_named_signature_analysis_distinguishes_subsumption_from_unknown():
    from scripts.check_ontology_coherence import classify_named_signature
    edges = {"Child": {"Parent"}, "Grandchild": {"Child"}}
    assert classify_named_signature({"Grandchild", "Parent"}, edges, set())["status"] == "single_or_subsumed"
    assert classify_named_signature({"Child", "Other"}, edges, set())["status"] == "intersection_review"
    result = classify_named_signature({"Grandchild", "Other"}, edges,
                                      {frozenset(("Parent", "Other"))})
    assert result["status"] == "explicit_disjointness_conflict"
    assert result["disjoint_witnesses"] == [["Other", "Parent"]]


def test_a14_optional_alignment_does_not_leak_into_unselected_closure(tmp_path):
    folder = tmp_path / "ontology"
    folder.mkdir()
    prefixes = """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""
    (folder / "base.ttl").write_text(prefixes + """
e:Base a owl:Ontology .
e:A a owl:Class .
e:B a owl:Class ; rdfs:subClassOf e:A .
e:p a owl:ObjectProperty ; rdfs:domain e:A .
e:q a owl:ObjectProperty ; rdfs:domain e:B .
""", encoding="utf-8")
    (folder / "profile.ttl").write_text(prefixes + """
e:Profile a owl:Ontology ; owl:imports e:Base .
e:q rdfs:subPropertyOf e:p .
""", encoding="utf-8")
    result = audit(tmp_path)["inherited_signature_classification"]
    assert len(result) == 1
    assert result[0]["status"] == "subsumed_in_observed_closures"
    assert [c["entry_point"] for c in result[0]["contexts"]] == ["ontology/profile.ttl"]


def test_a22_pattern_discovery_includes_different_labels_without_mapping(tmp_path):
    folder = tmp_path / "ontology" / "domains"
    prefixes = """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""
    for area, name, label in (("alpha", "alphaAssessmentContext", "evaluation setting"),
                              ("beta", "betaAssessmentContext", "comparison scope")):
        path = folder / area / "module.ttl"
        path.parent.mkdir(parents=True)
        path.write_text(prefixes + f"""
e:{name} a owl:ObjectProperty ; rdfs:label "{label}"@en ;
  rdfs:domain e:Record ; rdfs:range e:Context .
""", encoding="utf-8")
    report = audit(tmp_path)["semantic_pattern_discovery"]
    assert report["object_properties_examined"] == 2
    assert len(report["cross_area_exact_signature_groups"]) == 1
    assert any(g["suffix"] == "assessment context"
               for g in report["cross_area_lexical_families"])
    assert report["cross_area_existing_superproperty_groups"] == []
    assert all(not item["named_superproperties_union_review"] for item in report["inventory"])


def test_a22_pattern_inventory_accounts_for_all_object_properties():
    result = audit(ROOT)
    report = result["semantic_pattern_discovery"]
    assert report["object_properties_examined"] == result["entity_kind_counts"]["object_property"]
    assert len({item["iri"] for item in report["inventory"]}) == report["object_properties_examined"]


@pytest.fixture(scope="module")
def a3_named_schema():
    """All local TBox modules, a deliberately conservative union for leakage screening."""
    graph = Graph()
    for path in sorted((ROOT / "ontology").rglob("*.ttl")):
        graph.parse(path, format="turtle")
    return graph


def _a3_named_closure(schema, data):
    """Finite positive fragment: named subclass/subproperty/equivalence, inverse,
    domains/ranges and named property chains. No claim of full OWL reasoning.
    Only ABox facts are materialised; schema never becomes instance input.
    """
    from collections import defaultdict
    from rdflib.collection import Collection
    from scripts.check_ontology_coherence import reachable
    ce, pe, inv, ds, rs = (defaultdict(set) for _ in range(5))
    for predicate, edges, symmetric in (
        (RDFS.subClassOf, ce, False), (OWL.equivalentClass, ce, True),
        (RDFS.subPropertyOf, pe, False), (OWL.equivalentProperty, pe, True),
        (OWL.inverseOf, inv, True), (RDFS.domain, ds, False), (RDFS.range, rs, False),
    ):
        for a, b in schema.subject_objects(predicate):
            if isinstance(a, URIRef) and isinstance(b, URIRef):
                edges[a].add(b)
                if symmetric:
                    edges[b].add(a)
    chains = []
    for prop, head in schema.subject_objects(OWL.propertyChainAxiom):
        members = tuple(Collection(schema, head))
        if isinstance(prop, URIRef) and members and all(isinstance(m, URIRef) for m in members):
            chains.append((prop, members))
    for p in schema.subjects(RDF.type, OWL.TransitiveProperty):
        if isinstance(p, URIRef):
            chains.append((p, (p, p)))
    for p in schema.subjects(RDF.type, OWL.SymmetricProperty):
        if isinstance(p, URIRef):
            inv[p].add(p)
    facts = set(data)
    while True:
        more = set()
        by_p = defaultdict(set)
        for s, p, o in facts:
            by_p[p].add((s, o))
            if p == RDF.type:
                more.update((s, RDF.type, c) for c in reachable(o, ce))
                continue
            for q in reachable(p, pe):
                more.add((s, q, o))
                more.update((s, RDF.type, c) for c in ds[q])
                if isinstance(o, URIRef):
                    more.update((o, RDF.type, c) for c in rs[q])
                    more.update((o, inverse, s) for inverse in inv[q])
        for p, members in chains:
            pairs = by_p[members[0]].copy()
            for q in members[1:]:
                right = defaultdict(set)
                for a, b in by_p[q]:
                    right[a].add(b)
                pairs = {(a, c) for a, b in pairs for c in right[b]}
                if not pairs:
                    break
            more.update((a, p, b) for a, b in pairs)
        if more <= facts:
            return facts
        facts.update(more)


@pytest.mark.parametrize("predicate,subject_type,object_type,forbidden_subject,forbidden_object", [
    ("assertsContent", "AssertionRecord", "Proposition", ("Occurrence", "ScientificResult"), ("Occurrence", "AssertionRecord")),
    ("representationAbout", "InformationContent", "Entity", ("Occurrence", "AssertionRecord"), ()),
    ("representationProposition", "InformationContent", "Proposition", ("Occurrence", "AssertionRecord"), ("Occurrence",)),
    ("representationSource", "InformationContent", "SourceVersion", ("Occurrence", "AssertionRecord"), ("Proposition",)),
    ("guardianAuthAssertion", "GuardianRecordAuthentication", "AssertionRecord", ("Occurrence", "AssertionRecord"), ("Occurrence",)),
    ("guardianWarrantConclusion", "GuardianInferenceWarrant", "Proposition", ("AssertionRecord", "ScientificResult", "Occurrence"), ("Occurrence",)),
    ("guardianDispositionProposition", "GuardianEpistemicDisposition", "Proposition", ("AssertionRecord", "Occurrence"), ("Occurrence",)),
    ("guardianRevisionEarlier", "GuardianBeliefRevision", "GuardianEpistemicDisposition", ("Occurrence", "AssertionRecord"), ("Occurrence", "AssertionRecord")),
    ("hasEvidence", "EvidenceAssessment", "EvidenceItem", ("Occurrence", "AssertionRecord"), ("Occurrence",)),
    ("resultContent", "ScientificResult", "Proposition", ("AssertionRecord", "Occurrence"), ("Occurrence",)),
    ("specifiesModel", "ModelSpecification", "ScientificModel", ("ScientificModel", "Occurrence"), ("ModelSpecification", "Occurrence")),
])
def test_a31_named_epistemic_boundaries(a3_named_schema, predicate, subject_type, object_type,
                                       forbidden_subject, forbidden_object):
    d = Namespace("urn:effo:a31:boundary:")
    data = {(d.record, E[predicate], d.target)}
    facts = _a3_named_closure(a3_named_schema, data)
    assert (d.record, RDF.type, E[subject_type]) in facts
    assert (d.target, RDF.type, E[object_type]) in facts
    for node, excluded in ((d.record, forbidden_subject), (d.target, forbidden_object)):
        assert not {(node, RDF.type, E[c]) for c in excluded} & facts
    assert not {(s,p,o) for s,p,o in facts if p in (E.applicationPremise, E.representationDenotes)
                and (s,p,o) not in data}


def test_a31_named_screen_detects_indirect_semantic_leakage():
    d = Namespace("urn:effo:a31:mutation:")
    schema = Graph()
    schema.add((E.representationProposition, RDFS.subPropertyOf, d.intermediate))
    schema.add((d.intermediate, OWL.equivalentProperty, E.assertsContent))
    schema.add((E.assertsContent, RDFS.domain, E.AssertionRecord))
    schema.add((E.AssertionRecord, RDFS.subClassOf, E.InformationContent))
    facts = _a3_named_closure(schema, {(d.record, E.representationProposition, d.claim)})
    assert (d.record, E.assertsContent, d.claim) in facts
    assert (d.record, RDF.type, E.AssertionRecord) in facts
    from rdflib.collection import Collection
    from rdflib import BNode
    head = BNode()
    Collection(schema, head, [d.first, d.second])
    schema.add((E.applicationPremise, OWL.propertyChainAxiom, head))
    facts = _a3_named_closure(schema, {(d.app, d.first, d.link), (d.link, d.second, d.claim)})
    assert (d.app, E.applicationPremise, d.claim) in facts


@pytest.mark.parametrize("setting", ["bank_liquidity", "ecological_resilience", "unclassified_system"])
def test_a33_competing_models_and_scoped_adequacy(a3_named_schema, setting):
    """Same abstract competency across domains, including an unnamed model family."""
    from rdflib import Literal
    from scripts.scoped_conditional_reasoning import derive_model_results_with_trace
    d = Namespace("urn:effo:a33:" + setting + ":")
    g = Graph()
    # Two distinct model specifications explain the same candidate outcome
    # under different assumptions. Neither is globally preferred.
    for suffix in ("a", "b"):
        model, spec, app, rule = (d[k + suffix] for k in ("model", "spec", "app", "rule"))
        premise, context = d["assumption" + suffix], d["context" + suffix]
        for node, kind in ((model, E.ScientificModel), (spec, E.ModelSpecification),
                           (app, E.ModelApplication), (rule, E.ScopedInferenceRule),
                           (premise, E.Proposition), (context, E.Context)):
            g.add((node, RDF.type, kind))
        for triple in ((spec, E.specifiesModel, model), (app, E.usesSpecification, spec),
                       (app, E.applicationContext, context), (app, E.applicationRule, rule),
                       (rule, E.ruleSpecification, spec), (rule, E.ruleContext, context),
                       (rule, E.rulePremise, premise), (rule, E.ruleConclusion, d.outcome)):
            g.add(triple)
    g.add((d.outcome, RDF.type, E.Proposition))
    g.add((d.appa, E.applicationPremise, d.assumptiona))
    # Empirical review of one specification is a separately attributed record.
    g.add((d.review, RDF.type, E.EvidenceBearingAssessment))
    g.add((d.review, E.assessmentTarget, d.speca))
    g.add((d.review, E.epistemicContext, d.inquiry))
    g.add((d.review, E.hasEvidence, d.evidence))
    g.add((d.review, E.assessmentConclusion, E.Supports))
    g.add((d.inquiry, E.evaluationModel, d.speca))
    g.add((d.inquiry, E.evaluationQuestion, Literal("Adequate for the specified intended use?")))
    g.add((d.evidence, E.evidenceSource, d.source))
    g.add((d.comparison, E.comparisonBaseline, d.speca))
    g.add((d.comparison, E.comparisonTarget, d.specb))
    g.add((d.comparison, E.comparisonCondition, d.assumptiona))
    g.add((d.transfer, E.scopedGeneralisationAssessmentReviewModel, d.speca))
    g.add((d.transfer, E.scopedGeneralisationAssessmentSourceContext, d.contexta))
    g.add((d.transfer, E.scopedGeneralisationAssessmentTargetContext, d.contextb))
    g.add((d.transfer, E.scopedGeneralisationAssessmentProposedPremise, d.assumptionb))
    g.add((d.transfer, E.scopedGeneralisationAssessmentCandidateConclusion, d.outcome))
    g.add((d.transfer, E.scopedGeneralisationAssessmentAlternativeExplanation, d.alternative))
    original = set(g)
    facts = _a3_named_closure(a3_named_schema, original)
    assert original <= facts
    assert (d.transfer, E.representationProposition, d.alternative) in facts
    assert (d.review, RDF.type, E.EvidenceAssessment) in facts
    assert (d.comparison, RDF.type, E.ModelComparison) in facts
    assert (d.evidence, RDF.type, E.EvidenceItem) in facts
    assert (d.specb, RDF.type, E.ModelSpecification) in facts
    for triple in ((d.review, E.assessmentTarget, d.specb),
                   (d.appb, E.applicationPremise, d.assumptionb),
                   (d.transfer, E.assertsContent, d.outcome),
                   (d.transfer, RDF.type, E.ScientificResult),
                   (d.comparison, RDF.type, E.AssertionRecord),
                   (d.review, RDF.type, E.ScientificResult),
                   (d.speca, RDF.type, E.ScientificModel),
                   (d.specb, RDF.type, E.ScientificModel)):
        assert triple not in facts
    expanded = Graph()
    for triple in facts:
        expanded.add(triple)
    first = derive_model_results_with_trace(expanded)
    assert set(first.objects(None, E.resultApplication)) == {d.appa}
    assert set(first.objects(None, E.resultContent)) == {d.outcome}
    # Explicitly adopt the target assumption, independently of source review.
    expanded.add((d.appb, E.applicationPremise, d.assumptionb))
    second = derive_model_results_with_trace(expanded)
    assert set(second.objects(None, E.resultApplication)) == {d.appa, d.appb}
    assert set(second.objects(None, E.resultContent)) == {d.outcome}
    assert len(set(second.subjects(E.resultContent, d.outcome))) == 2
    assert not list(second.subjects(RDF.type, E.AssertionRecord))
    assert set(g) == original


@pytest.fixture(scope="module")
def a35_import_index():
    from collections import defaultdict
    graphs = {}
    owners = defaultdict(set)
    for path in sorted((ROOT / "ontology").rglob("*.ttl")):
        key = path.relative_to(ROOT).as_posix()
        g = _load(key)
        graphs[key] = g
        for iri in g.subjects(RDF.type, OWL.Ontology):
            owners[iri].add(key)
            for version in g.objects(iri, OWL.versionIRI):
                owners[version].add(key)
    return graphs, owners


def _a35_import_closure(index, entry):
    graphs, owners = index
    pending, seen = [entry], set()
    result = Graph()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        g = graphs[path]
        result += g
        for target in g.objects(None, OWL.imports):
            assert len(owners[target]) == 1, (path, target)
            pending.extend(owners[target])
    return result


@pytest.mark.parametrize("area,stem,predicate,domain", [
    ("actuarial-finance-insurance", "actuarial-finance-insurance", "actuarialDefeaterReviewClaim", "ActuarialDefeaterReview"),
    ("behavioural-economics", "behavioural-economics", "transferBridgePremise", "ContextTransferAssessment"),
    ("development-economics", "development-economics", "developmentConditionalReasoningAccountPremise", "DevelopmentConditionalReasoningAccount"),
    ("financial-mathematics", "financial-mathematics", "financialMathematicalInferenceWarrantReviewPremise", "FinancialMathematicalInferenceWarrantReview"),
    ("institutional-economics-economic-history", "institutional-economic-history", "institutionalCrossContextTransferAssessmentPremise", "InstitutionalCrossContextTransferAssessment"),
    ("industrial-organisation", "industrial-organisation", "industrialTransferAssessmentCandidateClaim", "IndustrialTransferAssessment"),
])
def test_a35_specialised_claims_do_not_become_adopted_premises(
        a35_import_index, a3_named_schema, area, stem, predicate, domain):
    from scripts.g2_external_generalisation import case_graph, case_namespace, actual_conclusions
    d = case_namespace("a35_" + area.replace("-", "_"))
    case = {
        "id": "a35_" + area.replace("-", "_"), "source_ids": [],
        "adopted_premises": ["input"],
        "rules": [{"id": "rule", "premises": ["input"], "conclusion": "output"}],
        "expected_new_conclusions": ["output"], "expected_not_entailed": ["world_fact"],
        "critical_premise": "input"
    }
    g, app = case_graph(case)
    g.remove((app, E.applicationPremise, d.input))
    g.add((d.review, E[predicate], d.input))
    # Join specialist and generic records on the very same proposition;
    # shared identity is intentional, shared evidential status is not.
    g.add((d.assessment, E.assessmentTarget, d.input))
    g.add((d.assessment, E.assessmentConclusion, E.Supports))
    g.add((d.assessment, E.hasEvidence, d.evidence))
    original = set(g)
    path = f"ontology/domains/{area}/{stem}-epistemic-generalisation.ttl"
    scoped = _a35_import_closure(a35_import_index, path)
    # The model-local reasoning module is explicitly selected for this test.
    scoped += _a35_import_closure(a35_import_index,
        "ontology/extensions/reasoning/scoped-conditional-inference.ttl")
    for schema in (scoped, a3_named_schema):
        facts = _a3_named_closure(schema, original)
        assert (d.review, RDF.type, E[domain]) in facts
        assert (d.input, RDF.type, E.Proposition) in facts
        assert (d.assessment, RDF.type, E.EvidenceAssessment) in facts
        assert (d.review, E.assertsContent, d.input) not in facts
        assert (d.review, RDF.type, E.AssertionRecord) not in facts
        assert (d.review, RDF.type, E.Occurrence) not in facts
        assert (app, E.applicationPremise, d.input) not in facts
        assert (d.assessment, E.assessmentTarget, d.output) not in facts
        expanded = Graph()
        for triple in facts:
            expanded.add(triple)
        assert actual_conclusions(case, expanded)[0] == set()
        expanded.add((app, E.applicationPremise, d.input))
        assert actual_conclusions(case, expanded)[0] == {"output"}
    assert set(g) == original


def test_a35_optional_bridge_preserves_epistemic_roles(a3_named_schema):
    import json
    spec = json.loads((ROOT / "registry/governance/representation-alignment-a2.json").read_text(encoding="utf-8"))
    bridge = _load(spec["bridge_file"])
    d = Namespace("urn:effo:a35:bridge:")
    data = set()
    expected = set()
    for i, entry in enumerate(spec["safe_alignments"]):
        s, o = d[f"record{i}"], d[f"value{i}"]
        data.add((s, E[entry["source"]], o))
        expected.add((s, E[entry["target"]], o))
    baseline = _a3_named_closure(a3_named_schema, data)
    aligned = _a3_named_closure(a3_named_schema + bridge, data)
    assert not expected & baseline
    assert expected <= aligned
    assert data <= aligned
    for facts in (baseline, aligned):
        assert not {t for t in facts - data if t[1] in (
            E.assertsContent, E.applicationPremise, E.representationDenotes, OWL.sameAs)}
        for s, _, _ in data:
            assert (s, RDF.type, E.AssertionRecord) not in facts
            assert (s, RDF.type, E.Occurrence) not in facts
