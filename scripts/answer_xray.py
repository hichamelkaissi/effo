"""Audit draft wording against independently reviewed readings and an EFFO snapshot."""
import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re

from rdflib import BNode, Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import DCTERMS, XSD

from scripts.epistemic_gate import USES, decide
from scripts.evidence_review import G, Review
from scripts.meaning_review import linked_meanings

# A unit is a sentence or a line (including a Markdown heading). Unknown fragments
# remain in the report. Offsets always refer to the original Unicode string.
UNITS = re.compile(r"[^\n]+?(?:[.!?](?=\s|$)|(?=\n|$))")
CONNECTOR = re.compile(r"(?:(?:Therefore|Thus|Hence|Consequently),?|So,)\s+", re.IGNORECASE)


def sentence_case(text):
    return text[:1].upper() + text[1:]


def match_reading(text, reading):
    """Accept only an entire reviewed clause, with zero or more reviewed prefixes."""
    rest = text
    missing = []
    for key, phrase in reading["qualifiers"]:
        prefix = phrase + " "
        if rest.startswith(prefix) or rest.startswith(sentence_case(prefix)):
            rest = rest[len(prefix):]
        else:
            missing.append(key)
    clause = reading["clause"]
    if rest in (clause, sentence_case(clause)):
        return missing
    return None


def validate_readings(readings):
    if not isinstance(readings, list):
        raise ValueError("The reviewed readings must be a JSON array.")
    for reading in readings:
        if not isinstance(reading, dict):
            raise ValueError("Each reviewed reading must be an object.")
        for key in ("clause", "use", "proposition", "scope", "record"):
            if not isinstance(reading.get(key), str) or not reading[key].strip():
                raise ValueError(f"Missing or empty reading field: {key}")
        qualifiers = reading.get("qualifiers")
        if not isinstance(qualifiers, list) or any(
            not isinstance(pair, (list, tuple)) or len(pair) != 2
            or any(not isinstance(value, str) or not value.strip() or value != value.strip()
                   for value in pair) for pair in qualifiers
        ):
            raise ValueError("Supply an ordered list of [qualification key, wording] pairs.")
        alternatives = reading.get("possible_alternatives", [])
        if not isinstance(alternatives, list) or any(
            not isinstance(item, str) or not item.strip() for item in alternatives
        ):
            raise ValueError("Possible alternatives must be an array of review questions.")
        if len(dict(qualifiers)) != len(qualifiers):
            raise ValueError("Qualification keys must be unique within a reading.")


def inspect_unit(graph, text, readings, *, evaluation_context=None, strict_fidelity=False):
    matches = []
    for index, reading in enumerate(readings):
        missing = match_reading(text, reading)
        if missing is not None:
            matches.append((reading, missing, index))
    exact = [match for match in matches if not match[1]]
    candidates = exact or matches
    if len(candidates) != 1:
        reason = "Ambiguous reviewed wording." if candidates else "No reviewed wording matches this span."
        return {"status": "unassessed", "findings": [reason]}
    reading, omitted, reading_index = candidates[0]
    use = reading["use"]
    if use not in USES:
        return {"status": "unassessed", "findings": [f"No gate rule for use '{use}'."]}
    review = decide(graph, use, *(URIRef(reading[k]) for k in ("proposition", "scope", "record")),
                    explain=True, evaluation_context=evaluation_context, strict_fidelity=strict_fidelity)
    required = {"scope", *review.get("qualifications", {})}
    required.update("premise:" + p for p in review["premises"])
    required.update("limitation:" + value for value in review["limitations"])
    phrases = dict(reading["qualifiers"])
    absent = sorted(required - phrases.keys())
    findings = []
    allowed = review["decision"].startswith("allow-")
    if not allowed:
        findings.append(review["reason"])
    if absent:
        findings.append("The reviewed reading lacks wording for: " + ", ".join(absent))
    if "scope" in omitted:
        findings.append({
            "attribution": "The answer presents the proposition directly and omits the source attribution.",
            "model": "The conclusion has lost its model context.",
            "empirical-cause": "The conclusion extends beyond the scope of its causal review.",
        }.get(use, "The conclusion omits its reviewed setting."))
    if any(key.startswith("premise:") for key in omitted):
        findings.append("The conclusion drops a premise required for this use.")
    dropped_limits = {key.removeprefix("limitation:") for key in omitted if key.startswith("limitation:")}
    meaning_conditions = {pair["condition"] for pair in review.get("meaning_reviews", [])}
    if dropped_limits & meaning_conditions:
        findings.append("The comparison drops the condition or conversion that aligns the two meanings.")
    if dropped_limits - meaning_conditions:
        findings.append("The conclusion drops a reviewed limitation.")
    if omitted and not findings:
        findings.append("The answer drops a reviewed qualification.")
    result = {"status": "hold" if findings else "supported", "gate": review,
              "reviewed_reading": reading_index,
              "findings": findings, "omitted": {k: phrases[k] for k in omitted},
              "expressed_qualifications": {k: v for k, v in phrases.items() if k not in omitted}}
    from scripts.faithfulness import reporting
    result["reporting_faithfulness"] = reporting(omitted, absent)
    if reading.get("possible_alternatives"):
        result["possible_alternatives"] = reading["possible_alternatives"]
    if allowed and not absent and omitted:
        words = [*phrases.values(), reading["clause"]]
        result["qualified_wording"] = sentence_case(" ".join(words))
    return result


