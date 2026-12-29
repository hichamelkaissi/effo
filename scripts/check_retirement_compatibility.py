"""Compare pre-existing import closures during a registry-backed retirement."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from rdflib import BNode, Graph, OWL, RDF, URIRef
from rdflib.compare import isomorphic, to_isomorphic

from scripts.build_alpha_candidate import committed_sources, git, resolve_commit
from scripts.inspect_ontology_modules import inventory, plan


REGISTRY = "registry/governance/property-retirements.json"
PROPERTY_KINDS = (OWL.ObjectProperty, OWL.DatatypeProperty)


def ontology_payload(graph, ontology, retired):
    """Keep vocabulary axioms and annotations, allowing retirement annotations."""
    ground = set()
    anonymous = Graph()
    for triple in graph:
        subject, predicate, _ = triple
        if subject == ontology or (predicate == OWL.deprecated and subject in retired):
            continue
        if any(isinstance(term, BNode) for term in triple):
            anonymous.add(triple)
        else:
            ground.add(triple)
    return ground, anonymous


def snapshot(root, retired):
    modules = inventory(root)
    payloads, versions = {}, {}
    for iri, module in modules.items():
        identifier = URIRef(iri)
        graph = Graph().parse(root / module["path"])
        ground, anonymous = ontology_payload(graph, identifier, retired)
        payloads[iri] = (ground, anonymous, to_isomorphic(anonymous).graph_digest() if anonymous else None)
        versions[iri] = set(graph.objects(identifier, OWL.versionIRI))
    return modules, payloads, versions


def closure_payload(payloads, closure):
    return set().union(*(payloads[iri][0] for iri in closure))


def blank_payloads_equal(before, after, old_closure, new_closure):
    def signatures(payloads, closure):
        return Counter(payloads[iri][2] for iri in closure if payloads[iri][2] is not None)

    old_signatures = signatures(before, old_closure)
    new_signatures = signatures(after, new_closure)
    if old_signatures == new_signatures:
        return True

    def changed(payloads, closure, common):
        graph = Graph()
        for iri in closure:
            _, anonymous, signature = payloads[iri]
            if signature is None:
                continue
            if common[signature]:
                common[signature] -= 1
            else:
                graph += anonymous
        return graph

    common = old_signatures & new_signatures
    return isomorphic(changed(before, old_closure, common.copy()), changed(after, new_closure, common))


def compare_retirement(baseline, current):
    registry = json.loads((current / REGISTRY).read_text(encoding="utf-8"))
    previous = json.loads((baseline / REGISTRY).read_text(encoding="utf-8"))
    def predicates(manifest):
        return {URIRef(role["predicate"]) for profile in manifest["profiles"] for role in profile["retirements"]}

    previous_profiles = {profile["authoring_profile"]: profile["legacy_profile"] for profile in previous["profiles"]}
    current_profiles = {profile["authoring_profile"]: profile["legacy_profile"] for profile in registry["profiles"]}
    combined_path = registry.get("authoring_entry_point")
    if (not previous_profiles.items() <= current_profiles.items()
            or (previous.get("authoring_entry_point") and previous["authoring_entry_point"] != combined_path)):
        raise ValueError("Previously registered profiles and their legacy entry points must remain recorded")

    retired = predicates(registry)
    previously_retired = predicates(previous)
    if not previously_retired <= retired:
        raise ValueError("Previously registered retirements must remain recorded")
    added = retired - previously_retired
    old_modules, old_payloads, old_versions = snapshot(baseline, retired)
    new_modules, new_payloads, new_versions = snapshot(current, retired)
    current_paths = {module["path"]: iri for iri, module in new_modules.items()}

    def closure(modules, iri):
        return {module["iri"] for module in plan(modules, [iri])}

    def property_counts(schema):
        return tuple(len({s for s, p, o in schema if p == RDF.type and o == kind and isinstance(s, URIRef)})
                     for kind in PROPERTY_KINDS)

    authoring_iris = set()
    profiles = []
    legacy_union = set()
    active_union = set()
    active_modules = set()
    for profile in registry["profiles"]:
        active_path = profile["authoring_profile"]
        active_iri = current_paths[active_path]
        active_closure = closure(new_modules, active_iri)
        active_modules.update(active_closure)
        authoring_iris.add(active_iri)
        authoring_iris.update(iri for iri in active_closure if "/authoring/" in new_modules[iri]["path"])
        active_schema = closure_payload(new_payloads, active_closure)
        legacy_path = profile["legacy_profile"]
        legacy_schema = closure_payload(new_payloads, closure(new_modules, current_paths[legacy_path]))
        old_objects, old_data = property_counts(legacy_schema)
        new_objects, new_data = property_counts(active_schema)
        profiles.append({
            "profile": active_path, "legacy_profile": legacy_path,
            "legacy_object_properties": old_objects, "authoring_object_properties": new_objects,
            "legacy_datatype_properties": old_data, "authoring_datatype_properties": new_data,
        })
        legacy_union.update(legacy_schema)
        active_union.update(active_schema)

    combined_iri = None
    if combined_path:
        combined_iri = current_paths[combined_path]
        combined_closure = closure(new_modules, combined_iri)
        combined_schema = closure_payload(new_payloads, combined_closure)
        if (combined_closure != active_modules | {combined_iri} or new_payloads[combined_iri][1]
                or combined_schema != active_union or any(set(triple) & retired for triple in combined_schema)):
            raise ValueError("Combined authoring profile must load the registered authoring payloads without retired predicates")
        old_objects, old_data = property_counts(legacy_union)
        new_objects, new_data = property_counts(combined_schema)
        profiles.append({
            "profile": combined_path, "legacy_profile": "union of the registered legacy profiles",
            "legacy_object_properties": old_objects, "authoring_object_properties": new_objects,
            "legacy_datatype_properties": old_data, "authoring_datatype_properties": new_data,
        })

    errors = []
    compared = 0
    authoring_compared = 0
    for iri in sorted(old_modules):
        if (iri not in new_modules or old_versions[iri] != new_versions[iri]
                or old_modules[iri]["path"] != new_modules[iri]["path"]):
            errors.append(f"{iri}: published ontology, path or version identifier changed")
            continue
        # Composition may grow with newly registered profiles. Its exact
        # current import set and payload have already been checked above.
        if iri == combined_iri:
            continue
        old_closure = closure(old_modules, iri)
        new_closure = closure(new_modules, iri)
        before = closure_payload(old_payloads, old_closure)
        after = closure_payload(new_payloads, new_closure)
        if iri in authoring_iris:
            authoring_compared += 1
            # Only axioms mentioning the newly retired predicates may leave an existing authoring closure.
            before = {triple for triple in before if not (set(triple) & added)}
        else:
            compared += 1
        if before != after:
            errors.append(f"{iri}: vocabulary payload changed ({len(before - after)} missing, {len(after - before)} added)")
        if not blank_payloads_equal(old_payloads, new_payloads, old_closure, new_closure):
            errors.append(f"{iri}: anonymous axiom payload changed")

    return {
        "legacy_closures_checked": compared,
        "existing_authoring_closures_checked": authoring_compared,
        "newly_retired_predicates": sorted(map(str, added)), "profiles": profiles, "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, help="Git commit or ref of the PR base")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    commit = resolve_commit(root, args.baseline)
    with TemporaryDirectory(prefix="effo-retirement-baseline-") as temp:
        baseline = Path(temp)
        for path, data in committed_sources(root, commit).items():
            destination = baseline / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
        registry = baseline / REGISTRY
        registry.parent.mkdir(parents=True)
        registry.write_bytes(git(root, "show", f"{commit}:{REGISTRY}"))
        report = compare_retirement(baseline, root)
    print(json.dumps({"baseline_commit": commit, **report}, indent=2))
    return bool(report["errors"])


if __name__ == "__main__":
    sys.exit(main())
