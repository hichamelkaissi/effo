"""Architecture acceptance: generic validation is not a closed textbook catalogue.

pySHACL cases run on CI; structural invariants run in every environment.
"""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, SH, XSD, Literal

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
V=Namespace('urn:effo:model-architecture:')
DEFAULT=[
 'constraints/domains/macroeconomics/macroeconomic-models.ttl',
 'constraints/domains/macroeconomics/macroeconomic-model-evolution.ttl',
 'constraints/domains/macroeconomics/solow-swan-growth.ttl',
 'constraints/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl',
 'constraints/domains/macroeconomics/diamond-overlapping-generations-growth.ttl',
]
BENCHMARKS={
 'solowVariant':'constraints/benchmarks/macroeconomics/solow-swan-benchmark.ttl',
 'ramseyVariant':'constraints/benchmarks/macroeconomics/ramsey-cass-koopmans-benchmark.ttl',
 'diamondVariant':'constraints/benchmarks/macroeconomics/diamond-olg-benchmark.ttl',
}
ONTOLOGY=[
 'ontology/domains/macroeconomics/macroeconomic-models.ttl',
 'ontology/domains/macroeconomics/macroeconomic-model-evolution.ttl',
 'ontology/domains/macroeconomics/solow-swan-growth.ttl',
 'ontology/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl',
 'ontology/domains/macroeconomics/diamond-overlapping-generations-growth.ttl',
 'ontology/extensions/epistemology/epistemic-guardian.ttl',
 'ontology/foundations/context.ttl',
 'ontology/foundations/epistemology.ttl',
]
def graph(paths):
 g=Graph()
 for path in paths:g+=Graph().parse(ROOT/path,format='turtle')
 return g

def fixture():return graph(['tests/fixtures/domains/model_architecture_open_variants.ttl'])

def validate(g,shapes):
 from pyshacl import validate as run
 ok,_,report=run(g,shacl_graph=graph(shapes),ont_graph=graph(ONTOLOGY),advanced=True,inference='rdfs')
 return bool(ok),str(report)


def test_generic_constraints_are_open_to_familyless_models_and_novel_claim_kinds():
 shapes=graph(DEFAULT)
 for model_type in (E.MacroeconomicModelCase,E.SolowSwanModel,E.RamseyCassKoopmansModel,E.DiamondOverlappingGenerationsModel):
  for shape in shapes.subjects(SH.targetClass,model_type):
   for prop in shapes.objects(shape,SH.property):
    path=shapes.value(prop,SH.path)
    if path in (E.macroeconomicModelCaseFamily,E.solowProduction,E.solowDynamics,E.solowParameter,E.ramseyHousehold,E.ramseyFirm,E.ramseyEuler,E.ramseyEquation,E.ramseyBoundary,E.ramseyFeasibility,E.ramseyOptimalityEuler,E.ramseyOptimalityBoundary,E.ramseyOptimalityFeasibility,E.diamondOverlappingGenerationsModelCohort,E.diamondOverlappingGenerationsModelHousehold,E.diamondOverlappingGenerationsModelProduction,E.diamondOverlappingGenerationsModelBudget,E.diamondOverlappingGenerationsModelEuler,E.diamondOverlappingGenerationsModelCapital):
     assert shapes.value(prop,SH.minCount) is None,(shape,path)
 g=fixture()
 assert all(not list(g.objects(V[x],E.macroeconomicModelCaseFamily)) for x in ('solowVariant','ramseyVariant','diamondVariant','newMacro','newFinancialTheory'))
 assert (V.claim,E.macroTheoreticalClaimKind,Literal('new-conditional-theorem',datatype=XSD.string)) in g
 assert (V.newFinancialTheory,RDF.type,E.ModelSpecification) in g
 assert (V.impact,E.economicModelChangeImpactStatus,Literal('unresolved',datatype=XSD.string)) in g


def test_benchmarks_only_apply_when_selected():
 generic=graph(DEFAULT)
 for node,profile in BENCHMARKS.items():
  b=graph([profile])
  assert any(True for _ in b.subjects(RDF.type,SH.NodeShape))
  # A benchmark is deliberately not present in the default domain constraints.
  assert not set(b.subjects(RDF.type,SH.NodeShape)).intersection(set(generic.subjects(RDF.type,SH.NodeShape)))
  assert not list(generic.subjects(SH.targetNode,V[node]))


def test_existing_growth_model_owl_hashes_do_not_change_via_shacl_migration():
 from scripts.check_solow_swan_growth_profile import check as solow
 from scripts.check_ramsey_cass_koopmans_profile import check as ramsey
 from scripts.check_diamond_olg_profile import check as diamond
 assert solow()==(35,42)
 assert ramsey()==(36,57)
 assert diamond()==(38,45)


@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pySHACL required for real SHACL integration')
def test_open_variants_conform_under_default_domain_contract():
 ok,report=validate(fixture(),DEFAULT)
 assert ok,report


@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pySHACL required for real SHACL integration')
@pytest.mark.parametrize('model,profile',BENCHMARKS.items())
def test_named_benchmark_can_reject_incomplete_variant(model,profile):
 # The same valid research example is not a faithful copy of a canonical textbook benchmark.
 ok,report=validate(fixture(),DEFAULT+[profile])
 assert not ok,(model,report)


@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pySHACL required for real SHACL integration')
def test_current_components_are_still_scoped_to_their_models():
 g=fixture()
 g.add((V.solowVariant,E.solowProduction,V.production))
 g.add((V.production,RDF.type,E.SolowProductionFunction))
 g.add((V.production,E.solowModelOfFunction,V.ramseyVariant))
 g.add((V.production,E.solowProductionExpression,Literal('Y = F(K,L)',datatype=XSD.string)))
 g.add((V.production,E.solowAssumptionDescription,Literal('No named rate restrictions.',datatype=XSD.string)))
 ok,report=validate(g,DEFAULT)
 assert not ok,(report)


@pytest.mark.skipif(importlib.util.find_spec('pyshacl') is None,reason='pySHACL required for real SHACL integration')
def test_generic_model_and_claim_provenance_are_not_waived():
 g=fixture()
 g.remove((V.newMacro,E.macroeconomicModelCaseSource,None))
 ok,report=validate(g,DEFAULT)
 assert not ok,report


def test_open_claim_kind_guard_executes_in_real_sparql():
    # A direct query regression prevents a typed-literal comparison from silently
    # disabling the guard (the failure mode previously seen in CI18/CI19).
    shapes=graph(['constraints/domains/macroeconomics/macroeconomic-models.ttl'])
    rule=next(shapes.objects(E.MM42UnsupportedAbsoluteClaimKindShape,SH.sparql))
    query=str(shapes.value(rule,SH.select))
    query=query.replace('$this','?this')
    good=fixture()
    assert not list(good.query(query,initBindings={'this':V.claim}))
    good.set((V.claim,E.macroTheoreticalClaimKind,Literal('universally-true',datatype=XSD.string)))
    assert list(good.query(query,initBindings={'this':V.claim}))