def check_inference(graph, unit, sources):
    """Check nominated premises jointly against one matching rule or causal warrant."""
    target = unit.get("gate", {})
    if target.get("use") == "attribution" or not target.get("decision", "").startswith("allow-"):
        return "No reviewed inference licenses this conclusion from the cited spans."
    if target["use"] in {"agreement", "contradiction"}:
        witnesses = {(side["assertion"], side["source"], side["proposition"])
                     for pair in target["meaning_reviews"] for side in (pair["left"], pair["right"])}
        cited = set()
        for source in sources:
            premise = source.get("gate", {})
            if source["status"] != "supported" or premise.get("use") != "attribution":
                return "A cited span does not match either reviewed source attribution."
            cited.add((premise["record"], premise["scope"], premise["proposition"]))
        if cited != witnesses:
            return "The comparison step must link both reviewed source attributions."
        return None
    for source in sources:
        if source["status"] != "supported":
            return "A cited answer span is unresolved."
        premise = source["gate"]
        if target["use"] == "transfer":
            source_review = target.get("transfer", {}).get("source", {})
            if all(premise.get(k) == source_review.get(k) for k in ("use", "proposition", "scope", "record")):
                continue
        if premise["use"] == "attribution":
            return "Attribution establishes what was stated. Using its content as a premise needs a separate warrant."
        if (premise["use"] in {"observation", "association"} and target["use"] in {"empirical-cause", "corroboration"}
                and premise["scope"] == target["scope"]):
            continue  # The proposition must still belong to an eligible warrant below.
        if (premise["use"], premise["scope"], premise["model"]) != (target["use"], target["scope"], target["model"]):
            return "The cited premise needs a warrant for transfer between uses, models or contexts."
    propositions = {source["gate"]["proposition"] for source in sources}
    if target["proposition"] in propositions:
        return "The proposed step uses its own conclusion as a premise."
    grounds = [target["premises"]] if target["use"] == "model" else target["warrants"].values()
    if not any(propositions.issubset(terms) for terms in grounds):
        return "No matching reviewed rule or warrant uses the cited propositions together as premises."
    if target["use"] != "transfer":
        error, review = linked_meanings(Review(graph), [source["gate"] for source in sources], target)
        if review is not None:
            unit["inference_meaning_reviews"] = review["meaning_reviews"]
        if error:
            return error
        if review:
            missing = [c for c in review["limitations"] if "limitation:" + c not in unit.get("expressed_qualifications", {})]
            if missing:
                return "The linked inference drops a required comparison condition: " + ", ".join(sorted(set(missing)))
    return None


def attach_proposals(graph, units, proposals):
    """An untrusted interpretation can be assessed hypothetically, never grant release."""
    indexed = {(unit["start"], unit["end"]): unit for unit in units}
    if not isinstance(proposals, list):
        raise ValueError("Span proposals must be a JSON array.")
    for candidate in proposals:
        fields = ("text", "use", "proposition", "scope", "record", "speaker", "polarity", "population", "period")
        if (not isinstance(candidate, dict) or any(not isinstance(candidate.get(k), str)
                or not candidate[k].strip() for k in fields)
                or any(type(candidate.get(k)) is not int for k in ("start", "end"))):
            raise ValueError("Supply exact offsets, text and all semantic fields for each proposed span.")
        unit = indexed.get((candidate["start"], candidate["end"]))
        if unit is None or unit["text"] != candidate["text"]:
            raise ValueError("A proposal does not match a current answer span.")
        use = candidate["use"]
        hypothetical = decide(graph, use, *(URIRef(candidate[k]) for k in ("proposition", "scope", "record")),
                              explain=True) if use in USES else None
        unit.setdefault("proposed_readings", []).append(dict(mapping=candidate, hypothetical_gate=hypothetical))


