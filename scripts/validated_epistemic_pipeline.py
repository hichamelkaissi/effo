"""Strict entry point for autonomous clients; native reviewed-input APIs remain compatible."""
from pathlib import Path
from rdflib import Graph
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]

def validate_snapshot(graph):
    schema = Graph().parse(ROOT / "effo-complete.ttl")
    shapes = Graph()
    for path in sorted((ROOT / "constraints").rglob("*.ttl")):
        shapes.parse(path)
    ok, _, report = validate(graph, shacl_graph=shapes, ont_graph=schema,
                             inference="rdfs", advanced=True)
    return {"conforms": bool(ok), "report": str(report)}

def release_decision(validation, question, encoding, answer, reporting):
    """Fail closed without treating missing reviews as evidence of unfaithfulness."""
    checks = {
        "graph": validation.get("conforms") is True,
        "question": question.get("disposition") in {"well-posed", "conditional"},
        "encoding": encoding.get("status") == "faithful",
        "answer": answer.get("decision") == "release",
        "reporting": reporting.get("status") == "faithful",
    }
    return {"decision": "release" if all(checks.values()) else "hold",
            "failed_checks": [name for name, passed in checks.items() if not passed]}


def assess_answer(graph, question, context, original, answer, *, review_provider):
    """Run a single snapshot through native engines.

    review_provider is a trusted, independently controlled reviewer interface,
    not a neural proposal or a caller-supplied decision dictionary. It receives
    the snapshot identity and exact texts and returns reviewed input records.
    Authentication of that provider is the integrating application's duty.
    """
    import hashlib
    from copy import deepcopy
    from rdflib import URIRef
    from rdflib.compare import to_isomorphic
    from scripts.question_xray import audit as question_audit
    from scripts.answer_xray import audit as answer_audit
    from scripts.epistemic_gate import decide
    from scripts.faithfulness import assess

    snapshot = Graph() + graph
    identity = str(to_isomorphic(snapshot).graph_digest())
    binding = {"snapshot": identity, "question": str(question),
               "context": str(context),
               "question_sha256": hashlib.sha256(original.encode()).hexdigest(),
               "answer_sha256": hashlib.sha256(answer.encode()).hexdigest()}
    validation = validate_snapshot(snapshot)
    result = {"binding": binding, "validation": validation, "decision": "hold"}
    if not validation["conforms"]:
        return result
    review = deepcopy(review_provider(dict(binding), original, answer))
    if not isinstance(review, dict) or review.get("binding") != binding:
        result["reason"] = "Missing or mismatched independent review."
        return result
    if review.get("wording_reviewed") is not True or review.get("links_reviewed") is not True:
        result["reason"] = "Wording and inference-link coverage require independent review."
        return result
    readings, links = review.get("readings"), review.get("links")
    if not isinstance(readings, list) or not readings or not isinstance(links, list):
        result["reason"] = "Missing reviewed readings or links."
        return result
    q = question_audit(snapshot, question, context, original, review.get("question_review"), decide)
    a = answer_audit(snapshot, answer, readings, links)
    encoding = []
    for span in a["spans"]:
        gate = span.get("gate")
        if not gate:
            continue
        record, scope = URIRef(gate["record"]), URIRef(gate["scope"])
        encoding.append(assess(snapshot, record, scope, scope))
    e = {"status": "faithful" if encoding and all(x["status"] == "faithful" for x in encoding) else "unassessed",
         "reviews": encoding}
    r = {"status": "faithful" if a["spans"] and all(
        s.get("reporting_faithfulness", {}).get("status") == "faithful" for s in a["spans"]) else "unassessed"}
    result.update(question=q, encoding=e, answer=a, reporting=r)
    result.update(release_decision(validation, q, e, a, r))
    return result
