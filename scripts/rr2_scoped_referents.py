"""RR2: read-only analysis of context-qualified, *proposed* referent interpretations.

Input application graphs and TBox are not modified. Outputs are reviewable JSON
candidates, not global representationDenotes links, new fact triples, claims of
empirical occurrence, causal results, or evidence of scientific generalisation.
An optional G5 preview reasons only about source *descriptions* under proposed
structural rules; it never elevates descriptions to their candidate referents.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from rdflib import Dataset, Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:rr2:example:')
G5P = Namespace('urn:effo:rr2:g5:')
MODULE = Path('ontology/extensions/epistemology/scoped-referent-interpretations.ttl')
RR1 = Path('ontology/extensions/epistemology/representation-referent-bridges.ttl')
PROFILE = Path('ontology/profiles/effo-scoped-referent-integration.ttl')
DATA = Path('tests/fixtures/representation-referent/rr2_scoped_examples.trig')
SHAPES = Path('constraints/foundations/scoped-referent-review.ttl')

REQUIRED = (
    ('representation', E.scopedReferentInterpretationRecordRepresentation),
    ('candidate_referent', E.scopedReferentInterpretationRecordCandidateReferent),
    ('context', E.scopedReferentInterpretationRecordContext),
    ('source', E.scopedReferentInterpretationRecordSource),
    ('proposition', E.scopedReferentInterpretationRecordProposition),
)
DESCRIPTION_CONTEXT = (
    E.scopedNetworkLinkDescriptionContext, E.scopedNetworkViewDescriptionContext,
    E.scopedMechanismHypothesisContext, E.interdisciplinaryScenarioDescriptionContext,
    E.exchangeQuotationDescriptionQuoteContext,
)


def load_input(root: Path = ROOT, filename: Path | None = None) -> Dataset:
    d = Dataset(default_union=False)
    d.parse(str(Path(filename) if filename else Path(root) / DATA), format='trig')
    return d


def schema_check(root: Path = ROOT) -> list[str]:
    root = Path(root)
    tbox = Graph().parse(root / MODULE, format='turtle')
    rr1 = Graph().parse(root / RR1, format='turtle')
    profile = Graph().parse(root / PROFILE, format='turtle')
    errors = []
    iri = E['ontology/extensions/epistemology/scoped-referent-interpretations']
    profile_iri = E['ontology/profiles/effo-scoped-referent-integration']
    if set(tbox.subjects(RDF.type, OWL.Ontology)) != {iri}:
        errors.append('incorrect RR2 ontology IRI')
    if (iri, OWL.imports, E['ontology/extensions/epistemology/representation-referent-bridges']) not in tbox:
        errors.append('RR2 does not import RR1')
    if (profile_iri, OWL.imports, iri) not in profile:
        errors.append('optional RR2 profile does not import RR2')
    if (profile_iri, OWL.imports, E['ontology/profiles/effo-representation-referent-integration']) not in profile:
        errors.append('optional RR2 profile does not import RR1 integration')
    forbidden = (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                 OWL.propertyChainAxiom, OWL.inverseOf, OWL.hasKey)
    for p in forbidden:
        if any(tbox.triples((None, p, None))):
            errors.append('unsupported global axiom '+str(p))
    if list(tbox.subjects(RDF.type, OWL.NamedIndividual)):
        errors.append('RR2 module contains individuals, not just ontology vocabulary')
    for term in tbox.subjects(RDF.type, OWL.Class):
        if not tbox.value(term, RDFS.label) or not tbox.value(term, RDFS.comment):
            errors.append('undocumented class '+str(term))
    for term in tbox.subjects(RDF.type, OWL.ObjectProperty):
        if not tbox.value(term, RDFS.label) or not tbox.value(term, RDFS.comment):
            errors.append('undocumented property '+str(term))
    candidate = E.scopedReferentInterpretationRecordCandidateReferent
    if (candidate, RDFS.subPropertyOf, E.representationDenotes) in tbox:
        errors.append('candidate referent incorrectly implies denotation')
    if (E.scopedReferentInterpretationRecordCandidateReferent, RDFS.subPropertyOf, E.representationAbout) not in tbox:
        errors.append('no weak informational aboutness bridge')
    if (E.representationDenotes, RDF.type, OWL.ObjectProperty) not in rr1:
        errors.append('RR1 missing required representationDenotes declaration')
    return errors


def _one_iri(g, subject, predicate):
    values = set(g.objects(subject, predicate))
    return next(iter(values)) if len(values) == 1 and all(isinstance(v, URIRef) for v in values) else None


def _stable_id(*items):
    return hashlib.sha256('\x1f'.join(map(str, items)).encode('utf-8')).hexdigest()[:22]


def inspect(dataset: Dataset, *, max_records: int = 1000) -> dict:
    """Return one row for each expressly reified record; no OWL world closure.

    Missing/ambiguous information is not false; different context IRIs signal
    review, not owl:differentFrom or a proven contradiction. These states are
    workflow flags, not scientific truth classifications.
    """
    if max_records < 1:
        raise ValueError("max_records must be positive")
    source_before = {str(g.identifier): set(g) for g in dataset.graphs()}
    records = []
    for graph in sorted(dataset.graphs(), key=lambda g: str(g.identifier)):
        if not isinstance(graph.identifier, URIRef):
            continue
        for rec in sorted(set(graph.subjects(RDF.type, E.ScopedReferentInterpretationRecord)), key=str):
            if len(records) >= max_records:
                raise ValueError("RR2 bounded record count exceeded")
            values, errors = {}, []
            for label, pred in REQUIRED:
                v = _one_iri(graph, rec, pred)
                if v is None:
                    errors.append(label+' missing, ambiguous or not an IRI')
                values[label] = v
            if not isinstance(rec, URIRef):
                errors.append('record is not a stable IRI')
            rep, ctx = values['representation'], values['context']
            direction = None
            if rep is not None and ctx is not None:
                # These are recorded contexts for the *description*, not
                # proof that two distinct IRIs denote unequal situations.
                for predicate in DESCRIPTION_CONTEXT:
                    quals = set(graph.objects(rep, predicate))
                    if len(quals) > 1 or (quals and ctx not in quals):
                        errors.append('representation context differs or is ambiguous: '+str(predicate))
                frm = _one_iri(graph, rep, E.scopedNetworkLinkDescriptionFrom)
                to = _one_iri(graph, rep, E.scopedNetworkLinkDescriptionTo)
                if frm is not None and to is not None and frm != to:
                    direction = {'from': str(frm), 'to': str(to),
                                 'meaning': 'source_attributed_direction_of_description_only'}
                elif set(graph.objects(rep, E.scopedNetworkLinkDescriptionFrom)) or set(graph.objects(rep, E.scopedNetworkLinkDescriptionTo)):
                    errors.append('ambiguous, self-identical or incomplete described direction')
            if any('missing' in error or 'ambiguous' in error and 'context' not in error for error in errors):
                state = 'incomplete'
            elif errors:
                state = 'review_required'
            else:
                state = 'candidate'
            row = {
                'graph': str(graph.identifier), 'interpretation': str(rec),
                'status': state, 'review_reasons': sorted(errors),
                'fields': {k: str(v) if v is not None else None for k,v in values.items()},
                'model': str(v) if (v := _one_iri(graph, rec, E.scopedReferentInterpretationRecordModel)) else None,
                'assessment': str(v) if (v := _one_iri(graph, rec, E.scopedReferentInterpretationRecordAssessment)) else None,
                'described_direction': direction,
                'qualification': 'hypothetical_interpretation_not_empirically_validated',
            }
            row['candidate_id'] = _stable_id(graph.identifier, rec, values['candidate_referent'])
            records.append(row)
    # No in-place mutation, even in a later failing diagnostic.
    unchanged = source_before == {str(g.identifier): set(g) for g in dataset.graphs()}
    return {
        'stage': 'RR2', 'records': records,
        'candidate_count': sum(r['status'] == 'candidate' for r in records),
        'review_count': sum(r['status'] == 'review_required' for r in records),
        'incomplete_count': sum(r['status'] == 'incomplete' for r in records),
        'source_unchanged': unchanged,
        'unqualified_denotation_assertions_generated': 0,
        'real_world_fact_assertions_generated': 0,
        'independent_identity_validation': 'not_performed',
        'scientific_truth_evaluation': 'not_performed',
        'independent_unseen_paper_evaluation': 'not_performed',
    }


def proposed_g5_preview(dataset: Dataset, report: dict) -> Graph:
    """G5 *proposal* input about explicit source descriptions, never referents.

    The structural rule and each ModelApplication are explicitly scoped.
    No G5 rule application is adopted; no Guardian warrant is fabricated.
    This graph is an in-memory preview, NOT an ontology or real-world KG.
    """
    from scripts.g5_structural_generalisation import G5
    g = Graph()
    rule = G5P.rule
    subject_var, from_var, to_var = G5P.descriptionVariable, G5P.originVariable, G5P.targetVariable
    p1, p2, conclusion = G5P.premiseFrom, G5P.premiseTo, G5P.conclusion
    g.add((rule, RDF.type, G5.StructuralRule))
    for n in (subject_var, from_var, to_var):
        g.add((n, RDF.type, G5.Variable))
    for p, pred, obj in ((p1, E.scopedNetworkLinkDescriptionFrom, from_var), (p2, E.scopedNetworkLinkDescriptionTo, to_var)):
        g.add((rule, G5.premisePattern, p))
        g.add((p, G5.subject, subject_var))
        g.add((p, G5.predicate, pred))
        g.add((p, G5.object, obj))
    g.add((rule, G5.conclusionPattern, conclusion))
    g.add((conclusion, G5.subject, from_var))
    g.add((conclusion, G5.predicate, G5P.describedDirectionCandidate))
    g.add((conclusion, G5.object, to_var))
    seen = set()
    for r in report['records']:
        if r['status'] != 'candidate' or not r['described_direction']:
            continue
        context, rep = URIRef(r['fields']['context']), URIRef(r['fields']['representation'])
        key = (r['graph'], rep, context)
        first = key not in seen
        seen.add(key)
        app = URIRef(str(G5P) + 'app-' + _stable_id(r['graph'], context))
        cfg = URIRef(str(G5P) + 'cfg-' + _stable_id(r['graph'], context))
        if first:
            g.add((app, RDF.type, E.ModelApplication))
            # This is a local *synthetic preview* model, not a model whose
            # assumptions have been independently reviewed or adopted.
            g.add((app, E.usesSpecification, URIRef(str(G5P) + 'model-' + _stable_id(r['graph'], context))))
            g.add((app, E.applicationContext, context))
            g.add((cfg, RDF.type, G5.StructuralApplication))
            for p, v in ((G5.rule, rule), (G5.targetApplication, app), (G5.targetContext, context)):
                g.add((cfg, p, v))
            g.add((cfg, G5.status, Literal('proposed')))
        for pred, obj in ((E.scopedNetworkLinkDescriptionFrom, URIRef(r['described_direction']['from'])),
                          (E.scopedNetworkLinkDescriptionTo, URIRef(r['described_direction']['to']))):
            fact = URIRef(str(G5P) + 'fact-' + _stable_id(r['graph'], rep, pred, obj))
            if first:
                for p, v in ((RDF.type, G5.ApplicationFact), (G5.factApplication, app),
                             (G5.subject, rep), (G5.predicate, pred), (G5.object, obj)):
                    g.add((fact, p, v))
            # Preserve ALL competing interpretation and source witnesses
            # even when their descriptive triples are deduplicated for G5.
            g.add((fact, G5P.interpretationRecord, URIRef(r['interpretation'])))
            g.add((fact, G5P.sourceVersion, URIRef(r['fields']['source'])))
            g.add((fact, G5P.applicationGraph, URIRef(r['graph'])))
    return g


def assess(root: Path = ROOT, filename: Path | None = None, *, with_g5: bool = True) -> dict:
    errors = schema_check(root)
    dataset = load_input(root, filename)
    report = inspect(dataset)
    report['ontology_errors'] = errors
    if with_g5:
        from scripts.g5_structural_generalisation import evaluate
        preview = proposed_g5_preview(dataset, report)
        before = set(preview)
        g5 = evaluate(preview)
        if set(preview) != before:
            errors.append('G5 preview mutated its input')
        if g5['conditional_results']:
            errors.append('G5 unreviewed structural premises yielded adopted results')
        report['g5_proposed_candidates'] = g5['candidate_conclusions']
        report['g5_adopted_conclusions'] = len(g5['conditional_results'])
    report['status'] = 'passed' if not errors and report['source_unchanged'] else 'failed'
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--input', type=Path)
    ap.add_argument('--output', type=Path)
    ap.add_argument('--no-g5', action='store_true')
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()
    result = assess(a.root, a.input, with_g5=not a.no_g5)
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    if a.strict and result['status'] != 'passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