def material_links(units, dependencies):
    """Find dependencies visible in licensed symbolic grounds and answer spans."""
    for target in units:
        gate = target.get("gate")
        if not gate or target["status"] != "supported":
            continue
        witnesses = {(side["assertion"], side["source"], side["proposition"])
                     for pair in gate.get("meaning_reviews", []) for side in (pair["left"], pair["right"])
                     if side and gate["use"] in {"agreement", "contradiction"}}
        warrants = list(gate.get("warrants", {}).values())
        premises = set(gate["premises"]) if gate["use"] == "model" else (
            set.intersection(*(set(route) for route in warrants)) if warrants else set())
        origin = gate.get("transfer", {}).get("source")
        for source in units:
            claim = source.get("gate")
            if not claim or source["index"] == target["index"]:
                continue
            witness = (claim["record"], claim["scope"], claim["proposition"])
            source_result = origin and all(claim[key] == origin[key] for key in ("record", "scope", "proposition", "use"))
            if witness in witnesses or source_result or claim["proposition"] in premises:
                if source["index"] not in dependencies[target["index"]]:
                    yield source["index"], target["index"]


def audit(graph, answer, readings, links=None, *, proposals=None, evaluation_context=None,
          check_material_links=False, strict_fidelity=False):
    """Return an independent JSON audit. Links are (premise, conclusion) span indices."""
    validate_readings(readings)
    units = []
    dependencies = {}
    for match in UNITS.finditer(answer):
        raw = match.group().strip()
        if not raw:
            continue
        start = match.start() + len(match.group()) - len(match.group().lstrip())
        body = re.sub(r"^#{1,6}\s+", "", raw)
        connector = CONNECTOR.match(body)
        idx = len(units)
        unit = inspect_unit(graph, body[connector.end():] if connector else body, readings,
                            evaluation_context=evaluation_context, strict_fidelity=strict_fidelity)
        unit.update(index=idx, start=start, end=start + len(raw), text=raw)
        units.append(unit)
        dependencies[idx] = set()
        if connector and idx:
            dependencies[idx].add(idx - 1)
        elif connector:
            unit["findings"].append("The inference has no preceding premise.")
            unit["status"] = "hold"
    review_links = links is None and any(not dependencies[i] for i in range(1, len(units)))
    if links is None:
        links = []
    if not isinstance(links, (list, tuple)):
        raise ValueError("Links must be an array of span pairs.")
    for pair in links:
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or any(type(i) is not int or i not in dependencies for i in pair)):
            raise ValueError("Each link must identify two existing zero-based span indices.")
        source, target = pair
        dependencies[target].add(source)
    if check_material_links:
        for source, target in list(material_links(units, dependencies)):
            dependencies[target].add(source)
            units[target]["status"] = "hold"
            units[target]["findings"].append("A material dependency between reviewed spans is missing from the link catalogue.")
    sorter = TopologicalSorter(dependencies)
    try:
        sorter.prepare()
    except CycleError:
        # Independent, acyclic components can still be audited.
        pass
    visited = set()
    while sorter.is_active():
        ready = sorter.get_ready()
        if not ready:
            break
        for idx in ready:
            visited.add(idx)
            indices = sorted(dependencies[idx])
            if indices:
                units[idx]["from_spans"] = indices
                issue = check_inference(graph, units[idx], [units[i] for i in indices])
                if issue:
                    units[idx]["status"] = "hold"
                    units[idx]["findings"].append(issue)
            sorter.done(idx)
    for idx in dependencies.keys() - visited:
        units[idx].update(status="hold", from_spans=sorted(dependencies[idx]))
        units[idx]["findings"].append("This inference depends on a cycle.")
    if proposals is not None:
        attach_proposals(graph, units, proposals)
    for unit in units:
        review = unit.get("gate")
        if unit["status"] != "hold" or not review:
            continue
        alternatives = set()
        attributions = {(side["assertion"], side["source"], side["proposition"])
                        for pair in review.get("meaning_reviews", []) for side in (pair["left"], pair["right"])
                        if side}
        for reading in readings:
            separate = (reading["use"] == "attribution" and
                        (reading["record"], reading["scope"], reading["proposition"]) in attributions)
            if not separate and (reading["proposition"] != review["proposition"] or reading["use"] == review["use"]
                    or reading["use"] not in {"observation", "association", "hypothesis", "attribution"}
                    or (reading["use"] != "attribution" and reading["scope"] != review["scope"])):
                continue
            wording = sentence_case(" ".join([*(v for _, v in reading["qualifiers"]), reading["clause"]]))
            if inspect_unit(graph, wording, readings, evaluation_context=evaluation_context,
                            strict_fidelity=strict_fidelity)["status"] == "supported":
                alternatives.add(wording)
        if alternatives:
            unit["independently_supported_wordings"] = sorted(alternatives)
    findings = []
    if not units:
        findings.append("The answer has no assessable spans.")
    if review_links:
        findings.append("Review implicit links between spans; supply the links or an empty list for independent claims.")
    release = not findings and all(unit["status"] == "supported" for unit in units)
    return {"decision": "release" if release else "hold", "findings": findings, "spans": units}


