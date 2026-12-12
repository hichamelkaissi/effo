"""Architecture regression: distinct theory roots + permissive optional profile.

Only synthetic ABox test nodes appear in fixtures. Not a financial knowledge graph.
"""
from hashlib import sha256
import json
from pathlib import Path

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, OWL, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
N = Namespace('urn:effo:modularity:synthetic:')
TOPO = E['ontology/domains/financial-network-topology']
EN = E['ontology/domains/financial-network-clearing']
SR = E['ontology/domains/financial-network-strategic-repayment']
STRATEGIC = ROOT / 'ontology/domains/financial-networks/financial-network-strategic-repayment.ttl'
MECHANICAL = ROOT / 'ontology/domains/financial-networks/financial-network-clearing.ttl'
LIGHT = ROOT / 'constraints/domains/financial-networks/financial-network-strategic-structural.ttl'
FULL = ROOT / 'constraints/domains/financial-networks/financial-network-strategic-repayment.ttl'
LOCK = ROOT / 'docs/validation/financial-networks-strategic-phase5-lock.json'


def parse(path):
    return Graph().parse(path,format='turtle')


def partial_alternative():
    """Intentionally incomplete, model-local, non-Lomax hypothetical statement."""
    g = Graph()
    for node, cls in ((N.model,E.FinancialNetworkStrategicRepaymentModel),
                       (N.parameters,E.FinancialNetworkStrategicBankParameters),
                       (N.candidate,E.FinancialNetworkStrategicCandidate),
                       (N.agent,E.EconomicAgent), (N.source,E.SourceVersion)):
        g.add((node,RDF.type,cls))
    g.add((N.parameters,E.fnSRParamAgent,N.agent))
    g.add((N.parameters,E.fnSRParamSource,N.source))
    g.add((N.parameters,E.fnSRParamShockLaw,Literal('unverified heavy-tailed alternative',datatype=XSD.string)))
    g.add((N.parameters,E.fnSRParamOutsideCash,Literal('-2',datatype=XSD.decimal)))
    g.add((N.candidate,E.fnSRCandidateModel,N.model))
    g.add((N.candidate,E.fnSRCandidateStatus,Literal('hypothetical-feasible',datatype=XSD.string)))
    return g


def test_strategic_ontology_imports_only_common_network_layer():
    g=parse(STRATEGIC)
    assert (SR,OWL.versionIRI,E['ontology/domains/financial-network-strategic-repayment/0.1.0-alpha.2']) in g
    assert set(g.objects(SR,OWL.imports))=={TOPO}
    assert EN not in set(g.objects(SR,OWL.imports))
    assert (E.FinancialNetworkStrategicCandidate,OWL.disjointWith,E.FinancialNetworkENCandidate) not in g
    assert (E.FinancialNetworkStrategicCandidate,OWL.disjointWith,E.PaymentActivity) in g
    assert (E.FinancialNetworkStrategicNodeDecision,OWL.disjointWith,E.PaymentActivity) in g
    assert (E.FinancialNetworkLatentFragilityAssessment,OWL.disjointWith,E.FinancialLossEvent) in g
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.triples((None,OWL.equivalentClass,None)))


def test_mechanical_ontology_unchanged_and_independent():
    g=parse(MECHANICAL)
    assert set(g.objects(EN,OWL.imports))=={TOPO}
    lock=json.loads(LOCK.read_text(encoding='utf-8'))
    entry='ontology/domains/financial-networks/financial-network-clearing.ttl'
    assert sha256(MECHANICAL.read_bytes()).hexdigest()==lock['preserved_sha256'][entry]


