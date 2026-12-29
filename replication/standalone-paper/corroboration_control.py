"""Cross three review conditions on the post-v1.1.0 two-paper fixture."""
import argparse
import importlib
import itertools
import json
import sys
from pathlib import Path

from rdflib import Namespace


def run(root):
    sys.path[:0] = [str(root), str(root / "tests")]
    fixtures = importlib.import_module("test_evidence_review")
    e, g, x = fixtures.E, fixtures.G, fixtures.X
    d = Namespace("urn:demand:")
    output = []
    projections = set()
    for meaning, independent, shared in itertools.product([False, True], repeat=3):
        case = fixtures.GateReviewTests()
        case.setUp()
        case.second_route()
        case.comparable_sources()
        if not meaning:
            case.graph.remove((x.r, g.meaningReview, d.comparison))
        if independent:
            case.independence()
        case.graph.add((x.item, g.dataset, x.dataset1))
        case.graph.add((x.item2, g.dataset, x.dataset1 if shared else x.dataset2))
        projection = tuple(sorted((str(w), str(i), str(s))
            for w in case.graph.objects(x.r, e.guardianDispositionWarrant)
            for i in case.graph.objects(w, e.guardianWarrantEvidence)
            for s in case.graph.objects(i, e.evidenceSource)))
        assert len(projection) == 2
        projections.add(projection)
        decision = case.gate("corroboration")["decision"]
        expected = "allow-as-corroborated" if meaning and independent and not shared else "unresolved"
        assert decision == expected, (meaning, independent, shared, decision)
        output.append(dict(meaning_review_linked=meaning, independence_review=independent,
                           shared_dataset=shared, decision=decision))
    assert len(projections) == 1
    return dict(distinct_warrant_evidence_source_projections=len(projections), conditions=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, help="EFFO checkout at 11f655e626c7")
    print(json.dumps(run(parser.parse_args().repository.resolve()), indent=2))
