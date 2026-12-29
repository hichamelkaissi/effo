"""Opt-in, model-scoped finite propositional reasoning for EFFO.

Only explicitly nominated rules and premises participate. A result means that
its proposition follows *within an identified model application*, not that the
proposition is empirically true, justified, legally applicable or endorsed.

The default API remains unchanged. Gate 1 adds optional proof witnesses and
fresh-snapshot comparisons, not non-monotonic OWL truth maintenance.
"""
from __future__ import annotations

import hashlib
import json
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF

E = Namespace("https://w3id.org/effo/")
RESULT_NS = "urn:effo:scoped-result:"


def _single_iri(graph: Graph, subject: URIRef, predicate: URIRef) -> URIRef | None:
    values = set(graph.objects(subject, predicate))
    if len(values) != 1 or not all(isinstance(x, URIRef) for x in values):
        return None
    return next(iter(values))


def _derive(data: Graph, *, max_results: int, trace: bool) -> Graph:
    output = Graph()
    if max_results < 1:
        raise ValueError("max_results must be positive")
    for app in sorted(set(data.subjects(RDF.type, E.ModelApplication)), key=str):
        if not isinstance(app, URIRef):
            continue
        model = _single_iri(data, app, E.usesSpecification)
        scope = _single_iri(data, app, E.applicationContext)
        if model is None or scope is None:
            continue
        accepted = {p for p in data.objects(app, E.applicationPremise)
                    if isinstance(p, URIRef)}
        if not accepted:
            continue
        rules = sorted(set(data.objects(app, E.applicationRule)), key=str)
        eligible = []
        for rule in rules:
            if not isinstance(rule, URIRef):
                continue
            if (rule, RDF.type, E.ScopedInferenceRule) not in data:
                continue
            if (_single_iri(data, rule, E.ruleSpecification) != model or
                    _single_iri(data, rule, E.ruleContext) != scope):
                continue
            conclusion = _single_iri(data, rule, E.ruleConclusion)
            premises = set(data.objects(rule, E.rulePremise))
            if (conclusion is None or not premises or
                    not all(isinstance(p, URIRef) for p in premises)):
                continue
            eligible.append((rule, premises, conclusion))

        # The known set is *not* world knowledge. Explicit premises are scoped
        # to this application, and consequences are local to this evaluation.
        known = set(accepted)
        support = {}  # Deterministic, acyclic witness for each newly derived premise.
        fired = set()
        changed = True
        while changed:
            changed = False
            for rule, premises, conclusion in eligible:
                if rule in fired or not premises <= known:
                    continue
                if len(fired) >= max_results:
                    raise ValueError("Model inference result bound exceeded")
                fired.add(rule)
                name = "\x1f".join((str(app), str(model), str(scope),
                                    str(rule), str(conclusion)))
                result = URIRef(RESULT_NS + hashlib.sha256(name.encode("utf-8")).hexdigest())
                output.add((result, RDF.type, E.ScientificResult))
                output.add((result, E.resultContent, conclusion))
                output.add((result, E.resultSpecification, model))
                output.add((result, E.resultApplication, app))
                if trace:
                    output.add((result, E.resultAppliedRule, rule))
                    for premise in sorted(premises, key=str):
                        output.add((result, E.resultPremise, premise))
                        # A derived premise uses *one* available witness;
                        # alternative fired rules retain separate result nodes.
                        # An explicitly adopted premise is preferred over any
                        # derived witness, so no artificial proof dependency.
                        if premise not in accepted:
                            output.add((result, E.resultDependency, support[premise]))
                if conclusion not in known:
                    known.add(conclusion)
                    support[conclusion] = result
                    changed = True
    return output


def derive_model_results(data: Graph, *, max_results: int = 10000) -> Graph:
    """Backward-compatible output: only scoped ScientificResult records.

    No source, citation, Guardian disposition, or attributed AssertionRecord
    becomes an adopted premise without an explicit applicationPremise edge.
    """
    return _derive(data, max_results=max_results, trace=False)


