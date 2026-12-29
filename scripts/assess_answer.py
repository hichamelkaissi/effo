"""Run the native EFFO engines behind a server-owned reviewer interface."""
from copy import deepcopy
from hashlib import sha256
import json
from typing import Protocol

from rdflib import Graph, URIRef
from rdflib.compare import to_canonical_graph

from scripts.answer_xray import audit as audit_answer
from scripts.epistemic_gate import decide
from scripts.faithfulness import assess
from scripts.question_xray import audit as audit_question


class TrustedReviewer(Protocol):
    def review(self, graph: Graph, binding: dict, question_text: str, answer: str) -> dict:
        """Return separately verified framing, complete span links and reviewed wording."""
        ...


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def snapshot_id(graph):
    lines = to_canonical_graph(graph).serialize(format="nt").splitlines()
    return digest("\n".join(sorted(lines)))


def review_binding(graph, question, context, question_text, answer):
    return {
        "snapshot": snapshot_id(graph),
        "question": str(question),
        "context": str(context),
        "question_text_sha256": digest(question_text),
        "answer_sha256": digest(answer),
    }


def dependency_defects(graph, gate, context):
    findings = []
    record, scope = (URIRef(gate[key]) for key in ("record", "scope"))
    fidelity = assess(graph, record, scope, context)
    if fidelity["status"] != "faithful":
        findings.append(f"Encoding review for {record} is {fidelity['status']}.")
    for item, check in gate.get("evidence_faithfulness", {}).items():
        if check["status"] != "faithful":
            findings.append(f"Encoding review for evidence {item} is {check['status']}.")
    source = gate.get("transfer", {}).get("source")
    if source:
        findings.extend(dependency_defects(graph, source, URIRef(source["scope"])))
    for pair in gate.get("meaning_reviews", []):
        for side in (pair["left"], pair["right"]):
            if assess(graph, URIRef(side["interpretation"]), URIRef(side["source"]),
                      URIRef(side["context"]))["status"] != "faithful":
                findings.append(f"Passage interpretation {side['interpretation']} needs a faithful encoding review.")
    return findings


def span_defects(graph, span, readings, conditions, context):
    gate = span["gate"]
    if gate["use"] != "attribution" and gate["scope"] != str(context):
        return ["The scoped warrant belongs to a different evaluation context."]
    keys = {"scope": gate["scope"], **gate.get("qualifications", {})}
    keys.update({"premise:" + value: value for value in gate["premises"]})
    keys.update({"limitation:" + value: value for value in gate["limitations"]})
    keys.update(conditions)
    expressed = span["expressed_qualifications"]
    # Bind meanings to the reviewed wording for this use, even when two
    # independent readings share the same qualification prefix.
    meanings = readings[span["reviewed_reading"]].get("qualification_meanings")
    if not isinstance(meanings, dict) or any(
        meanings.get(key) != meaning or key not in expressed for key, meaning in keys.items()
    ):
        return ["The independent wording review omits or misidentifies a material qualification."]
    return dependency_defects(graph, gate, context)


def assess_answer(graph, question, context, question_text, answer, *, reviewer, revise=False):
    """Assess the exact proposed text. Reviewers must be supplied by trusted host code."""
    if graph.context_aware:
        raise ValueError("Provide one explicitly selected and reviewed RDF graph")
    snapshot = Graph() + graph
    binding = review_binding(snapshot, question, context, question_text, answer)
    reviewed = deepcopy(reviewer.review(Graph() + snapshot, dict(binding), question_text, answer))
    if (not isinstance(reviewed, dict) or reviewed.get("binding") != binding
            or not isinstance(reviewed.get("links"), list) or reviewed.get("coverage") != "complete"
            or not isinstance(reviewed.get("question"), dict) or not isinstance(reviewed.get("readings"), list)):
        return {"decision": "hold", "binding": binding, "findings": ["A complete, bound independent review is required."]}
    review_id = digest(json.dumps(reviewed, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
    framing = audit_question(snapshot, question, context, question_text, reviewed["question"], decide)
    readings = reviewed["readings"]
    report = audit_answer(snapshot, answer, readings, reviewed["links"], evaluation_context=context)
    conditions = {"question-condition:" + item["proposition"]: item["proposition"] for item in framing["conditions"]}
    for span in report["spans"]:
        if span["status"] == "supported":
            defects = span_defects(snapshot, span, readings, conditions, context)
            if defects:
                span["status"] = "hold"
                span["findings"].extend(defects)
    blocked = {span["index"] for span in report["spans"] if span["status"] != "supported"}
    while True:
        affected = {span["index"] for span in report["spans"] if blocked.intersection(span.get("from_spans", []))}
        if affected <= blocked:
            break
        blocked.update(affected)
    for span in report["spans"]:
        if span["index"] in blocked and span["status"] == "supported":
            span["status"] = "hold"
            span["findings"].append("A material inference premise requires review.")
    if framing["disposition"] not in {"well-posed", "conditional"} or framing["answerability"] != "answerable":
        report["findings"].append("The reviewed question does not license an answer in this context.")
    release = bool(report["spans"]) and not report["findings"] and not blocked
    report.update(decision="release" if release else "hold", binding=binding,
                  review_sha256=review_id, question=framing)
    if revise and not release and blocked and not report["findings"]:
        retained = [span["text"] for span in report["spans"] if span["index"] not in blocked]
        if retained:
            candidate = "\n".join(retained)
            report["revision"] = {
                "answer": candidate,
                "assessment": assess_answer(snapshot, question, context, question_text, candidate, reviewer=reviewer),
            }
    return report
