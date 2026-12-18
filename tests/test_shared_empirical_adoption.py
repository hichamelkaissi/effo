"""The same review decision must hold across model families."""
from scripts.empirical_transfer import transfer_predicate

import pytest
from rdflib import Literal, Namespace, RDF, SH, XSD
from scripts.empirical_transfer import adoption_query
from tests.domains.macroeconomics import test_domain_diamond_olg_growth as diamond
from tests.domains.macroeconomics import test_domain_ramsey_cass_koopmans_growth as ramsey
from tests.domains.macroeconomics import test_domain_solow_swan_growth as solow
from tests.test_epistemic_model_adoption_contract import positive_transfer

E = solow.E
ADOPT = Namespace("urn:effo:empirical-adoption:")
MODULES = {"solow": solow, "ramsey": ramsey, "diamond": diamond}


def label(value):
    return Literal(value, datatype=XSD.string)


def example(family):
    if family != "diamond":
        return positive_transfer(family)
    graph = diamond.fixture()
    d = diamond.D
    graph.set((d.transfer, E.diamondEmpiricalTransferStatus, label("supported")))
    for triple in [
        (d.transfer, ADOPT.targetProposition, d.empirical),
        (d.transfer, ADOPT.inquiry, d.context),
        (d.transfer, E.diamondEmpiricalTransferWarrant, d.warrant),
        (d.transfer, E.diamondEmpiricalTransferEvidence, d.evidence),
        (d.empirical, RDF.type, E.Proposition),
        (d.context, RDF.type, E.EpistemicEvaluationContext),
        (d.warrant, RDF.type, E.GuardianInferenceWarrant),
        (d.warrant, E.guardianWarrantPremise, d.claim),
        (d.warrant, E.guardianWarrantConclusion, d.empirical),
        (d.warrant, E.guardianWarrantContext, d.context),
        (d.warrant, E.guardianWarrantDisposition, label("supported")),
        (d.warrant, E.guardianWarrantLimitation, label("Synthetic example")),
        (d.warrant, E.guardianWarrantEvidence, d.evidence),
        (d.evidence, RDF.type, E.EvidenceItem),
        (d.evidence, E.evidenceSource, d.source),
    ]:
        graph.add(triple)
    return graph, d, "dia", d.transfer, d.warrant, d.claim, d.context, d.evidence


@pytest.mark.parametrize("family", MODULES)
def test_standalone_shape_uses_shared_rule(family):
    mod = MODULES[family]
    paths = mod.SHAPES if family == "diamond" else [mod.SHAPES]
    queries = [str(q) for path in paths for q in mod.load(path).objects(None, SH.select)]
    assert queries.count(adoption_query(family)) == 1


@pytest.mark.parametrize("family", MODULES)
@pytest.mark.parametrize("case", ["supported", "withdrawn", "wrong_target", "missing_target",
                                  "two_targets", "wrong_inquiry", "missing_source", "dissent"])
def test_empirical_adoption(family, case):
    g, ns, stem, transfer, warrant, claim, context, evidence = example(family)
    if case == "withdrawn":
        g.set((warrant, E.guardianWarrantDisposition, label("withdrawn")))
    elif case == "wrong_target":
        g.add((ns.other, RDF.type, E.Proposition))
        g.set((warrant, E.guardianWarrantConclusion, ns.other))
    elif case == "missing_target":
        g.remove((transfer, ADOPT.targetProposition, None))
    elif case == "two_targets":
        g.add((transfer, ADOPT.targetProposition, ns.other))
    elif case == "wrong_inquiry":
        g.set((warrant, E.guardianWarrantContext, ns.other))
    elif case == "missing_source":
        g.remove((evidence, E.evidenceSource, None))
    elif case == "dissent":
        for predicate, value in list(g.predicate_objects(warrant)):
            g.add((ns.dissenting, predicate, value))
        g.set((ns.dissenting, E.guardianWarrantDisposition, label("withdrawn")))
        g.add((transfer, E[transfer_predicate(stem, "Warrant")], ns.dissenting))
    expected = case in {"supported", "dissent"}
    mod = MODULES[family]
    local = mod.local_conforms if family == "diamond" else mod.local_validate
    assert local(g) is expected
    assert mod.conforms(g) is expected
