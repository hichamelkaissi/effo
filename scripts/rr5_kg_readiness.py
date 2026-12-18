"""RR5: audit ontology-to-KG semantic readiness, NOT construct a populated KG.

The input must be a *separate* application RDF Dataset with a declared
named-graph role manifest. This tool checks syntactic/epistemic contracts,
source-version traceability and candidate/world separation without judging
whether a paper's claims are true. No RDF statements are added to the input.

The ontology remains an OWL TBox. RDF named-graph boundaries are dataset-level
application semantics, not claims that OWL globally understands graph names.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.compare import to_isomorphic
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
G9 = Namespace('urn:effo:g9:')
PROFILE = Path('ontology/profiles/effo-ontology-kg-readiness.ttl')
SHAPES = Path('constraints/profiles/epistemic-kg-readiness-review.ttl')
DEFAULT_DATA = Path('tests/fixtures/representation-referent/rr5_partitioned_hypothetical.trig')
DEFAULT_CONTRACT = Path('tests/fixtures/representation-referent/rr5_partition_contract.json')
PROFILE_IRI = E['ontology/profiles/effo-ontology-kg-readiness']
ALLOWED_ROLES = frozenset({'attributions', 'interpretations', 'reviews', 'conditionals'})
TBOX_PREDICATES = frozenset({OWL.imports, RDFS.subClassOf, RDFS.subPropertyOf,
                             OWL.equivalentClass, OWL.equivalentProperty,
                             OWL.propertyChainAxiom, OWL.disjointWith})


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def graph_fingerprint(g: Graph) -> str:
    """Blank-node-isomorphic, order-independent graph snapshot fingerprint.

    This is not cryptographic source authentication; authentication requires
    independent custody, signatures and source review.
    """
    return _sha(str(to_isomorphic(g).internal_hash()))


def schema_check(root: Path = ROOT) -> list[str]:
    """Check *only* the new, import-only RR5 profile and advisory shapes."""
    root = Path(root)
    errors: list[str] = []
    p = Graph().parse(root / PROFILE, format='turtle')
    s = Graph().parse(root / SHAPES, format='turtle')
    if set(p.subjects(RDF.type, OWL.Ontology)) != {PROFILE_IRI}:
        errors.append('profile_iri_or_multiple_ontology_nodes')
    if set(p.objects(PROFILE_IRI, OWL.imports)) != {
        E['ontology/profiles/effo-scoped-mechanism-composition-integration'],
        E['ontology/core/economic-financial-core'],
    }:
        errors.append('profile_imports_not_expected')
    if len(set(p.objects(PROFILE_IRI, OWL.versionIRI))) != 1:
        errors.append('missing_profile_version')
    for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
              OWL.NamedIndividual, RDF.Statement):
        if list(p.subjects(RDF.type, t)):
            errors.append('profile_contains_vocabulary_or_instances:' + str(t))
    for p2 in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
               OWL.propertyChainAxiom, OWL.hasKey):
        if list(p.triples((None, p2, None))):
            errors.append('profile_contains_global_inference:' + str(p2))
    for shape in s.subjects(RDF.type, SH.NodeShape):
        if s.value(shape, SH.severity) != SH.Warning:
            errors.append('non_advisory_node_shape')
        for prop in s.objects(shape, SH.property):
            if s.value(prop, SH.severity) != SH.Warning:
                errors.append('non_advisory_property_shape')
    if len(set(s.subjects(RDF.type, SH.NodeShape))) < 4:
        errors.append('too_few_advisory_shapes')
    return sorted(errors)


def _terms(g: Graph, subject, prop):
    return set(g.objects(subject, prop))


def _one(g: Graph, subject, prop, kind):
    vals = _terms(g, subject, prop)
    return next(iter(vals)) if len(vals) == 1 and all(isinstance(x, kind) for x in vals) else None


def _named(g: Dataset) -> dict[str, Graph]:
    # Empty default graph does not constitute a named-graph partition.
    return {str(part.identifier): part for part in g.graphs() if len(part) and
            part.identifier != g.default_graph.identifier}


def _issue(issues: list[dict], severity: str, graph: str, code: str, subject=None):
    issues.append({'severity': severity, 'graph': graph, 'code': code,
                   'subject': str(subject) if subject is not None else None})


def _review_attributions(g: Graph, iri: str, issues: list[dict], counters: Counter):
    records = set(g.subjects(RDF.type, E.AssertionRecord))
    counters['assertion_records'] += len(records)
    if not records:
        _issue(issues, 'review', iri, 'no_assertion_records_in_attribution_partition')
    for rec in records:
        if _one(g, rec, E.assertsContent, URIRef) is None:
            _issue(issues, 'review', iri, 'claim_identity_missing_or_ambiguous', rec)
        provs = _terms(g, rec, E.hasProvenance)
        if not provs or any(not isinstance(x, URIRef) for x in provs):
            _issue(issues, 'review', iri, 'claim_provenance_missing_or_ambiguous', rec)
        for prov in provs:
            versions = _terms(g, prov, E.sourceVersion)
            if not versions or any(not isinstance(x, URIRef) for x in versions):
                _issue(issues, 'review', iri, 'source_version_identity_missing', prov)
            else:
                counters['versioned_sources'] += len(versions)


def _review_interpretations(g: Graph, iri: str, issues: list[dict], counters: Counter):
    records = set(g.subjects(RDF.type, E.ScopedReferentInterpretationRecord))
    counters['interpretations'] += len(records)
    if not records:
        _issue(issues, 'review', iri, 'no_interpretations_in_partition')
    for rec in records:
        for prop in (E.scopedReferentInterpretationRecordRepresentation,
                     E.scopedReferentInterpretationRecordCandidateReferent,
                     E.scopedReferentInterpretationRecordContext, E.scopedReferentInterpretationRecordSource):
            if _one(g, rec, prop, URIRef) is None:
                _issue(issues, 'review', iri, 'interpretation_missing_or_ambiguous_field:' + str(prop), rec)
        # A competing interpretation is not a contradiction, nor an identity.
        counters['competing_links'] += len(_terms(g, rec, E.scopedReferentInterpretationRecordCompetingInterpretation))


def _review_dispositions(g: Graph, iri: str, issues: list[dict], counters: Counter):
    records = set(g.subjects(RDF.type, E.GuardianEpistemicDisposition))
    counters['review_dispositions'] += len(records)
    if not records:
        _issue(issues, 'review', iri, 'no_epistemic_dispositions_in_review_partition')
    for rec in records:
        for prop in (E.guardianDispositionProposition, E.guardianDispositionContext):
            if _one(g, rec, prop, URIRef) is None:
                _issue(issues, 'review', iri, 'review_missing_or_ambiguous_iri:' + str(prop), rec)
        if _one(g, rec, E.guardianDispositionStatus, Literal) is None:
            _issue(issues, 'review', iri, 'review_missing_or_ambiguous_status', rec)
        # A recorded 'supported' status is not a judgement of empirical truth.


def _review_conditionals(g: Graph, iri: str, issues: list[dict], counters: Counter):
    records = set(g.subjects(RDF.type, E.ScopedMechanismComposition))
    counters['compositions'] += len(records)
    if not records:
        _issue(issues, 'review', iri, 'no_compositions_in_conditional_partition')
    for rec in records:
        for prop in (E.scopedMechanismCompositionContext, E.scopedMechanismCompositionSource,
                     E.scopedMechanismCompositionGoal):
            if _one(g, rec, prop, URIRef) is None:
                _issue(issues, 'review', iri, 'composition_missing_or_ambiguous_field:' + str(prop), rec)
        steps = _terms(g, rec, E.scopedMechanismCompositionStep)
        if not steps or any(not isinstance(x, URIRef) for x in steps):
            _issue(issues, 'review', iri, 'composition_has_no_identified_steps', rec)
        for step in steps:
            if (step, RDF.type, E.ConditionalCompositionStep) not in g:
                _issue(issues, 'review', iri, 'step_type_not_explicit_in_partition', step)
            for prop in (E.conditionalCompositionStepContext, E.conditionalCompositionStepSource, E.conditionalCompositionStepConclusion):
                if _one(g, step, prop, URIRef) is None:
                    _issue(issues, 'review', iri, 'step_missing_or_ambiguous_field:' + str(prop), step)
            rr3 = _terms(g, step, E.conditionalCompositionStepGeneralisationAssessment)
            direct = _terms(g, step, E.conditionalCompositionStepWarrant)
            if len(rr3) + len(direct) != 1 or any(not isinstance(x, URIRef) for x in rr3 | direct):
                _issue(issues, 'review', iri, 'step_ambiguous_or_missing_review_route', step)
            sc = _one(g, step, E.conditionalCompositionStepContext, URIRef)
            cc = _one(g, rec, E.scopedMechanismCompositionContext, URIRef)
            if sc is not None and cc is not None and sc != cc:
                # A justified G4 bridge *could* exist; this check does not deny it.
                _issue(issues, 'review', iri, 'cross_context_step_needs_reviewed_bridge', step)
            counters['conditional_steps'] += 1


def _review_cross_partition_records(actual, declared, issues):
    """Compare explicitly single-valued record fields across like-role graphs.

    Shared referents and independent assertions are allowed. Reusing the
    same record IRI with incompatible identifying fields requires review,
    not a global OWL functionality axiom or an inferred identity merge.
    Multiple provenance sources remain permissible.
    """
    policies = {
        'attributions': {E.AssertionRecord: (E.assertsContent,)},
        'interpretations': {E.ScopedReferentInterpretationRecord: (
            E.scopedReferentInterpretationRecordRepresentation, E.scopedReferentInterpretationRecordCandidateReferent,
            E.scopedReferentInterpretationRecordContext, E.scopedReferentInterpretationRecordSource)},
        'reviews': {E.GuardianEpistemicDisposition: (
            E.guardianDispositionProposition, E.guardianDispositionContext,
            E.guardianDispositionStatus)},
        'conditionals': {
            E.ScopedMechanismComposition: (E.scopedMechanismCompositionContext,
                E.scopedMechanismCompositionSource, E.scopedMechanismCompositionGoal),
            E.ConditionalCompositionStep: (E.conditionalCompositionStepContext,
                E.conditionalCompositionStepSource, E.conditionalCompositionStepConclusion),
        },
    }
    values = {}
    for iri, graph in actual.items():
        for cls, fields in policies.get(declared.get(iri), {}).items():
            for record in set(graph.subjects(RDF.type, cls)):
                if not isinstance(record, URIRef):
                    continue
                for field in fields:
                    observed = set(graph.objects(record, field))
                    if observed:
                        values.setdefault((cls, record, field), {})[iri] = observed
    for (_, record, field), partitions in values.items():
        if len(partitions) > 1 and len(set().union(*partitions.values())) > 1:
            for iri in sorted(partitions):
                _issue(issues, 'review', iri,
                       'cross_partition_record_field_conflict:' + str(field), record)


def audit_dataset(ds: Dataset, contract: dict[str, Any]) -> dict[str, Any]:
    """Read-only audit of *external* application TriG and its explicit role manifest.

    The manifest is a local interoperability protocol, not an OWL closed-world
    axiom or a declaration that a source, statement or output is true.
    """
    before = {str(g.identifier): graph_fingerprint(g) for g in ds.graphs() if len(g)}
    issues: list[dict] = []
    counts: Counter = Counter()
    declared = contract.get('named_graph_roles')
    if not isinstance(declared, dict) or not declared:
        declared = {}
        _issue(issues, 'blocked', '', 'contract_graph_partition_map_missing')
    if contract.get('ontology_profile') != str(PROFILE_IRI):
        _issue(issues, 'blocked', '', 'contract_ontology_profile_mismatch')
    if contract.get('contract_version') != 'rr5-alpha.1':
        _issue(issues, 'blocked', '', 'contract_version_unrecognised')
    if contract.get('dataset_status') != 'author_generated_synthetic_application_fixture':
        # RR5 does not independently certify external source authenticity;
        # non-fixture applications require review but can use the same interface.
        _issue(issues, 'review', '', 'real_dataset_requires_independent_source_review')
    for iri, role in declared.items():
        if not isinstance(iri, str) or not (iri.startswith('urn:') or iri.startswith('https://')):
            _issue(issues, 'blocked', str(iri), 'invalid_graph_identifier')
        if role not in ALLOWED_ROLES:
            # No 'world truth' graph can be certified by this acceptance tool.
            _issue(issues, 'blocked', str(iri), 'unsupported_graph_role:' + str(role))
    actual = _named(ds)
    if len(ds.default_graph):
        _issue(issues, 'blocked', str(ds.default_graph.identifier), 'unqualified_default_graph_not_permitted')
    for iri in actual:
        if iri not in declared:
            _issue(issues, 'blocked', iri, 'undeclared_named_graph')
    for iri in declared:
        if iri not in actual:
            _issue(issues, 'review', iri, 'declared_graph_missing_or_empty')
    for iri, g in actual.items():
        role = declared.get(iri)
        if role not in ALLOWED_ROLES:
            continue
        counts['graphs_' + role] += 1
        counts['triples_' + role] += len(g)
        if (None, RDF.type, OWL.Ontology) in g or any(next(g.triples((None, p, None)), None) is not None for p in TBOX_PREDICATES):
            # Do not merge application ABox with TBox or allow ontology import
            # changes to be smuggled into source data partitions.
            _issue(issues, 'blocked', iri, 'production_tbox_axioms_in_application_graph')
        if any(g.triples((None, OWL.sameAs, None))):
            _issue(issues, 'review', iri, 'explicit_identity_assertion_needs_review')
        if role in ('interpretations', 'conditionals') and any(g.triples((None, E.representationDenotes, None))):
            _issue(issues, 'review', iri, 'candidate_denotation_promotion_needs_review')
        if role == 'conditionals':
            if any(g.triples((None, E.applicationPremise, None))):
                _issue(issues, 'review', iri, 'conditional_premise_promoted_to_model_application')
            if any(next(g.triples((None, RDF.type, e)), None) is not None for e in
                   (E.PaymentActivity, E.EconomicTransaction, E.RelationOccurrence)):
                _issue(issues, 'review', iri, 'world_like_classification_in_conditional_view')
        if role == 'attributions':
            _review_attributions(g, iri, issues, counts)
        if role == 'interpretations':
            _review_interpretations(g, iri, issues, counts)
        if role == 'reviews':
            _review_dispositions(g, iri, issues, counts)
        if role == 'conditionals':
            _review_conditionals(g, iri, issues, counts)
    _review_cross_partition_records(actual, declared, issues)
    after = {str(g.identifier): graph_fingerprint(g) for g in ds.graphs() if len(g)}
    if before != after:
        _issue(issues, 'blocked', '', 'input_dataset_modified')
    ordered = sorted(issues, key=lambda x: (x['severity'], x['graph'], x['code'], str(x['subject'])))
    status = ('blocked' if any(x['severity'] == 'blocked' for x in issues)
              else 'review_required' if issues else 'passed')
    return {
        'stage': 'RR5', 'status': status,
        'contract_version': contract.get('contract_version'),
        'dataset_status': contract.get('dataset_status'),
        'graphs': {iri: {'role': declared.get(iri, 'undeclared'),
                         'fingerprint': graph_fingerprint(g), 'triple_count': len(g)}
                   for iri, g in sorted(actual.items())},
        'counts': dict(sorted(counts.items())), 'issues': ordered,
        'source_graphs_unchanged': before == after,
        'production_tbox_modified': False,
        'world_assertions_generated': 0,
        'independent_world_authentication': 'not_assessed',
        'scientific_truth': 'not_assessed',
        'independent_unseen_paper_validation': 'unassessed',
        'no_longer_derivable_is_not_false': True,
    }


def compare_snapshots(before: Dataset, after: Dataset, contract: dict[str, Any]) -> dict[str, Any]:
    """Recompute snapshots after revision; no non-monotonic OWL truth flip."""
    old = audit_dataset(before, contract)
    new = audit_dataset(after, contract)
    names = sorted(set(old['graphs']) | set(new['graphs']))
    changes = [{'graph': x, 'before': old['graphs'].get(x, {}).get('fingerprint'),
                'after': new['graphs'].get(x, {}).get('fingerprint')}
               for x in names if old['graphs'].get(x, {}).get('fingerprint') !=
               new['graphs'].get(x, {}).get('fingerprint')]
    return {'stage': 'RR5', 'before_status': old['status'], 'after_status': new['status'],
            'changed_graphs': changes,
            'no_longer_present_is_not_false': True,
            'source_truth_reassessment': 'requires_independent_review'}


def audit_rr4_view(report: dict, ds: Dataset) -> dict[str, Any]:
    """Check RR4's *review-record* projection, not its scientific correctness."""
    failures = []
    graphs = _named(ds)
    if report.get('status') != 'passed':
        failures.append('rr4_engineering_status_not_passed')
    if report.get('world_assertions_generated') != 0 or report.get('adopted_premises') != 0:
        failures.append('rr4_report_claims_world_or_premise_promotion')
    if len(graphs) != 1:
        failures.append('rr4_expected_one_qualified_graph')
    for iri, g in graphs.items():
        if not iri.startswith('urn:effo:rr4:graph:qualified-compositions:'):
            failures.append('rr4_unrecognised_graph_iri')
        if any(g.triples((None, E.applicationPremise, None))):
            failures.append('rr4_unqualified_application_premise')
        if any(g.triples((None, E.representationDenotes, None))):
            failures.append('rr4_unqualified_denotation')
        if any(g.triples((None, RDF.type, E.PaymentActivity))):
            failures.append('rr4_payment_promoted_in_review')
        for c in g.subjects(RDF.type, E.ScopedMechanismComposition):
            if not list(g.objects(c, E.scopedMechanismCompositionSource)):
                failures.append('rr4_composition_missing_source')
            if not list(g.objects(c, E.scopedMechanismCompositionContext)):
                failures.append('rr4_composition_missing_context')
        # Validate the *reported* disposition rather than synthesising a
        # conveniently supported warrant in the exported application view.
        for row in report.get('compositions', []):
            c = URIRef(row['composition'])
            if (c, RDF.type, E.ScopedMechanismComposition) not in g:
                failures.append('rr4_report_composition_not_exported')
            for field, pred in [('source', E.scopedMechanismCompositionSource),
                                ('context', E.scopedMechanismCompositionContext),
                                ('goal', E.scopedMechanismCompositionGoal)]:
                if row.get(field) and (c, pred, URIRef(row[field])) not in g:
                    failures.append('rr4_report_' + field + '_not_preserved')
            for step in row.get('steps', []):
                if (c, E.scopedMechanismCompositionStep, URIRef(step['step'])) not in g:
                    failures.append('rr4_report_step_not_exported')
                if step.get('recorded_warrant_disposition') is not None and step.get('warrant'):
                    if (URIRef(step['warrant']), E.guardianWarrantDisposition,
                        Literal(step['recorded_warrant_disposition'])) not in g:
                        failures.append('rr4_warrant_disposition_changed_in_export')
    return {'status': 'passed' if not failures else 'blocked', 'issues': sorted(set(failures)),
            'qualified_graph_count': len(graphs), 'world_assertions_generated': 0,
            'scientific_truth': 'not_assessed'}


