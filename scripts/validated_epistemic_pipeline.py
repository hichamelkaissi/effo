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
