"""Run a local, synthetic example through active SHACL and the EFFO release API."""
import json

from rdflib import Dataset, Namespace

from scripts.assess_answer import assess_answer, snapshot_id
from scripts.shacl_profiles import NATIVE, ROOT, merged_shapes, validate_profile

X = Namespace("urn:effo:demo:")
QUESTION = "What lending change does the example register report?"
ATTRIBUTED = "According to the register, lending fell."
OVERCLAIM = "The fall in lending proves that the policy caused a recession."


class FixtureReviewer:
    """Serve only the independently specified reading of the synthetic passage."""

    def __init__(self, reviewed_graph):
        self.snapshot = snapshot_id(reviewed_graph)

    def review(self, graph, binding, question_text, answer):
        if binding["snapshot"] != self.snapshot or question_text != QUESTION:
            return {}
        return {
            "binding": binding,
            "coverage": "complete",
            "links": [],
            "question": {
                "record": str(X.questionReview), "original": QUESTION, "coverage": "reviewed",
                "answerability": "answerable",
                "commitments": [{"role": "inquiry", "origin": "explicit", "proposition": str(X.lendingFall)}],
            },
            "readings": [{
                "use": "attribution", "record": str(X.statement), "scope": str(X.register),
                "proposition": str(X.lendingFall), "clause": "lending fell.",
                "qualifiers": [["scope", "According to the register,"]],
                "qualification_meanings": {"scope": str(X.register)},
            }],
        }


def main():
    dataset = Dataset()
    graph = dataset.default_graph
    graph.parse(ROOT / "validation/examples/epistemology/reviewed_release_demo.ttl")
    shapes = merged_shapes([ROOT / "constraints" / name for name in (
        "provenance.ttl", "epistemology/question-xray.ttl", "epistemology/faithfulness.ttl",
    )])
    conforms, _, detail = validate_profile(dataset, shapes, NATIVE)
    if not conforms:
        raise SystemExit(detail)
    reviewer = FixtureReviewer(graph)
    results = {
        name: assess_answer(graph, X.question, X.scope, QUESTION, text, reviewer=reviewer, revise=True)
        for name, text in (("attributed", ATTRIBUTED), ("overclaim", OVERCLAIM),
                           ("mixed", f"{ATTRIBUTED} {OVERCLAIM}"))
    }
    if (results["attributed"]["decision"] != "release" or results["overclaim"]["decision"] != "hold"
            or results["mixed"]["decision"] != "hold"
            or results["mixed"].get("revision", {}).get("assessment", {}).get("decision") != "release"):
        raise SystemExit(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
