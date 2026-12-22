"""Canonical assertions for EFFO's cross-domain authoring vocabulary."""
import csv
from collections import Counter
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from rdflib import BNode, Literal, Namespace, RDF, RDFS, URIRef, XSD


EFFO = Namespace("https://w3id.org/effo/")
VOCAB = Namespace(str(EFFO) + "vocabulary/")
REGISTRY = Path(__file__).resolve().parents[1] / "registry/authoring-generalisation"
LEDGER = URIRef("urn:effo:authoring-generalisation:dataset")


def rows(filename):
    with (REGISTRY / filename).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def terms(field):
    return tuple(EFFO[value] for value in field.split())


@dataclass(frozen=True)
class Classification:
    scope: str
    topic: str
    form: str

    @property
    def identifier(self):
        return VOCAB[f"classification/{self.scope}/{self.form}/{self.topic}"]

    def attributes(self):
        family = self.scope.startswith("model/")
        scope = VOCAB["family/" + self.scope[6:] if family else "scope/" + self.scope]
        topic = VOCAB["topic/" + self.topic]
        yield self.identifier, RDF.type, EFFO.InformationClassification
        yield self.identifier, EFFO.classificationScope, scope
        yield self.identifier, EFFO.classificationForm, VOCAB["form/" + self.form]
        yield self.identifier, EFFO.classificationTopic, topic
        if family:
            yield scope, RDF.type, EFFO.ModelFamily
        yield topic, RDFS.label, Literal(self.topic.replace("-", " "), lang="en")


@cache
def class_rules():
    return {
        EFFO[row["class"]]: (
            terms(row["parents"]) + terms(row["form"]),
            Classification(row["scope"], row["topic"], row["classification_form"]),
        ) for row in rows("classes.tsv")
    }


@cache
def type_recipe(term):
    """Expand removed parents as well as the particular classification that replaced a type."""
    rule = class_rules().get(term)
    if rule is None:
        return frozenset([term]), frozenset()
    parents, classification = rule
    types, qualifiers = set(), {classification}
    for parent in parents:
        parent_types, parent_qualifiers = type_recipe(parent)
        types.update(parent_types)
        qualifiers.update(parent_qualifiers)
    return frozenset(types), frozenset(qualifiers)


@cache
def predicate_rules():
    return {
        EFFO[row["predicate"]]: (
            terms(row["targets"]), terms(row["domain"]), terms(row["range"]), VOCAB["role/" + row["role"]]
        ) for row in rows("predicates.tsv")
    }


@cache
def retained_signatures():
    return {EFFO[row["predicate"]]: (terms(row["domain"]), terms(row["range"]))
            for row in rows("retained-signatures.tsv")}


def type_assertions(subject, old_type):
    types, qualifiers = type_recipe(old_type)
    for current in types:
        yield subject, RDF.type, current
    for classification in qualifiers:
        yield subject, EFFO.hasClassification, classification.identifier
        yield from classification.attributes()


def check_data(dataset, ignored):
    for _, predicate, obj, graph_id in dataset.quads():
        if graph_id not in ignored and predicate in predicate_rules() and isinstance(obj, Literal):
            raise ValueError(f"Retired object property {predicate} has a literal value in {graph_id}")


def plan_changes(dataset, ignored):
    """Compute the entire change set without mutating the caller's dataset."""
    additions, removals = set(), set()
    counts = Counter(retired_type_assertions=0, retired_relation_assertions=0)
    rules = predicate_rules()
    signatures = retained_signatures()
    resource = (URIRef, BNode)
    for s, p, o, graph_id in dataset.quads():
        if graph_id in ignored:
            continue
        added = []
        if p == RDF.type and o in class_rules():
            counts["retired_type_assertions"] += 1
            removals.add((graph_id, (s, p, o)))
            added.extend(type_assertions(s, o))
        elif p in rules:
            if not isinstance(o, resource):
                raise ValueError(f"Object property {p} has a literal value in {graph_id}")
            counts["retired_relation_assertions"] += 1
            removals.add((graph_id, (s, p, o)))
            canonical, domains, ranges, role = rules[p]
            added.extend((s, target, o) for target in canonical)
            # Preserve different roles even when their projections have identical endpoints.
            qualified = BNode()
            designator = VOCAB["predicate/" + str(p).removeprefix(str(EFFO))]
            added.extend((
                (qualified, RDF.type, EFFO.QualifiedRelationRecord),
                (qualified, EFFO.qualifiedRelationSubject, s),
                (qualified, EFFO.qualifiedRelationObject, o),
                (qualified, EFFO.qualifiedRelationDesignator, designator),
                (designator, RDF.type, EFFO.RelationDesignator),
                (designator, EFFO.predicateIRI, Literal(str(p), datatype=XSD.anyURI)),
                (designator, EFFO.classificationTopic, role),
            ))
            for node, classes in ((s, domains), (o, ranges)):
                for cls in classes:
                    added.extend(type_assertions(node, cls))
        elif p in signatures:
            for node, classes in zip((s, o), signatures[p], strict=True):
                if isinstance(node, resource):
                    for cls in classes:
                        added.extend(type_assertions(node, cls))
        additions.update((graph_id, triple) for triple in added)
    return additions, removals, dict(counts)