def derive_model_results_with_trace(data: Graph, *, max_results: int = 10000) -> Graph:
    """Produce scoped results with optional direct rule/premise/dependency witnesses.

    Each result is one fired rule; a dependency records a deterministic single
    witness for a derived input, not every possible proof. Separate results
    represent alternative rules. The return value is a *fresh derived graph*
    for this snapshot; do not merge it into an unqualified fact graph or use
    it as a permanent truth ledger. Input is never mutated.
    """
    return _derive(data, max_results=max_results, trace=True)


def _snapshot_support(data: Graph, proofs: Graph):
    """Key consequences by application, model, context and proposition.

    Fingerprints incorporate transitive proof-witness structure, not merely
    one-hop rule identifiers. Hashes are deterministic comparison tokens and
    are not source authentication, provenance signatures or confidence scores.
    """
    results = set(proofs.subjects(RDF.type, E.ScientificResult))
    inputs = {}
    for result in results:
        parents = frozenset(proofs.objects(result, E.resultDependency))
        if not parents <= results:
            raise ValueError("Incomplete derivation witness graph")
        inputs[result] = (
            tuple(sorted(map(str, proofs.objects(result, E.resultAppliedRule)))),
            tuple(sorted(map(str, proofs.objects(result, E.resultPremise)))),
            tuple(sorted(parents, key=str)),
        )

    # Non-recursive DFS: no recursion-limit dependency for long model chains.
    fingerprints = {}
    active = set()
    for root in sorted(results, key=str):
        stack = [(root, False)]
        while stack:
            node, finish = stack.pop()
            if node in fingerprints:
                continue
            rules, premises, parents = inputs[node]
            if finish:
                if not all(p in fingerprints for p in parents):
                    raise ValueError("Cyclic or incomplete proof witnesses")
                raw = json.dumps((rules, premises, tuple(fingerprints[p] for p in parents)),
                                 separators=(',', ':'), ensure_ascii=True)
                fingerprints[node] = hashlib.sha256(raw.encode("utf-8")).hexdigest()
                active.discard(node)
            else:
                if node in active:
                    raise ValueError("Cyclic proof witnesses")
                active.add(node)
                stack.append((node, True))
                for parent in reversed(parents):
                    if parent not in fingerprints:
                        stack.append((parent, False))

    groups = {}
    for result in sorted(results, key=str):
        app = _single_iri(proofs, result, E.resultApplication)
        model = _single_iri(proofs, result, E.resultSpecification)
        proposition = _single_iri(proofs, result, E.resultContent)
        context = _single_iri(data, app, E.applicationContext) if app else None
        if None in (app, model, context, proposition):
            raise ValueError("Incomplete qualified result")
        key = (app, model, context, proposition)
        groups.setdefault(key, set()).add(fingerprints[result])
    return {k: frozenset(v) for k, v in groups.items()}


def compare_model_snapshots(before: Graph, after: Graph, *, max_results: int = 10000) -> dict:
    """Recompute and compare derivability under two *explicit* input snapshots.

    The returned keys are 4-tuples (application, model, context, proposition).
    A retained proposition may have changed derivations. No earlier output is
    deleted or retroactively changed; neither withdrawal nor proof change
    establishes that a real-world belief is false or an assessment is invalid.
    Evidence appraisal remains a separate Guardian responsibility.
    """
    b = _snapshot_support(before, derive_model_results_with_trace(before, max_results=max_results))
    a = _snapshot_support(after, derive_model_results_with_trace(after, max_results=max_results))
    old, new = set(b), set(a)
    order = lambda keys: tuple(sorted(keys, key=lambda key: tuple(map(str, key))))
    return {
        "newly_derivable": order(new - old),
        "no_longer_derivable": order(old - new),
        "still_derivable": order(old & new),
        "changed_proofs": order(k for k in old & new if a[k] != b[k]),
        "assessment_status": "not_assessed",
    }
