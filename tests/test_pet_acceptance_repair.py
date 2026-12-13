"""PET7: evidence-grade local contracts, optional pySHACL warning behaviour.

PET-specific OWL non-entailment is tested *independently by HermiT* via the
PET acceptance GitHub workflow, not inferred from RDF triple absence here.
"""
from pathlib import Path
import json
import re
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
SHAPES = ROOT / 'constraints/domains/public-economics/pet7-integration-review.ttl'
PROFILE = ROOT / 'ontology/domains/public-economics/public-economics-integration-profile.ttl'
PET = ROOT / 'ontology/domains/public-economics'
DATA = ROOT / 'tests/fixtures/domains/public-economics/pet7_fiscal_integration.ttl'
REPAIR = ROOT / 'scripts/plan_pet_competencies.py'
MATRIX = ROOT / 'docs/specifications/domains/pet7-acceptance-matrix.json'


def load(path):
    return Graph().parse(path, format='turtle')


def test_pet7_six_local_imports_and_zero_new_vocabulary():
    g = load(PROFILE)
    root = URIRef('https://w3id.org/effo/ontology/domains/public-economics/public-economics-integration-profile')
    assert len(set(g.objects(root, OWL.imports))) == 6
    for p in g.objects(root, OWL.imports):
        # all domain module names resolve locally; import-only profile has no stray URLs
        file = PET / (str(p).rsplit('/', 1)[-1] + '.ttl')
        assert file.is_file(), file
    assert not any(list(g.subjects(RDF.type, v)) for v in (OWL.Class, OWL.ObjectProperty, OWL.NamedIndividual))


def test_pet_contracts_introduce_no_universal_legal_or_causal_entailments():
    g = Graph()
    for path in PET.glob('*.ttl'):
        g.parse(path, format='turtle')
    # Absence here is a *TBox declaration audit*, not a proof of OWL non-entailment.
    for term in (E.LegalApplicabilityRecord, E.PaymentActivity, E.ObservedChoiceRecord):
        assert (E.FiscalGovernanceEvaluationSpecification, RDFS.subClassOf, term) not in g
    assert (E.FiscalGovernanceEvaluationSpecification, RDFS.subClassOf, E.InformationContent) in g
    assert not list(g.triples((None, OWL.propertyChainAxiom, None)))


def test_pet_hermit_plan_wires_to_existing_checked_reasoner():
    code = REPAIR.read_text(encoding='utf-8')
    ci = (ROOT / '.github/workflows/pet-acceptance.yml').read_text(encoding='utf-8')
    assert 'from scripts.inspect_ontology_modules import inventory, plan' in code
    assert 'check_contracts' in code
    assert 'ModularCompetencyChecks' in ci
    assert 'plan_pet_competencies' in ci
    assert 'grep -q' in ci
    assert '--junitxml=validation-results/pet-pytest.xml' in ci
    assert 'skipped' in ci
    assert 'fiscalGovernanceOversightAccount' in code
    assert 'fiscalPositionDebtInstrument' in code


def test_pet_acceptance_matrix_machine_readable_and_calibrated():
    matrix = json.loads(MATRIX.read_text(encoding='utf-8'))
    assert matrix['scope'] == 'PET1-PET7'
    assert matrix['ontology_vocabulary_added'] == 0
    assert len(matrix['checks']) >= 7
    for check in matrix['checks']:
        assert check['kind'] in {'OWL', 'SHACL', 'SPARQL', 'RDFS', 'epistemic', 'integration'}
        assert check['evidence']
        assert check['claim_limit']
    assert 'not proved' in matrix['semantic_cautions']['non_entailment'].lower()


@pytest.mark.parametrize('phase', range(1, 8))
def test_pet_original_competency_registers_remain_separate(phase):
    path = ROOT / f'docs/specifications/domains/public-economics-pet{phase}-competencies.json'
    assert path.is_file()
    assert isinstance(json.loads(path.read_text(encoding='utf-8')), (list, dict))


