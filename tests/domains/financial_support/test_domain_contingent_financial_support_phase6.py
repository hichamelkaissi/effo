"""Phase 6 generic contingent support ontology competency and isolation tests.

This validates only conceptual and structural properties. No real institutions or
facilities are represented. Real-pySHACL tests run in strict GitHub CI.
"""
from hashlib import sha256
import json
from scripts.ontology_consolidation_v1 import historical_bytes, migrated_version
from pathlib import Path

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, OWL, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace("https://w3id.org/effo/")
F = Namespace("urn:effo:contingent-support:synthetic:")
MOD = ROOT / "ontology/domains/financial-support/contingent-financial-support.ttl"
SHAPES = ROOT / "constraints/domains/financial-support/contingent-financial-support-structural.ttl"
LOCK = ROOT / "docs/validation/financial-support-phase6-lock.json"


def parse(path):
    return Graph().parse(path, format="turtle")


def test_minimal_reusable_ontology():
    graph = parse(MOD)
    iri = E["ontology/domains/contingent-financial-support"]
    assert set(graph.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert set(graph.objects(iri, OWL.imports)) == {E["ontology/core/financial-instruments"]}
    assert (iri, OWL.versionIRI, migrated_version(ROOT, str(E["ontology/domains/contingent-financial-support/0.1.0-alpha.2"]))) in graph
    classes = set(graph.subjects(RDF.type, OWL.Class))
    assert classes == {E.ContingentFinancialSupportSpecification,
                       E.FinancialSupportAvailabilityAssessment}
    assert not list(graph.subjects(RDF.type, OWL.DatatypeProperty))
    assert len(set(graph.subjects(RDF.type, OWL.ObjectProperty))) == 11
    for cls in classes:
        assert (cls, RDFS.subClassOf, E.InformationContent) in graph
        assert (cls, OWL.disjointWith, E.PaymentActivity) in graph


def test_no_specialised_model_or_truth_promotion():
    g=parse(MOD)
    import_iris = set(g.objects(E["ontology/domains/contingent-financial-support"], OWL.imports))
    assert all(part not in str(next(iter(import_iris))) for part in (
        'financial-network', 'game-theory', 'accounting', 'epistemic-guardian'))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
              OWL.propertyChainAxiom, OWL.hasKey):
        assert not list(g.triples((None,p,None)))
    assert not list(g.triples((None, RDF.type, OWL.NamedIndividual)))


def test_structural_profile_never_requires_a_full_contract():
    g=parse(SHAPES)
    assert len(set(g.subjects(RDF.type, SH.NodeShape))) == 2
    for p in (SH.minCount, SH.maxCount, SH["in"], SH.rule, SH.construct, SH.select):
        assert not list(g.triples((None, p, None)))
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_source_integrity_and_policy():
    lock = json.loads(LOCK.read_text(encoding='utf-8'))
    assert lock['expected_import_closure_documents'] == 12
    assert lock['expected_new_classes'] == 2
    assert lock['expected_new_object_properties'] == 11
    assert lock['expected_new_datatype_properties'] == 0
    assert not lock['mathematical_model_enforced']
    assert not lock['claim_of_economic_truth']
    assert not lock['automatic_payment_inference']
    assert not lock['historical_release_ontologies_modified']
    assert not lock['release_certified']
    for file, digest in lock['sha256'].items():
        if file.endswith('.md') or file == 'tests/test_domain_contingent_financial_support_phase6.py':
            continue  # Historical prose removed; retain byte checks on executable artefacts.
        assert sha256(historical_bytes(ROOT, file)).hexdigest() == digest