def annotation_graph(answer, report):
    """Export a separate W3C Web Annotation graph with Unicode character selectors."""
    oa = Namespace("http://www.w3.org/ns/oa#")
    graph = Graph()
    graph.bind("oa", oa)
    document, collection = BNode(), BNode()
    graph.add((document, RDF.value, Literal(answer)))
    graph.add((collection, DCTERMS.type, Literal(report["decision"])))
    for finding in report["findings"]:
        graph.add((collection, DCTERMS.description, Literal(finding)))
    nodes = [BNode() for _ in report["spans"]]
    for node, span in zip(nodes, report["spans"]):
        target, selector = BNode(), BNode()
        graph.add((collection, DCTERMS.hasPart, node))
        graph.add((node, RDF.type, oa.Annotation))
        graph.add((node, oa.hasTarget, target))
        graph.add((target, RDF.type, oa.SpecificResource))
        graph.add((target, oa.hasSource, document))
        graph.add((target, oa.hasSelector, selector))
        graph.add((selector, RDF.type, oa.TextPositionSelector))
        graph.add((selector, oa.start, Literal(span["start"], datatype=XSD.nonNegativeInteger)))
        graph.add((selector, oa.end, Literal(span["end"], datatype=XSD.nonNegativeInteger)))
        graph.add((node, DCTERMS.type, Literal(span["status"])))
        body = BNode()
        graph.add((node, oa.hasBody, body))
        graph.add((body, RDF.type, oa.TextualBody))
        graph.add((body, RDF.value, Literal(json.dumps(span, ensure_ascii=False), datatype=RDF.JSON)))
        for finding in span["findings"]:
            graph.add((node, DCTERMS.description, Literal(finding)))
        for idx in span.get("from_spans", []):
            graph.add((node, DCTERMS.references, nodes[idx]))
        if "gate" in span:
            graph.add((node, DCTERMS.references, URIRef(span["gate"]["record"])))
            for pair in span["gate"].get("meaning_reviews", []) + span.get("inference_meaning_reviews", []):
                graph.add((node, G.meaningReview, URIRef(pair["review"])))
            for route in span["gate"].get("routes", []):
                argument = BNode()
                graph.add((node, G.reviewedArgument, argument))
                graph.add((argument, DCTERMS.references, URIRef(route["warrant"])))
                for issue in route["issues"]:
                    graph.add((argument, DCTERMS.description, Literal(issue)))
                for item in route["evidence"]:
                    graph.add((argument, G.reviewedEvidence, URIRef(item)))
                for objection in route["objections"]:
                    graph.add((argument, G.reviewedChallenge, URIRef(objection["record"])))
                for diagnostic in route["diagnostics"]:
                    graph.add((argument, G.reviewedDiagnostic, URIRef(diagnostic["review"])))
    return graph


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Independently reviewed EFFO Turtle graph")
    parser.add_argument("readings", type=Path, help="Independently reviewed wording catalogue (JSON)")
    parser.add_argument("answer", type=Path, help="Actual final answer as UTF-8 text")
    parser.add_argument("--links", type=Path, help="Additional implied premise/conclusion pairs (JSON)")
    parser.add_argument("--proposals", type=Path, help="Untrusted proposed span interpretations (JSON)")
    parser.add_argument("--format", choices=("json", "turtle"), default="json")
    args = parser.parse_args()

    def load_json(path):
        return json.loads(path.read_text(encoding="utf-8"))

    try:
        graph = Graph().parse(data=args.snapshot.read_text(encoding="utf-8"), format="turtle",
                              publicID=args.snapshot.resolve().as_uri())
        answer = args.answer.read_bytes().decode("utf-8")
        result = audit(graph, answer, load_json(args.readings),
                       load_json(args.links) if args.links else None,
                       proposals=load_json(args.proposals) if args.proposals else None)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.format == "turtle":
        print(annotation_graph(answer, result).serialize(format="turtle"))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["decision"] == "release" else 1


if __name__ == "__main__":
    raise SystemExit(main())
