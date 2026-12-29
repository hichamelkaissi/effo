"""Replay the demand review and assess three frozen, source-grounded cases."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEMAND = "validation/examples/epistemology/demand_meaning_comparison.ttl"
REFERENCE_FIXTURES = (
    DEMAND,
    "replication/standalone-paper/risk_case.ttl",
    "validation/examples/epistemology/guardian_reassessment_accountability_phase6.ttl",
)


def input_path(name):
    return HERE / ("ipm_replay_" + Path(name).name)


def read_json(name):
    return json.loads(input_path(name).read_text(encoding="utf-8"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def same(observed, expected, name):
    require(observed == expected, f"{name}: expected {expected!r}, observed {observed!r}")


def verify_hashes(directory, files, label):
    for filename, digest in files.items():
        path = directory / filename
        require(path.is_file() and sha256(path) == digest, f"{label} differs or is missing: {filename}")


@cache
def verify_inputs():
    baseline = read_json("baseline.json")
    lock = read_json("input-lock.json")
    locked_files = {input_path(name).name: digest for name, digest in lock["sha256"].items()}
    verify_hashes(HERE, locked_files, "Locked evaluation input")
    protocol = read_json("protocol.json")
    expected = read_json("expected.json")
    same(set(protocol["unseen"]), set(expected["unseen"]), "Case inventories")
    for case in protocol["unseen"].values():
        require(case["fixture"] in lock["sha256"], f"Fixture missing from lock: {case['fixture']}")
    return baseline, protocol, expected


@cache
def released_terms():
    from rdflib import Graph, URIRef

    release = Graph().parse(ROOT / "effo-complete.ttl", format="turtle")
    return {term for triple in release for term in triple if isinstance(term, URIRef)}


@cache
def procedural_terms():
    from rdflib import Graph, URIRef

    prefixes = ("urn:effo:gate:", "urn:effo:empirical-adoption:", "urn:effo:guardian-accountability:phase6:")
    # The existing objection test uses these two procedural terms in an inline graph.
    terms = {URIRef("urn:effo:gate:" + term) for term in ("affectedGround", "threat")}
    for path in REFERENCE_FIXTURES:
        graph = Graph().parse(ROOT / path, format="turtle")
        terms.update(term for triple in graph for term in triple
                     if isinstance(term, URIRef) and str(term).startswith(prefixes))
    return terms


def check_fixture(graph):
    from rdflib import RDF, RDFS, URIRef

    approved = released_terms() | procedural_terms()
    data_predicates = {RDF.type, RDFS.label, RDFS.seeAlso}
    terms = set()
    for subject, predicate, obj in graph:
        require(str(subject).startswith("urn:ipm:"), f"Unexpected fixture subject: {subject}")
        require(predicate in data_predicates or predicate in approved,
                f"Unrecognized fixture predicate: {predicate}")
        if predicate == RDF.type:
            require(obj in approved, f"Unrecognized fixture type: {obj}")
        terms.update(term for term in (predicate, obj) if isinstance(term, URIRef) and term in approved)
    return sorted(map(str, terms))


def run_snapshot(graph, spec, expected, label):
    from rdflib import Namespace, URIRef
    from scripts.answer_xray import audit
    from scripts.epistemic_gate import decide

    requests = spec["requests"]
    gates = {}
    for name, request in requests.items():
        arguments = (URIRef(request[key]) for key in ("proposition", "scope", "record"))
        gates[name] = decide(graph, request["use"], *arguments, explain=True)
    decisions = {name: gate["decision"] for name, gate in gates.items()}
    e = Namespace("https://w3id.org/effo/")
    active_expected = dict(expected["gates"])
    for name, request in requests.items():
        if (active_expected[name] == "allow-as-attributed" and
                not list(graph.objects(URIRef(request["record"]), e.reviewStatus))):
            active_expected[name] = "unresolved"
    same(decisions, active_expected, f"{label} active gate decisions")
    result = {"historical": expected, "gates": gates,
              "changes": {name: {"historical": expected["gates"][name], "active": decision,
                                 "reason": gates[name]["reason"]}
                          for name, decision in decisions.items() if expected["gates"][name] != decision}}
    if "audit" in expected:
        report = audit(graph, spec["answer"], [requests[key] for key in spec["span_order"]], spec["links"])
        observed = {"decision": report["decision"], "spans": [span["status"] for span in report["spans"]]}
        expected_spans = list(expected["audit"]["spans"])
        if expected_spans and any(active_expected[name] != expected["gates"][name] for name in spec["span_order"]):
            # In these fixed cases the compared spans depend on their two
            # attributions, so both the assertions and the synthesis are held.
            expected_spans = ["hold"] * len(expected_spans)
        same(observed, {"decision": "hold" if "hold" in expected_spans else expected["audit"]["decision"],
                        "spans": expected_spans}, f"{label} active Answer X-ray")
        if observed != expected["audit"]:
            result["changes"]["answer_audit"] = {"historical": expected["audit"], "active": observed}
        result.update(answer=spec["answer"], answer_audit=report)
    if "meaning" in expected:
        meaning = expected["meaning"]
        reviews = gates[meaning["request"]]["meaning_reviews"]
        same([(r["review"], r["outcome"]) for r in reviews],
             [(meaning["review"], meaning["outcome"])], f"{label} decisive meaning review")
    if "transfer" in expected:
        transfer = expected["transfer"]
        gate = gates[transfer["request"]]
        same(gate["transfer"]["source"]["decision"], transfer["source"], f"{label} transfer origin")
        same(gate["transfer"]["bridges"], [transfer["bridge"]], f"{label} named bridge")
        require(transfer["reason"] in gate["reason"], f"{label} transfer did not reach the missing-bridge check")
    if "challenge" in expected:
        challenge = expected["challenge"]
        gate = gates[challenge["request"]]
        objections = [(o["record"], o["kind"]) for route in gate["routes"] for o in route["objections"]]
        same(objections, [(challenge["record"], challenge["kind"])], f"{label} decisive objection")
        require(challenge["reason"] in gate["reason"], f"{label} exact-zero claim did not reach the objection check")
    return result


def run_demand():
    from rdflib import Graph, Literal, URIRef
    from scripts.meaning_review import G

    _, protocol, expected = verify_inputs()
    spec, stages = protocol["demand"], expected["demand"]
    old = URIRef(spec["requests"]["comparison"]["record"])
    new = URIRef(spec["correct_review"])
    original = Graph().parse(ROOT / DEMAND, format="turtle")
    erroneous = Graph() + original
    erroneous.set((old, G.meaningOutcome, Literal("equivalent")))
    erroneous.set((old, G.meaningRationale, Literal(spec["error_rationale"])))
    erroneous.set((old, G.findingRelation, Literal("contradiction")))
    corrected = Graph() + erroneous
    corrected.remove((old, None, None))
    for predicate, obj in original.predicate_objects(old):
        corrected.add((new, predicate, obj))
    corrected.set((new, G.meaningRationale, Literal(spec["correction_rationale"])))

    # Only the active review can change. All source, provenance and interpretation triples are fixed.
    fixed = {triple for triple in original if triple[0] != old}
    same({triple for triple in erroneous if triple[0] != old}, fixed, "Non-review triples after erroneous review")
    same({triple for triple in corrected if triple[0] != new}, fixed, "Non-review triples after correction")
    require((old, G.findingRelation, Literal("contradiction")) in erroneous, "Historical review was lost")

    corrected_requests = {**spec["requests"], "comparison": {**spec["requests"]["comparison"], "record": str(new)}}
    results = {}
    for stage, graph, stage_spec in [
        ("original", original, spec), ("erroneous", erroneous, spec),
        ("corrected", corrected, {**spec, "requests": corrected_requests}),
    ]:
        results[stage] = run_snapshot(graph, stage_spec, stages[stage], f"demand {stage}")
    return {"stages": results, "unchanged_non_review_triples": len(fixed),
            "archived_erroneous_review": sorted(
                [[str(old), str(predicate), obj.n3()] for predicate, obj in erroneous.predicate_objects(old)]
            )}


def run_unseen(case_id):
    from rdflib import Graph, URIRef

    _, protocol, expected = verify_inputs()
    spec, target = protocol["unseen"][case_id], expected["unseen"][case_id]
    graph = Graph().parse(input_path(spec["fixture"]), format="turtle")
    vocabulary = check_fixture(graph)
    result = run_snapshot(graph, spec, target, case_id)
    result.update(domain=spec["domain"], sources=spec["sources"], fixture=spec["fixture"],
                  reused_vocabulary=vocabulary, asserted_triples=len(graph))
    if "without_objection" in target:
        reduced = Graph() + graph
        objection = URIRef(target["challenge"]["record"])
        require(any(reduced.predicate_objects(objection)), f"No objection record to remove: {objection}")
        reduced.remove((objection, None, None))
        result["counterfactual_without_objection"] = run_snapshot(
            reduced, spec, {"gates": target["without_objection"]}, f"{case_id} objection ablation"
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true", help="Check the input and EFFO hashes without RDFLib")
    parser.add_argument("--output", type=Path, help="Write the actual decisions and traces as JSON")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    try:
        baseline, protocol, _ = verify_inputs()
        report = {"mode": "active", "historical_reference": {k: v for k, v in baseline.items() if k != "files"},
                  "inputs_verified": True}
        if not args.verify_only:
            report["rdflib_version"] = importlib.metadata.version("rdflib")
            same(report["rdflib_version"], "7.5.0", "Frozen RDFLib version")
            report["pytest_version"] = importlib.metadata.version("pytest")
            same(report["pytest_version"], "8.3.5", "Pinned pytest version")
            report["python_version"] = sys.version.split()[0]
            report["github"] = {key: os.environ[key] for key in (
                "GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
            ) if key in os.environ}
            report["demand"] = run_demand()
            report["unseen"] = {case_id: run_unseen(case_id) for case_id in protocol["unseen"]}
    except (AssertionError, ImportError, importlib.metadata.PackageNotFoundError) as exc:
        parser.exit(1, f"EFFO evaluation error: {exc}\n")
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
