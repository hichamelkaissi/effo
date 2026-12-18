"""RR3: epistemically guarded structural analogy, not autonomous science.

Consumes RR2 named-graph interpretation examples and an independently supplied
review graph. Delegates structural matching to the existing G5 reasoner, and
validates complete Guardian records with G3. G7 gap diagnostics are read-only.
G9 qualified export is optional in a full repository checkout (requires G1).

All results are proposed interpretation or review records. No model premise,
bridge, causal effect, referent denotation, payment or world triple is asserted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from rdflib import Dataset, Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL
from scripts.rr2_scoped_referents import (E, inspect as rr2_inspect,
    load_input as rr2_load, proposed_g5_preview, ROOT)
from scripts.g3_epistemic_audit import audit as g3_audit
from scripts.g5_structural_generalisation import evaluate as g5_evaluate
from scripts.g7_assumption_discovery import discover as g7_discover

RR3 = Namespace('urn:effo:rr3:')
MODULE = Path('ontology/extensions/epistemology/guarded-cross-domain-generalisation.ttl')
PROFILE = Path('ontology/profiles/effo-guarded-generalisation-integration.ttl')
SHAPES = Path('constraints/foundations/guarded-generalisation-review.ttl')
REVIEW = Path('tests/fixtures/representation-referent/rr3_review_cases.ttl')

FIELDS = {
    'source_interpretation': E.scopedGeneralisationAssessmentSourceInterpretation,
    'target_interpretation': E.scopedGeneralisationAssessmentTargetInterpretation,
    'source_context': E.scopedGeneralisationAssessmentSourceContext,
    'target_context': E.scopedGeneralisationAssessmentTargetContext,
    'review_context': E.scopedGeneralisationAssessmentReviewContext,
    'review_source': E.scopedGeneralisationAssessmentReviewSource,
    'candidate_conclusion': E.scopedGeneralisationAssessmentCandidateConclusion,
}


def _one_uri(g: Graph, subj, pred):
    values = set(g.objects(subj, pred))
    return next(iter(values)) if len(values) == 1 and all(isinstance(v, URIRef) for v in values) else None


def _fingerprint(*items):
    return hashlib.sha256(json.dumps(items, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()[:24]


def schema_check(root=ROOT):
    root = Path(root)
    t = Graph().parse(root / MODULE, format='turtle')
    profile = Graph().parse(root / PROFILE, format='turtle')
    errors = []
    iri = E['ontology/extensions/epistemology/guarded-cross-domain-generalisation']
    if set(t.subjects(RDF.type, OWL.Ontology)) != {iri}:
        errors.append('RR3 ontology IRI mismatch')
    if set(t.objects(iri, OWL.imports)) != {E['ontology/extensions/epistemology/scoped-referent-interpretations']}:
        errors.append('RR3 does not import only RR2')
    profile_iri = E['ontology/profiles/effo-guarded-generalisation-integration']
    if set(profile.objects(profile_iri, OWL.imports)) != {
        iri, E['ontology/profiles/effo-scoped-referent-integration']}:
        errors.append('RR3 optional import profile is incomplete')
    if set(t.subjects(RDF.type, OWL.Class)) != {E.ScopedGeneralisationAssessment}:
        errors.append('RR3 introduces unexpected classes')
    for forbidden in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                      OWL.inverseOf, OWL.propertyChainAxiom, OWL.hasKey):
        if list(t.triples((None, forbidden, None))):
            errors.append('unjustified global equivalence or chain: '+str(forbidden))
    if list(t.subjects(RDF.type, OWL.NamedIndividual)):
        errors.append('RR3 ontology contains application individuals')
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        for term in t.subjects(RDF.type, kind):
            if not t.value(term, RDFS.label) or not t.value(term, RDFS.comment):
                errors.append('undocumented term: '+str(term))
    if (E.scopedGeneralisationAssessmentCandidateConclusion, RDFS.subPropertyOf, E.representationDenotes) in t:
        errors.append('candidate conclusion entails denotation')
    return errors


def _g5_witness(row, candidates, g5_graph: Graph, *, nominated=None, default_preview=True):
    """Find one G5 proof scoped to an RR2 representation and its exact context.

    Default RR2 preview is intentionally direction-specific. Independent G5
    applications use arbitrary declared predicates and premise structures;
    they are not required to use IEF5 financial or network vocabulary.
    """
    rep = row['fields']['representation']
    ctx = URIRef(row['fields']['context'])
    from scripts.rr2_scoped_referents import G5P, _stable_id
    from scripts.g5_structural_generalisation import G5
    options = []
    for candidate in candidates:
        app = URIRef(candidate['application'])
        # Nominated use is a StructuralApplication, not the ModelApplication.
        nominated_apps = {URIRef(candidate['rule_application'])}
        if nominated and nominated not in nominated_apps:
            continue
        if not nominated and not default_preview:
            # No context-free search and no arbitrary choice among multiple matches.
            pass
        if default_preview:
            expected_app = str(G5P) + 'app-' + _stable_id(row['graph'], row['fields']['context'])
            if candidate['application'] != expected_app:
                continue
            direction = row.get('described_direction')
            if not direction or candidate['subject'] != {'iri':direction['from']} or candidate['object'] != {'iri':direction['to']}:
                continue
            needed = {(rep, str(E.scopedNetworkLinkDescriptionFrom), direction['from']),
                      (rep, str(E.scopedNetworkLinkDescriptionTo), direction['to'])}
        else:
            if set(g5_graph.objects(app,E.applicationContext)) != {ctx}:
                continue
            # All independent patterns are explicitly about source *descriptions*;
            # the app is still a proposed G5 structural application.
            needed = set()
        witness = candidate.get('witnesses',[])
        terms = {(w[0].get('iri'),w[1],w[2].get('iri'))
                 for w in witness if len(w)==3 and isinstance(w[0],dict) and isinstance(w[2],dict)}
        if default_preview and not needed <= terms:
            continue
        if not default_preview and not any(w[0].get('iri')==rep for w in witness if len(w)==3 and isinstance(w[0],dict)):
            continue
        if not default_preview and (URIRef(candidate['rule_application']),G5.status,Literal('proposed')) not in g5_graph:
            # A previously adopted G5 rule is a *conditional* result, not
            # an unreviewed structural candidate for RR3 to re-label.
            continue
        options.append(candidate)
    return options[0] if len(options)==1 else None


def _warrant_check(review: Graph, warrant, source_prop, conclusion, evaluation_ctx, assumptions):
    if warrant is None:
        return 'missing review warrant'
    if (warrant, RDF.type, E.GuardianInferenceWarrant) not in review:
        return 'untyped review warrant'
    if set(review.objects(warrant, E.guardianWarrantDisposition)) != {Literal('supported')}:
        return 'warrant not explicitly recorded as supported'
    if _one_uri(review, warrant, E.guardianWarrantConclusion) != conclusion:
        return 'warrant conclusion differs from candidate'
    if _one_uri(review, warrant, E.guardianWarrantContext) != evaluation_ctx:
        return 'warrant evaluation context differs'
    required = {source_prop} | assumptions
    if not required <= set(review.objects(warrant, E.guardianWarrantPremise)):
        return 'warrant has not accounted for source proposition and stated assumptions'
    if not set(review.objects(warrant, E.guardianWarrantEvidence)):
        return 'no stated evidential basis for warrant'
    if any((c, RDF.type, E.GuardianInferenceChallenge) in review
           for c in review.subjects(E.guardianChallengeWarrant, warrant)):
        return 'warrant has an open recorded challenge'
    return None


def evaluate(dataset: Dataset, review: Graph, *, max_reviews=500, with_g9=False, pattern_graph=None):
    """No global denotation, world triple, premise transfer or claim truth assertion."""
    if max_reviews < 1:
        raise ValueError('max_reviews must be positive')
    original = {str(g.identifier): set(g) for g in dataset.graphs()}
    review_original = set(review)
    rr2 = rr2_inspect(dataset)
    preview = proposed_g5_preview(dataset, rr2) if pattern_graph is None else pattern_graph
    default_preview = pattern_graph is None
    preview_original = set(preview)
    g5 = g5_evaluate(preview)
    g7 = g7_discover(preview, max_missing=1)
    g3 = g3_audit(review)
    records = {}
    for row in rr2['records']:
        records.setdefault(row['interpretation'], []).append(row)
    results = []
    ids = sorted(set(review.subjects(RDF.type, E.ScopedGeneralisationAssessment)), key=str)
    if len(ids) > max_reviews:
        raise ValueError('RR3 review bound exceeded')
    for rec in ids:
        values = {name: _one_uri(review, rec, predicate) for name, predicate in FIELDS.items()}
        reasons = [name+' missing, ambiguous or non-IRI' for name, val in values.items() if val is None]
        s, t = (str(values[name]) if values[name] else None
                for name in ('source_interpretation','target_interpretation'))
        source, target = None, None
        for name, key in (('source', s), ('target', t)):
            rows = records.get(key, []) if key else []
            if len(rows) != 1:
                reasons.append(name+' RR2 record not uniquely identified across named graphs')
            elif name == 'source':
                source = rows[0]
            else:
                target = rows[0]
        if source and source['status'] != 'candidate':
            reasons.append('source interpretation is '+source['status'])
        if target and target['status'] != 'candidate':
            reasons.append('target interpretation is '+target['status'])
        if source and values['source_context'] != URIRef(source['fields']['context']):
            reasons.append('source context does not match referenced RR2 interpretation')
        if target and values['target_context'] != URIRef(target['fields']['context']):
            reasons.append('target context does not match referenced RR2 interpretation')
        src_use = _one_uri(review, rec, E.scopedGeneralisationAssessmentSourceStructuralApplication)
        tgt_use = _one_uri(review, rec, E.scopedGeneralisationAssessmentTargetStructuralApplication)
        src_w = _g5_witness(source, g5['candidate_conclusions'], preview, nominated=src_use, default_preview=default_preview) if source else None
        tgt_w = _g5_witness(target, g5['candidate_conclusions'], preview, nominated=tgt_use, default_preview=default_preview) if target else None
        if source and src_w is None:
            reasons.append('source structural match lacks a same-scope G5 witness')
        if target and tgt_w is None:
            reasons.append('target structural match lacks a same-scope G5 witness')
        warrant_values = set(review.objects(rec, E.scopedGeneralisationAssessmentReviewWarrant))
        warrant = next(iter(warrant_values)) if len(warrant_values) == 1 and all(isinstance(x, URIRef) for x in warrant_values) else None
        if len(warrant_values) > 1:
            reasons.append('ambiguous warrant selection')
        assumptions = set(review.objects(rec, E.scopedGeneralisationAssessmentProposedPremise))
        if not all(isinstance(x, URIRef) for x in assumptions):
            reasons.append('non-IRI proposed premises')
        if source and values['candidate_conclusion'] and values['review_context']:
            warrant_reason = _warrant_check(review, warrant,
                URIRef(source['fields']['proposition']), values['candidate_conclusion'],
                values['review_context'], assumptions)
        else:
            warrant_reason = 'missing review prerequisites'
        alternatives = sorted(map(str, set(review.objects(rec, E.scopedGeneralisationAssessmentAlternativeExplanation))))
        if not isinstance(rec, URIRef):
            reasons.append('review record requires a stable IRI')
        if reasons:
            status = 'review_required'
        elif warrant_reason or alternatives:
            status = 'structural_candidate'
        else:
            status = 'guarded_candidate'
        # G3 assesses record completeness; no empirical truth follows even on pass.
        if g3['problems'] and warrant is not None:
            status = 'review_required'
            reasons.append('G3 found incomplete Guardian review records')
        if warrant_reason and status != 'review_required':
            reasons.append(warrant_reason)
        if alternatives:
            reasons.append('alternative explanations remain open for comparison')
        result = {
            'assessment': str(rec), 'status': status, 'fields': {k:str(v) if v else None for k,v in values.items()},
            'source_rr2_graph': source['graph'] if source else None,
            'target_rr2_graph': target['graph'] if target else None,
            'source_g5_witness': src_w,
            'target_g5_witness': tgt_w,
            'warrant': str(warrant) if warrant else None,
            'alternatives': alternatives, 'review_reasons': sorted(set(reasons)),
            'epistemic_meaning': 'guarded_candidate_is_not_scientific_truth_or_adopted_premise',
            'id': _fingerprint(rec, s, t, values['review_context'])
        }
        results.append(result)
    unchanged = (original == {str(g.identifier): set(g) for g in dataset.graphs()}
                 and review_original == set(review) and preview_original == set(preview))
    report = {
        'stage':'RR3', 'status':'passed' if unchanged else 'failed',
        'review_count':len(results), 'assessments':results,
        'states': {status:sum(x['status']==status for x in results)
                   for status in ('guarded_candidate','structural_candidate','review_required')},
        'g3_audit_status':g3['audit_status'], 'g3_problems':g3['problems'], 'g3_warnings':g3['warnings'],
        'g5_structural_candidate_count':len(g5['candidate_conclusions']),
        'g5_pattern_mode':'RR2_default' if default_preview else 'independently_authored_G5',
        'g5_adopted_conclusion_count':len(g5['conditional_results']),
        'g7_missing_premise_hypothesis_count':len(g7['hypotheses']),
        'g7_adopted_premises':g7['premises_adopted'],
        'source_unchanged':unchanged,
        'world_assertions_generated':0,'cross_context_premises_adopted':0,
        'scientific_truth':'not_assessed','independent_unseen_papers':'not_assessed',
        'full_owl_2_dl':'not_assessed',
    }
    if g5['conditional_results'] or g3['problems'] or not unchanged:
        report['status'] = 'failed'
    if with_g9:
        from scripts.g9_integrated_reasoning import evaluate_snapshot
        g9, _ = evaluate_snapshot(preview)
        report['g9_qualified_export'] = {
            'status':g9['status'], 'counts':g9['counts'],
            'world_assertions_generated':g9['claims_promoted_to_world_facts']}
        if g9['claims_promoted_to_world_facts'] != 0:
            report['status']='failed'
    return report


def qualified_view(report: dict) -> Dataset:
    """Optional *application* KG of source-qualified assessment records only."""
    out=Dataset(default_union=False)
    graph=out.graph(URIRef('urn:effo:rr3:graph:qualified-assessments:'+_fingerprint(report['assessments'])))
    for row in report['assessments']:
        s=URIRef(row['assessment'])
        graph.add((s,RDF.type,E.ScopedGeneralisationAssessment))
        for k,p in FIELDS.items():
            if row['fields'].get(k):
                graph.add((s,p,URIRef(row['fields'][k])))
        graph.add((s,E.scopedGeneralisationAssessmentDiagnosticStatus,Literal(row['status'])))
        if row['warrant']:
            graph.add((s,E.scopedGeneralisationAssessmentReviewWarrant,URIRef(row['warrant'])))
        for alternative in row['alternatives']:
            graph.add((s,E.scopedGeneralisationAssessmentAlternativeExplanation,URIRef(alternative)))
    return out


def assess(root=ROOT, *, data=None, reviews=None, with_g9=False, pattern_input=None):
    errors=schema_check(root)
    data=Path(data) if data is not None else None
    reviews=Path(reviews) if reviews is not None else Path(root)/REVIEW
    d=rr2_load(Path(root),filename=data)
    r=Graph().parse(reviews,format='turtle')
    custom=Graph().parse(pattern_input,format='turtle') if pattern_input is not None else None
    result=evaluate(d,r,with_g9=with_g9,pattern_graph=custom)
    result['schema_errors']=errors
    if errors:result['status']='failed'
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    ap.add_argument('--data',type=Path)
    ap.add_argument('--reviews',type=Path)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--kg-output',type=Path)
    ap.add_argument('--with-g9',action='store_true')
    ap.add_argument('--pattern-input',type=Path)
    ap.add_argument('--strict',action='store_true')
    a=ap.parse_args()
    result=assess(a.root,data=a.data,reviews=a.reviews,with_g9=a.with_g9,pattern_input=a.pattern_input)
    if a.kg_output:
        a.kg_output.parent.mkdir(parents=True,exist_ok=True)
        qualified_view(result).serialize(destination=str(a.kg_output),format='trig')
    payload=json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n'
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(payload,encoding='utf-8')
    else:
        print(payload,end='')
    if a.strict and result['status']!='passed':
        raise SystemExit(1)

if __name__=='__main__':
    main()
