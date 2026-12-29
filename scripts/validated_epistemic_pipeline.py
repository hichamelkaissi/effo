"""Strict entry point for autonomous clients; native reviewed-input APIs remain compatible."""
from pathlib import Path
from rdflib import Graph
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]

def validate_snapshot(graph):
    from scripts.active_constraint_profiles import exact_role_view, inventory, bind_query_prefixes
    schema = Graph().parse(ROOT / "effo-complete.ttl")
    try:
        view = exact_role_view(graph)
    except ValueError as exc:
        return {"conforms": False, "report": str(exc)}
    groups = {"native": Graph(), "legacy-view-required": Graph()}
    for entry in inventory(schema):
        part = Graph().parse(ROOT / entry["path"])
        bind_query_prefixes(part)
        groups[entry["mode"]] += part
    reports = {}
    for mode, shapes in groups.items():
        data = graph if mode == "native" else view
        ok, _, report = validate(data, shacl_graph=shapes, ont_graph=schema,
                                 inference="rdfs", advanced=True)
        reports[mode] = {"conforms": bool(ok), "report": str(report)}
    return {"conforms": all(r["conforms"] for r in reports.values()),
            "report": "\n".join(r["report"] for r in reports.values()),
            "profiles": reports}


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
    e = aggregate_faithfulness(encoding)
    r = aggregate_faithfulness([s.get("reporting_faithfulness", {"status": "unassessed"}) for s in a["spans"]])
    result.update(question=q, encoding=e, answer=a, reporting=r)
    result.update(release_decision(validation, q, e, a, r))
    if q.get("conditions"):
        # A trusted reviewer must explicitly bind each condition to exact answer wording.
        coverage = review.get("condition_wording", [])
        if not isinstance(coverage, list) or len(coverage) != len(q["conditions"]) or any(
            not isinstance(item, dict) or item.get("condition") != condition
            or not isinstance(item.get("wording"), str) or not item["wording"].strip()
            or item["wording"] not in answer
            for item, condition in zip(coverage, q["conditions"])):
            result["decision"] = "hold"
            result["failed_checks"].append("question_conditions")
    result["revision_candidate"] = selective_candidate(a) if result["decision"] == "hold" else None
    return result


def aggregate_faithfulness(reviews):
    """Preserve all component states; choose the most restrictive summary."""
    states = sorted({r.get("status", "unassessed") for r in reviews})
    status = next((s for s in ("conflicting", "unfaithful", "unresolved", "unassessed")
                   if s in states), "faithful" if states == ["faithful"] else "unassessed")
    return {"status": status, "states": states, "reviews": reviews}


def selective_candidate(audit):
    """Propose only supported spans with retained dependencies; never release directly."""
    spans = audit.get("spans", [])
    if audit.get("findings"):
        return None
    keep = {s["index"] for s in spans if s["status"] == "supported"}
    while True:
        reduced = {s["index"] for s in spans if s["index"] in keep
                   and set(s.get("from_spans", [])) <= keep}
        if reduced == keep:
            break
        keep = reduced
    if not keep or len(keep) == len(spans):
        return None
    return {"text": " ".join(s["text"] for s in spans if s["index"] in keep),
            "retained": sorted(keep), "requires_fresh_review": True}


def reassess_revision(graph, question, context, original, prior, *, review_provider):
    candidate = prior.get("revision_candidate")
    if not candidate:
        return {"decision": "hold", "reason": "No selective revision available."}
    return assess_answer(graph, question, context, original, candidate["text"],
                         review_provider=review_provider)