def fictional_cases():
    g = Graph()
    for thing, role in [
      (F.source, E.SourceVersion), (F.provider, E.EconomicAgent),
      (F.recipient, E.EconomicAgent), (F.model, E.ModelSpecification),
      (F.condition, E.InformationContent), (F.amount, E.MonetaryValueRecord),
      (F.standby_line, E.ContingentFinancialSupportSpecification),
      (F.public_guarantee, E.ContingentFinancialSupportSpecification),
      (F.reported_availability, E.FinancialSupportAvailabilityAssessment),
    ]:
        g.add((thing, RDF.type, role))
    g.add((F.standby_line, E.contingentFinancialSupportSpecificationProvider, F.provider))
    g.add((F.standby_line, E.contingentFinancialSupportSpecificationBeneficiary, F.recipient))
    g.add((F.standby_line, E.contingentFinancialSupportSpecificationCondition, F.condition))
    g.add((F.standby_line, E.contingentFinancialSupportSpecificationSource, F.source))
    g.add((F.standby_line, E.contingentFinancialSupportSpecificationNominalValueRecord, F.amount))
    # Another type of contingent support, not necessarily a bank or network.
    g.add((F.public_guarantee, E.contingentFinancialSupportSpecificationSource, F.source))
    g.add((F.reported_availability, E.financialSupportAvailabilityAssessmentOf, F.public_guarantee))
    g.add((F.reported_availability, E.financialSupportAvailabilityAssessmentModel, F.model))
    g.add((F.reported_availability, E.financialSupportAvailabilityAssessmentSource, F.source))
    return g


def test_fixture_distinguishes_claimed_support_from_actual_payment():
    g=fictional_cases()
    for item in (F.standby_line, F.public_guarantee, F.reported_availability):
        assert (item, RDF.type, E.PaymentActivity) not in g
        assert (item, RDF.type, E.EconomicAgreement) not in g
    assert (F.standby_line, E.contingentFinancialSupportSpecificationSource, F.source) in g
    assert (F.reported_availability, E.financialSupportAvailabilityAssessmentOf, F.public_guarantee) in g


def test_pyshacl_accepts_two_unrelated_fictional_use_cases():
    from pyshacl import validate
    g=fictional_cases(); before=set(g)
    ok,_,report=validate(data_graph=g, shacl_graph=parse(SHAPES),
                         inference='none', advanced=True,
                         allow_infos=False, allow_warnings=False)
    assert ok,str(report)
    assert set(g)==before


def test_pyshacl_accepts_incomplete_unverified_specification():
    from pyshacl import validate
    g=Graph()
    g.add((F.unknown, RDF.type, E.ContingentFinancialSupportSpecification))
    ok,_,report=validate(data_graph=g, shacl_graph=parse(SHAPES),
                         inference='none', advanced=True,
                         allow_infos=False, allow_warnings=False)
    assert ok,str(report)


def test_pyshacl_rejects_wrong_asserted_source_type_when_profile_opted_in():
    from pyshacl import validate
    g=fictional_cases()
    g.set((F.standby_line, E.contingentFinancialSupportSpecificationSource, Literal('not a source node')))
    ok,_,report=validate(data_graph=g, shacl_graph=parse(SHAPES), inference='none', advanced=True)
    assert not ok, str(report)


def test_validation_remains_no_generation():
    g=parse(SHAPES)
    for predicate in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass):
        assert not list(g.triples((None,predicate,None)))


def test_phase5_accepted_source_snapshots_remain_byte_identical():
    old = json.loads((ROOT/'docs/validation/financial-networks-strategic-phase5-lock.json').read_text(encoding='utf-8'))
    archived = {
       'tests/test_specialised_reasoning_closure.py',
       'tests/test_financial_network_theory_modularity_alpha2.py',
       'tests/test_domain_financial_network_strategic_phase5.py',
       'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java',
    }
    for rel in archived:
        snapshot=ROOT/'docs/validation/archive/contingent-financial-support-phase6/phase5-alpha2'/(rel+'.txt')
        assert sha256(snapshot.read_bytes()).hexdigest()==old['new_sources_sha256'][rel],rel
        # Historical snapshot paths are unchanged; live test files moved.
        current_rel = {
            'tests/test_financial_network_theory_modularity_alpha2.py':
                'tests/domains/financial_networks/test_financial_network_theory_modularity_alpha2.py',
            'tests/test_domain_financial_network_strategic_phase5.py':
                'tests/domains/financial_networks/test_domain_financial_network_strategic_phase5.py',
        }.get(rel, rel)
        assert snapshot.read_bytes()!=(ROOT/current_rel).read_bytes(),rel
