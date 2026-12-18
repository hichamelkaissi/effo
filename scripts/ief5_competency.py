"""IEF5 bounded, read-only vocabulary and two-link structural diagnostic.

Conclusions are candidate descriptions, never economic facts or stress propagation.
No appeal to missing-as-false, unique names, transitive economic dependence or
unspecified direction. All results are scoped to a single explicit network view.
"""
from pathlib import Path
import argparse
import json
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:ief5:fixture:')
TBOX = Path('ontology/domains/international-economics-finance/international-financial-markets-exposures.ttl')
DATA = Path('tests/fixtures/international-economics-finance/ief5_hypothetical_cases.ttl')
SHAPES = Path('constraints/domains/international-economics-finance/financial-markets-exposures-review.ttl')


def closure(schema, data):
    """Limited RDFS entailment of supplied schema; NOT a DL reasoner."""
    triples = set(data)
    subclass = {(s, o) for s, _, o in schema.triples((None, RDFS.subClassOf, None))}
    subprop = {(s, o) for s, _, o in schema.triples((None, RDFS.subPropertyOf, None))}
    for hierarchy in (subclass, subprop):
        while True:
            extra = {(a, c) for a, b in hierarchy for x, c in hierarchy if b == x}
            if extra <= hierarchy:
                break
            hierarchy |= extra
    domains = dict((s, o) for s, _, o in schema.triples((None, RDFS.domain, None)))
    ranges = dict((s, o) for s, _, o in schema.triples((None, RDFS.range, None)))
    for s, p, o in list(triples):
        for q, super_q in subprop:
            if p == q:
                triples.add((s, super_q, o))
    for s, p, o in list(triples):
        if p in domains:
            triples.add((s, RDF.type, domains[p]))
        if p in ranges:
            triples.add((o, RDF.type, ranges[p]))
    for s, p, o in list(triples):
        if p == RDF.type:
            for sub, sup in subclass:
                if o == sub:
                    triples.add((s, RDF.type, sup))
    return triples


def _one(g, s, p):
    values = set(g.objects(s, p))
    return next(iter(values)) if len(values) == 1 else None


def two_step_candidates(g):
    """Emit reviewed-only hypothetical length-2 paths, separated by view and context.

    Link membership, origin, destination and context must each be unique and
    explicitly present; candidates do not become inferred RDF facts.
    """
    out = set()
    for view in set(g.subjects(RDF.type, E.InternationalFinancialNetworkView)) | set(g.subjects(RDF.type, E.ScopedNetworkViewDescription)):
        ctx = _one(g, view, E.scopedNetworkViewDescriptionContext)
        if ctx is None:
            continue
        links = []
        for link in set(g.objects(view, E.scopedNetworkViewDescriptionLink)):
            if (link, RDF.type, E.CrossBorderNetworkLinkDescription) not in g and (link, RDF.type, E.ScopedNetworkLinkDescription) not in g:
                continue
            source = _one(g, link, E.scopedNetworkLinkDescriptionFrom)
            target = _one(g, link, E.scopedNetworkLinkDescriptionTo)
            if source is None or target is None or _one(g, link, E.scopedNetworkLinkDescriptionContext) != ctx:
                continue
            links.append((link, source, target))
        for l1, a, b in links:
            for l2, c, d in links:
                if l1 != l2 and b == c and a != d:
                    out.add((str(view), str(ctx), str(a), str(d), str(l1), str(l2)))
    return [dict(view=v, context=c, origin=a, destination=b, witnesses=[w1, w2],
                 qualification='candidate_two_step_path_not_contagion_or_realised_flow')
            for v, c, a, b, w1, w2 in sorted(out)]


def assess(root=ROOT):
    schema = Graph().parse(root / TBOX, format='turtle')
    example = Graph().parse(root / DATA, format='turtle')
    before = set(example)
    consequences = closure(schema, example)
    expected = {
        'funding_is_international_relation': (H.funding, RDF.type, E.InternationalEconomicRelationDescription),
        'funding_flow_has_ief1_financial_type': (H.flow, RDF.type, E.InternationalFinancialFlowDescription),
        'exposure_is_external_position': (H.exposure, RDF.type, E.ExternalPositionDescription),
        'mismatch_is_hypothesis': (H.mismatch, RDF.type, E.InternationalMechanismDescription),
        'mobility_is_hypothesis': (H.mobility, RDF.type, E.InternationalMechanismDescription),
        'view_is_information': (H.view, RDF.type, E.InformationContent),
        'links_are_information': (H.l1, RDF.type, E.InformationContent),
        'premise_is_parent_premise': (H.mismatch, E.externalMechanismPremise, H.premise),
        'result_is_parent_conclusion': (H.mismatch, E.externalMechanismConclusion, H.claimedResult),
    }
    forbidden = {
        'no_actual_loan': (H.funding, RDF.type, E.Loan),
        'no_payment': (H.funding, RDF.type, E.PaymentActivity),
        'no_observed_loss': (H.exposure, RDF.type, E.LossOccurrence),
        'no_actual_stress': (H.l1, RDF.type, E.FinancialNetworkStressTransmissionHypothesis),
        'no_universal_validity': (H.mismatch, RDF.type, E.ScientificResult),
        'no_adopted_premise': (H.mismatch, E.applicationPremise, H.premise),
        'no_link_transitive_rdf': (H.l1, E.scopedNetworkLinkDescriptionTo, H.fundC),
        'no_financial_flow_from_care_link': (H.cl1, RDF.type, E.InternationalFinancialFlowDescription),
        'no_automatic_cross_border_care': (H.cl1, RDF.type, E.CrossBorderNetworkLinkDescription),
        'no_automatic_financial_care_view': (H.careView, RDF.type, E.InternationalFinancialNetworkView),
    }
    failures = ['missing '+n for n, t in expected.items() if t not in consequences]
    failures += ['unexpected '+n for n, t in forbidden.items() if t in consequences]
    candidates = two_step_candidates(example)
    if {(r['origin'], r['destination']) for r in candidates} != {
        (str(H.bankA), str(H.fundC)), (str(H.hospital), str(H.supplier))}:
        failures.append('unexpected candidates or context leakage')
    if set(example) != before:
        failures.append('input mutated')
    return {'stage': 'IEF5', 'status': 'passed' if not failures else 'failed',
            'expected_checks': len(expected), 'forbidden_checks': len(forbidden),
            'candidates': candidates, 'failures': failures,
            'input_unchanged': set(example) == before,
            'independent_unseen_paper_competence': 'unassessed',
            'independent_owl_dl_reasoner': 'unassessed'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--strict', action='store_true')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    result = assess(a.root)
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2, sort_keys=True))
    if a.strict and result['status'] != 'passed':
        raise SystemExit(1)

if __name__ == '__main__':
    main()
