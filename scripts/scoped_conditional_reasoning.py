"""Opt-in, model-scoped finite propositional reasoning for EFFO.

Only explicitly nominated rules/premises are considered. A derived ScientificResult
records a consequence *within that model application*, not a new world fact,
an assertion by a paper, a justified belief, or an executed contract.

No unsafe RDF literal-eval, open-world negation, default assumptions, implicit
identity merges, or automatic promotion of evidence to active premises.
Rules deliberately operate on proposition identifiers, independent of domain.
"""
from __future__ import annotations

import hashlib
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF

E = Namespace("https://w3id.org/effo/")
RESULT_NS = "urn:effo:scoped-result:"


def _single_iri(graph: Graph, subject: URIRef, predicate: URIRef) -> URIRef | None:
    values = set(graph.objects(subject, predicate))
    if len(values) != 1 or not all(isinstance(x, URIRef) for x in values):
        return None
    return next(iter(values))


def derive_model_results(data: Graph, *, max_results: int = 10000) -> Graph:
    """Return a NEW graph containing only explicitly scoped model results.

    A finite rule must have at least one premise and one unique consequence.
    Application and rule must name exactly the same model AND context. Multiple
    explicit rules and finite chained consequences are supported. A missing or
    ambiguous qualification means *no derivation*, not falsehood.
    """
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
        # Positive finite fixed point: chained consequences are still model-local
        # even when a later rule uses them. Cycles with no adopted premise do not fire.
        known = set(accepted)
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
                name = "\x1f".join((str(app), str(model), str(scope), str(rule), str(conclusion)))
                result = URIRef(RESULT_NS + hashlib.sha256(name.encode("utf-8")).hexdigest())
                output.add((result, RDF.type, E.ScientificResult))
                output.add((result, E.resultContent, conclusion))
                output.add((result, E.resultSpecification, model))
                output.add((result, E.resultApplication, app))
                # No RDF assertion of 'conclusion is true' or 'assumptions verified'.
                if conclusion not in known:
                    known.add(conclusion)
                    changed = True
    return output