def test_shacl_warning_is_reported_not_treated_as_legal_failure():
    pyshacl = pytest.importorskip('pyshacl', reason='Pinned pyshacl required in PET CI')
    g = Graph()
    node = URIRef('urn:effo:pet-acceptance:unattributed-proposal')
    g.add((node, RDF.type, E.FiscalGovernanceEvaluationSpecification))
    conforms, report, _ = pyshacl.validate(
        data_graph=g, shacl_graph=load(SHAPES), inference='none',
        advanced=True, allow_warnings=True, abort_on_first=False,
    )
    assert conforms, 'Warnings should not become mandatory legal or epistemic failures'
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    assert len(results) == 4, 'All four missing references must emit warnings'
    assert all((r, SH.resultSeverity, SH.Warning) in report for r in results)
    assert all((r, SH.focusNode, node) in report for r in results)
    assert all(next(report.objects(r, SH.resultMessage), None) for r in results)


def test_shacl_complete_scenario_emits_no_warning():
    pyshacl = pytest.importorskip('pyshacl', reason='Pinned pyshacl required in PET CI')
    g = Graph()
    node = URIRef('urn:effo:pet-acceptance:scoped-description')
    g.add((node, RDF.type, E.FiscalGovernanceEvaluationSpecification))
    for relation in ('fiscalGovernanceContext', 'fiscalGovernancePositionAccount',
                     'fiscalGovernanceSource', 'fiscalGovernanceEvidenceAssessment'):
        g.add((node, E[relation], URIRef('urn:effo:pet-acceptance:' + relation)))
    conforms, report, _ = pyshacl.validate(
        data_graph=g, shacl_graph=load(SHAPES), inference='none',
        advanced=True, allow_warnings=True, abort_on_first=False,
    )
    assert conforms
    assert not list(report.subjects(RDF.type, SH.ValidationResult))


def test_pet7_fixture_claims_are_not_promoted_to_truth():
    g = load(DATA)
    # Explicit provenance and rival propositions demonstrate representation,
    # NOT truth or falsity, causality, legal validity, or social optimality.
    claim = URIRef('urn:effo:pet7:fiscal:claim_policy_a')
    assert (claim, RDF.type, E.Proposition) in g
    for term in (E.PaymentActivity, E.LegalApplicabilityRecord, E.ObservedChoiceRecord):
        assert (claim, RDF.type, term) not in g


def _review_warning_targets(data):
    """Test actual SHACL SPARQL SELECT logic, independent of pySHACL rendering."""
    sh = load(SHAPES)
    found = set()
    for shape in sh.subjects(RDF.type, SH.NodeShape):
        assert (shape, SH.severity, SH.Warning) in sh
        target = next(sh.objects(shape, SH.targetClass))
        for focus in data.subjects(RDF.type, target):
            for querynode in sh.objects(shape, SH.sparql):
                query = str(next(sh.objects(querynode, SH.select))).replace('$this', '?this')
                if list(data.query(query, initBindings={'this': focus})):
                    found.add((shape, focus))
    return found


def test_advisory_sparql_queries_find_exact_missing_fields_even_without_pyshacl():
    g = Graph()
    node = URIRef('urn:effo:pet-acceptance:missing')
    g.add((node, RDF.type, E.FiscalGovernanceEvaluationSpecification))
    found = _review_warning_targets(g)
    assert len(found) == 4
    assert {focus for _, focus in found} == {node}


def test_advisory_sparql_queries_leave_complete_description_unflagged():
    g = Graph()
    node = URIRef('urn:effo:pet-acceptance:complete')
    g.add((node, RDF.type, E.FiscalGovernanceEvaluationSpecification))
    for property_name in ('fiscalGovernanceContext', 'fiscalGovernancePositionAccount',
                          'fiscalGovernanceSource', 'fiscalGovernanceEvidenceAssessment'):
        g.add((node, E[property_name], URIRef('urn:effo:pet-acceptance:' + property_name)))
    assert not _review_warning_targets(g)
