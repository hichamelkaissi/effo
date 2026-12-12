"""Non-ontological analytical helpers for source-qualified EFFO test graphs.

These calculations and warnings are explicitly conditional on the supplied
input graph and numerical/model assumptions; no RDF assertion or scientific
claim is promoted to truth. Algorithms are domain-neutral.
"""
from __future__ import annotations

from decimal import Decimal
from itertools import combinations

from rdflib import Graph, URIRef, Namespace
from rdflib.namespace import RDF

E = Namespace('https://w3id.org/effo/')


def finite_measure_masses(graph: Graph, space: URIRef) -> dict[URIRef, Decimal]:
    """Extract a fully explicit finite probability distribution, or fail closed.

    Never estimate missing masses, infer zero weights, or normalise silently.
    This tests a *supplied* measure; it does not infer that measure is risk-neutral.
    """
    if (space, RDF.type, E.FiniteProbabilitySpace) not in graph:
        raise ValueError('Expected an expressly identified finite probability space')
    outcomes = set(graph.objects(space, E.sampleOutcome))
    atoms = set(graph.objects(space, E.atomicMass))
    if not outcomes or not atoms:
        raise ValueError('Incomplete finite probability space')
    values: dict[URIRef, Decimal] = {}
    for atom in atoms:
        target = set(graph.objects(atom, E.massOutcome))
        magnitude = set(graph.objects(atom, E.massNumber))
        if len(target) != 1 or len(magnitude) != 1:
            raise ValueError('Ambiguous or missing atom outcome/mass')
        outcome = next(iter(target))
        if not isinstance(outcome, URIRef) or outcome not in outcomes or outcome in values:
            raise ValueError('Unidentified or duplicate probability outcome')
        try:
            mass = Decimal(str(next(iter(magnitude))))
        except Exception as exc:
            raise ValueError('Invalid atomic probability') from exc
        if not mass.is_finite() or not Decimal(0) <= mass <= Decimal(1):
            raise ValueError('Probability outside [0,1]')
        values[outcome] = mass
    if set(values) != outcomes or sum(values.values(), Decimal(0)) != Decimal(1):
        raise ValueError('Missing mass or probabilities do not sum to one')
    return values


def qualified_expectation(graph: Graph, space: URIRef,
                          payoff: dict[URIRef, Decimal],
                          *, discount_factor: Decimal = Decimal(1)) -> Decimal:
    """Evaluate a user-supplied payoff under a user-selected explicit measure.

    A discounted expectation becomes a *price* only after separately justified
    model assumptions; this routine never certifies arbitrage-free valuation.
    """
    masses = finite_measure_masses(graph, space)
    if set(payoff) != set(masses):
        raise ValueError('Payoffs must cover precisely the nominated outcomes')
    factor = Decimal(discount_factor)
    if not factor.is_finite() or factor <= 0:
        raise ValueError('Expected a strictly positive finite discount factor')
    values = {outcome: Decimal(value) for outcome, value in payoff.items()}
    if not all(v.is_finite() for v in values.values()):
        raise ValueError('Non-finite payoff')
    return factor * sum((masses[o] * values[o] for o in masses), Decimal(0))


def possible_shared_evidence_sources(graph: Graph, assessment: URIRef):
    """Return candidates for dependence, not a conclusion of dependence.

    Independent evidence might share a published repository or a source version;
    the caller must assess mechanism and context before asserting dependence.
    """
    evidence = sorted(set(graph.objects(assessment, E.hasEvidence)), key=str)
    out = []
    for first, second in combinations(evidence, 2):
        shared = set(graph.objects(first, E.evidenceSource)) & set(graph.objects(second, E.evidenceSource))
        for source in sorted(shared, key=str):
            out.append((first, second, source))
    return tuple(out)