def test_source_archive_has_verifiable_original_version_and_manifest():
    lock=json.loads(LOCK.read_text(encoding='utf-8'))
    assert lock['version']=='0.1.0-alpha.2'
    assert lock['strategic_import_closure_count']==14
    assert lock['new_independent_head_count']==5
    for rel,hash_expected in lock['previous_phase5_artifacts_sha256'].items():
        assert sha256((ROOT/rel).read_bytes()).hexdigest()==hash_expected
    old_owl=(ROOT/'docs/validation/archive/financial-networks-phase5/strategic-repayment-0.1.0-alpha.1.ttl.txt').read_text()
    assert 'owl:imports <https://w3id.org/effo/ontology/domains/financial-network-clearing>' in old_owl
    assert '0.1.0-alpha.1' in old_owl
    old_lock=json.loads((ROOT/'docs/validation/archive/financial-networks-phase5/strategic-phase5-original-lock.json.txt').read_text())
    old_sha=old_lock['new_sources_sha256']['ontology/domains/financial-networks/financial-network-strategic-repayment.ttl']
    assert sha256(old_owl.encode('utf-8')).hexdigest()==old_sha


def test_lightweight_profile_is_non_generative_optional_and_non_lomax_neutral():
    s=parse(LIGHT)
    assert len(set(s.subjects(RDF.type,SH.NodeShape)))==7
    assert not list(s.triples((None,SH.minCount,None)))
    assert not list(s.triples((None,SH.rule,None)))
    assert not list(s.triples((None,SH.construct,None)))
    assert not list(s.triples((None,OWL.sameAs,None)))
    assert not list(s.triples((None,OWL.equivalentClass,None)))
    assert len(set(parse(FULL).subjects(RDF.type,SH.NodeShape)))==7
    assert set(parse(LIGHT).subjects(RDF.type,SH.NodeShape)) != set(parse(FULL).subjects(RDF.type,SH.NodeShape))


def test_partial_alternative_does_not_become_actual_payment_or_ordinary_equilibrium():
    g=partial_alternative()
    assert (N.candidate,RDF.type,E.PaymentActivity) not in g
    assert (N.candidate,RDF.type,E.GameEquilibriumCandidate) not in g
    assert not list(g.triples((None,OWL.sameAs,None)))


def test_pyshacl_light_profile_accepts_incomplete_alternative_theory():
    from pyshacl import validate
    g=partial_alternative(); before=set(g)
    valid,_,report=validate(data_graph=g,shacl_graph=parse(LIGHT),
        inference='none',advanced=True,allow_infos=False,allow_warnings=False)
    assert valid,str(report)
    assert set(g)==before
    complete,_,_=validate(data_graph=g,shacl_graph=parse(FULL),
        inference='none',advanced=True,allow_infos=False,allow_warnings=False)
    assert not complete, 'Incomplete model is not fully validated by the strict theory profile'


def test_pyshacl_light_profile_preserves_payment_and_type_guards():
    from pyshacl import validate
    g=partial_alternative()
    g.add((N.candidate,RDF.type,E.PaymentActivity))
    valid,_,report=validate(data_graph=g,shacl_graph=parse(LIGHT),inference='none',advanced=True)
    assert not valid,str(report)
    g=partial_alternative()
    g.set((N.parameters,E.fnSRParamShockLaw,Literal('2',datatype=XSD.decimal)))
    valid,_,report=validate(data_graph=g,shacl_graph=parse(LIGHT),inference='none',advanced=True)
    assert not valid,str(report)


def test_java_uses_reviewed_root_identities_not_an_unexplained_root_count():
    java=(ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text()
    assert 'Set<IRI> legacyHeads = Set.of(historicalIRI, accountingIRI, networkIRI, clearingIRI, strategicIRI, supportIRI)' in java
    assert 'heads.containsAll(legacyHeads)' in java
    assert 'supplementalHeads.removeAll(legacyHeads)' in java
    assert 'heads.size() == 5' not in java
    assert 'historicClosure.size() == 55' in java
    assert 'new OWL2DLProfile().checkOntology(strategicCombined)' in java
    assert 'strategicReasoner.isConsistent()' in java