def audit_g9_view(report: dict, ds: Dataset, source_graph: Graph | None = None) -> dict[str, Any]:
    """Independent boundary checks on the separate G9 named-graph view.

    Reified RDF statements must not silently become corresponding asserted
    triples. 'ScientificResult' remains a model-qualified result, not a
    real-world occurrence. The G9 manifest is a report, not source truth.
    """
    issues: list[str] = []
    expected = {'manifest', 'attributions', 'review', 'conditional', 'candidates'}
    named = report.get('named_graphs', {})
    if set(named) != expected or len(set(named.values())) != 5:
        issues.append('g9_partition_manifest_invalid')
    if report.get('claims_promoted_to_world_facts') != 0:
        issues.append('g9_report_indicates_promotion')
    if report.get('status') != 'qualified_view_evaluated':
        issues.append('g9_engineering_status_not_qualified')
    if report.get('scientific_truth') != 'not_assessed':
        issues.append('g9_report_overstates_truth')
    graphs = _named(ds)
    for kind, iri in named.items():
        if iri not in graphs and kind == 'manifest':
            issues.append('g9_missing_manifest_graph')
    actual = set(graphs)
    # Empty views are allowed: G9 creates the partition even without matches.
    if actual - set(named.values()):
        issues.append('g9_undeclared_nonempty_named_graph')
    manifest = ds.graph(URIRef(named['manifest'])) if 'manifest' in named else Graph()
    if set(manifest.objects(URIRef(report.get('snapshot', 'urn:missing:')), G9.hasNamedGraph)) != {
            URIRef(v) for v in named.values()}:
        issues.append('g9_manifest_does_not_name_all_partitions')
    if any(ds.quads((None, E.applicationPremise, None, None))):
        issues.append('g9_unqualified_adoption_in_export')
    snap = URIRef(report.get('snapshot', 'urn:missing:'))
    if (snap, G9.epistemicStatus, Literal('not_truth_adjudication')) not in manifest:
        issues.append('g9_manifest_claims_truth_or_lacks_epistemic_status')
    attributions = ds.graph(URIRef(named['attributions'])) if 'attributions' in named else Graph()
    review = ds.graph(URIRef(named['review'])) if 'review' in named else Graph()
    for rec in set(attributions.subjects(RDF.type, E.AssertionRecord)):
        if (rec, G9.epistemicKind, Literal('attributed_not_endorsed')) not in attributions:
            issues.append('g9_source_assertion_lost_nonendorsement')
    if source_graph is not None:
        for rec in set(source_graph.subjects(RDF.type, E.AssertionRecord)):
            if set(source_graph.objects(rec, E.assertsContent)) != set(attributions.objects(rec, E.assertsContent)):
                issues.append('g9_source_claim_not_faithfully_preserved')
            if set(source_graph.objects(rec, E.hasProvenance)) != set(attributions.objects(rec, E.hasProvenance)):
                issues.append('g9_source_provenance_not_faithfully_preserved')
        for rec in set(source_graph.subjects(RDF.type, E.GuardianEpistemicDisposition)):
            if set(source_graph.objects(rec, E.guardianDispositionStatus)) != set(review.objects(rec, E.guardianDispositionStatus)):
                issues.append('g9_review_disposition_changed_or_lost')
    for g in graphs.values():
        for node in set(g.subjects(RDF.type, RDF.Statement)):
            s = _one(g, node, RDF.subject, URIRef)
            p = _one(g, node, RDF.predicate, URIRef)
            o = _one(g, node, RDF.object, URIRef)
            if o is None:
                o = _one(g, node, RDF.object, Literal)
            if s is None or p is None or o is None:
                issues.append('g9_ambiguous_reified_statement')
                continue
            if any((s, p, o) in view for view in graphs.values()):
                issues.append('g9_quoted_statement_materialised_as_unqualified_fact')
    return {'status': 'passed' if not issues else 'blocked', 'issues': sorted(set(issues)),
            'named_graph_count': len(named), 'scientific_truth': 'not_assessed',
            'independent_unseen_paper_validation': 'unassessed'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--input', type=Path, default=DEFAULT_DATA)
    p.add_argument('--contract', type=Path, default=DEFAULT_CONTRACT)
    p.add_argument('--output', type=Path)
    p.add_argument('--strict', action='store_true')
    p.add_argument('--check-rr4', action='store_true', help='Execute RR4 and check its qualified view')
    a = p.parse_args()
    root = a.root
    ds = Dataset(default_union=False).parse(root / a.input if not a.input.is_absolute() else a.input, format='trig')
    contract = json.loads((root / a.contract if not a.contract.is_absolute() else a.contract).read_text(encoding='utf-8'))
    report = audit_dataset(ds, contract)
    report['schema_errors'] = schema_check(root)
    if report['schema_errors']:
        report['status'] = 'blocked'
    if a.check_rr4:
        from scripts.rr4_mechanism_composition import assess, qualified_view
        rr4 = assess(root)
        report['rr4_interoperability'] = audit_rr4_view(rr4, qualified_view(rr4))
        if report['rr4_interoperability']['status'] != 'passed':
            report['status'] = 'blocked'
    if a.output is not None:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2, sort_keys=True))
    if a.strict and report['status'] != 'passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
