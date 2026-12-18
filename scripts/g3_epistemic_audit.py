"""G3: conservative, read-only audit of attributed epistemic review graphs.

This is a review-contract and diagnostic tool, not a philosophical truth engine.
Missing evidence is unknown; no status is inferred from the number of sources.
G3 does not mutate EFFO's TBox or its G1/G2 reasoning implementation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, OWL

E = Namespace('https://w3id.org/effo/')
STATES = {'supported', 'challenged', 'unresolved', 'withdrawn'}
AUTH_STATES = {'verified', 'contested', 'unverified'}


def _one(g, subject, predicate):
    values = set(g.objects(subject, predicate))
    return next(iter(values)) if len(values) == 1 else None


def _items(g, subject, predicate):
    return sorted({str(o) for o in g.objects(subject, predicate)})


def audit(g: Graph) -> dict:
    """Evaluate explicitly recorded statuses and provenance; never endorse a claim.

    Problems invalidate this *audit contract*, not necessarily the RDF graph.
    No closed-world inference about a proposition's truth or absence is made.
    """
    problems, warnings = [], []
    assertions = sorted(set(g.subjects(RDF.type, E.AssertionRecord)), key=str)
    warrants = sorted(set(g.subjects(RDF.type, E.GuardianInferenceWarrant)), key=str)
    reviews = sorted(set(g.subjects(RDF.type, E.GuardianEpistemicDisposition)), key=str)
    challenges = sorted(set(g.subjects(RDF.type, E.GuardianInferenceChallenge)), key=str)
    revisions = sorted(set(g.subjects(RDF.type, E.GuardianBeliefRevision)), key=str)
    auth = sorted(set(g.subjects(RDF.type, E.GuardianRecordAuthentication)), key=str)
    dependencies = sorted(set(g.subjects(RDF.type, E.EvidenceDependenceRecord)), key=str)
    reports = []
    for a in assertions:
        if not isinstance(_one(g, a, E.assertsContent), URIRef):
            problems.append(f'{a}: assertion requires exactly one identified proposition')
        prov = set(g.objects(a, E.hasProvenance))
        if not prov or not any((p, RDF.type, E.ProvenanceRecord) in g for p in prov):
            problems.append(f'{a}: no typed provenance record')
        elif not any(list(g.objects(p, E.sourceVersion)) for p in prov):
            problems.append(f'{a}: no source version through provenance')
    for a in auth:
        target = _one(g, a, E.guardianAuthAssertion)
        status = _one(g, a, E.guardianAuthStatus)
        if target not in assertions or not isinstance(status, Literal) or str(status) not in AUTH_STATES:
            problems.append(f'{a}: invalid authentication target or status')
        source = _one(g, a, E.guardianAuthSource)
        scope = _one(g, a, E.guardianAuthScope)
        if source is None or scope is None:
            problems.append(f'{a}: authentication lacks source/scope')
        else:
            proposition = _one(g, target, E.assertsContent) if target in assertions else None
            provenance = set(g.objects(target, E.hasProvenance)) if target in assertions else set()
            # The authentication contract is source- and proposition-specific.
            # Fail closed on missing, ambiguous or mismatched attribution, not
            # on the truth of the proposition itself.
            if ((source, RDF.type, E.SourceVersion) not in g
                    or (scope, RDF.type, E.GuardianAuthorityScope) not in g
                    or _one(g, scope, E.guardianScopeSource) != source
                    or not isinstance(proposition, URIRef)
                    or _one(g, scope, E.guardianScopeProposition) != proposition
                    or len(provenance) != 1
                    or any((p, RDF.type, E.ProvenanceRecord) not in g
                           or _one(g, p, E.sourceVersion) != source
                           for p in provenance)):
                problems.append(f'{a}: authentication source/proposition does not match attributed scope and provenance')
    for d in dependencies:
        members = set(g.objects(d, E.evidenceDependenceMember))
        if len(members) < 2:
            problems.append(f'{d}: dependence record needs at least two evidence items')
        if not list(g.objects(d, E.dependenceBasis)) and not list(g.objects(d, E.dependenceComment)):
            problems.append(f'{d}: dependence basis not recorded')
    for w in warrants:
        conclusion = _one(g, w, E.guardianWarrantConclusion)
        context = _one(g, w, E.guardianWarrantContext)
        status = _one(g, w, E.guardianWarrantDisposition)
        premises = set(g.objects(w, E.guardianWarrantPremise))
        if not isinstance(conclusion, URIRef) or not isinstance(context, URIRef) or not premises:
            problems.append(f'{w}: warrant missing conclusion, context or premise')
        if not isinstance(status, Literal) or str(status) not in STATES:
            problems.append(f'{w}: warrant has no valid recorded disposition')
        if str(status) == 'supported':
            evidence = set(g.objects(w, E.guardianWarrantEvidence))
            if not evidence:
                warnings.append(f'{w}: supported warrant has no recorded evidence; review manually')
            else:
                identifiable = {ev for ev in evidence if (ev, RDF.type, E.EvidenceItem) in g
                                and any((s, RDF.type, E.SourceVersion) in g
                                        for s in g.objects(ev, E.evidenceSource))}
                if evidence - identifiable:
                    warnings.append(f'{w}: supported warrant cites evidence without identified source-version provenance; review manually')
        # A recorded challenge must remain visible even when the author maintained support.
        related = [c for c in challenges if (c, E.guardianChallengeWarrant, w) in g]
        if related and str(status) == 'supported':
            warnings.append(f'{w}: supported warrant has recorded challenge; do not silently discard')
    for c in challenges:
        target = _one(g, c, E.guardianChallengeWarrant)
        if target not in warrants:
            problems.append(f'{c}: challenge has no identified warrant')
        if not list(g.objects(c, E.guardianChallengeEvidence)) and not list(g.objects(c, E.guardianChallengeDefeater)):
            problems.append(f'{c}: challenge has no identified basis')
    for d in reviews:
        prop = _one(g, d, E.guardianDispositionProposition)
        context = _one(g, d, E.guardianDispositionContext)
        status = _one(g, d, E.guardianDispositionStatus)
        if not isinstance(prop, URIRef) or not isinstance(context, URIRef):
            problems.append(f'{d}: disposition lacks unique proposition or context')
        if not isinstance(status, Literal) or str(status) not in STATES:
            problems.append(f'{d}: disposition status is not an explicitly recognised review status')
        supporting = set(g.objects(d, E.guardianDispositionWarrant))
        for w in supporting:
            if w not in warrants:
                problems.append(f'{d}: disposition references unknown warrant {w}')
            if _one(g, w, E.guardianWarrantConclusion) != prop or _one(g, w, E.guardianWarrantContext) != context:
                problems.append(f'{d}: disposition and warrant differ in proposition/context')
        reports.append({'record': str(d), 'proposition': str(prop) if prop else None,
                        'context': str(context) if context else None,
                        'recorded_status': str(status) if status else None,
                        'warrants': _items(g, d, E.guardianDispositionWarrant)})
    revision_edges = {}
    for r in revisions:
        earlier, later = _one(g, r, E.guardianRevisionEarlier), _one(g, r, E.guardianRevisionLater)
        if earlier not in reviews or later not in reviews or earlier == later:
            problems.append(f'{r}: revision requires distinct earlier/later disposition records')
        else:
            revision_edges.setdefault(earlier, set()).add(later)
            if _one(g, earlier, E.guardianDispositionProposition) != _one(g, later, E.guardianDispositionProposition):
                problems.append(f'{r}: revision changes proposition identity')
            if _one(g, earlier, E.guardianDispositionContext) != _one(g, later, E.guardianDispositionContext):
                problems.append(f'{r}: revision changes inquiry context')
            if _one(g, earlier, E.guardianDispositionStatus) == _one(g, later, E.guardianDispositionStatus):
                problems.append(f'{r}: revision does not change recorded disposition status')
        if not list(g.objects(r, E.guardianRevisionEvidence)) and not list(g.objects(r, E.guardianRevisionExplanation)):
            problems.append(f'{r}: revision has no evidence or explanation')
    # The same assessment status can recur in a fresh record. Only a cycle
    # in record identity is invalid; competing branches remain permissible.
    for start in sorted(revision_edges, key=str):
        pending = list(revision_edges[start])
        seen = set()
        while pending:
            node = pending.pop()
            if node == start:
                problems.append(f'{start}: cyclic historical disposition revision')
                break
            if node not in seen:
                seen.add(node)
                pending.extend(revision_edges.get(node, ()))
    if any(True for _ in g.triples((None, OWL.sameAs, None))):
        warnings.append('owl:sameAs present: review identity and scope before inference')
    # Not a vote or a single universal epistemic verdict: concurrent, divergent
    # dispositions from different contexts or assessors remain distinct.
    return {'gate': 'G3', 'audit_status': 'passed' if not problems else 'issues_found',
            'counts': {'assertions': len(assertions), 'authentications': len(auth),
                       'warrants': len(warrants), 'challenges': len(challenges),
                       'dispositions': len(reviews), 'revisions': len(revisions),
                       'dependence_records': len(dependencies)},
            'dispositions': reports, 'problems': sorted(problems), 'warnings': sorted(warnings),
            'epistemic_truth': 'not_assessed', 'scientific_validity': 'not_assessed',
            'independent_gold': 'not_assessed'}


def main():
    p = argparse.ArgumentParser(description='G3 scoped Guardian record audit (read-only)')
    p.add_argument('--input', required=True, type=Path)
    p.add_argument('--output', type=Path)
    p.add_argument('--strict', action='store_true')
    a = p.parse_args()
    graph = Graph().parse(a.input, format='turtle')
    result = audit(graph)
    payload = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')
    if a.strict and result['problems']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
