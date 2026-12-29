"""Fail-closed independent Financial Networks Phase 2 consumer/ontology audit.

Never authorise a release, infer real payment or override the locked historical
specialised-reasoning, accounting or Epistemic Guardian import closures.
"""
from hashlib import sha256
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import (
    canonical_iri, historical_asset_path, historical_bytes, historical_graph, migrated_version,
)
from rdflib import Graph, OWL, RDF, RDFS, URIRef, SH

from scripts.release_inventory import ontology_inventory

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'docs/validation/financial-networks-foundations-profile-lock.json'
CANONICAL = 'ontology/domains/financial-networks/financial-network-foundations.ttl'
CONSUMER = 'ontology/profiles/effo-financial-networks.ttl'
SHAPES = 'constraints/domains/financial-networks/financial-network-foundations.ttl'
BASE = 'https://w3id.org/effo/'
TERM_NAMES = {
    'FinancialNetworkSnapshot', 'FinancialNetworkLiabilityEntry',
    'FinancialNetworkSettlementWindow', 'FinancialNetworkSettlementRecord',
    'FinancialNetworkExposureAssessment', 'FinancialNetworkStressTransmissionHypothesis',
}
SHARED_MODEL_FIELDS = {
    URIRef(BASE+name) for name in (
        'financialNetworkModelUnit', 'financialNetworkModelLimitations',
        'financialNetworkModelMechanism', 'financialNetworkAssumptionScope',
        'financialNetworkAssumptionKind',
    )
}


def require(cond, reason):
    if not cond:
        raise ValueError('Financial network foundations: ' + reason)


def check(root=ROOT):
    root = Path(root).resolve()
    lock = json.loads((root / LOCK).read_text(encoding='utf-8'))
    require(lock['opt_in'] and not lock['release_ready'] and
            lock['status'] == 'development_independent_consumer_profile_not_economic_truth_certification',
            'profile claimed an unauthorised release')
    for key in ('historical_ontology_modified','source_authenticity_implies_truth',
                'automatic_default_inference','actual_payment_asserted',
                'cross_currency_aggregation_inferred','shacl_triple_generation',
                'allow_external_imports'):
        require(lock[key] is False, 'non-endorsement policy weakened: ' + key)
    require(lock['module'] == BASE+'ontology/domains/financial-network-foundations' and
            lock['consumer'] == BASE+'ontology/profiles/effo-financial-networks',
            'unexpected canonical or distribution ontology IRI')
    require(lock['direct_imports'] == {
        'consumer':[lock['module']],
        'module':[BASE+'ontology/core/financial-instruments']
    }, 'source import contract changed')

    for name,digest in {**lock['sha256'], **lock['phase1_dependencies']}.items():
        file = historical_asset_path(root, name)
        require(file.is_file(), 'missing source: ' + name)
        require(sha256(historical_bytes(root, name)).hexdigest() == digest, 'source bytes changed: ' + name)
    historic = root / lock['historical_phase9_path']
    require(historic.is_file() and
            sha256(historic.read_bytes()).hexdigest() == lock['historical_phase9_sha256'],
            'historical Phase 9 profile changed')
    entries = ontology_inventory(root)
    require(lock['consumer'] in entries and lock['module'] in entries, 'missing ontology declaration')
    require(entries[lock['module']]['path'] == CANONICAL and
            entries[lock['consumer']]['path'] == CONSUMER, 'moved ontology module')
    require(entries[lock['module']]['version'] == str(migrated_version(root, lock['module']+'/'+lock['version'])) and
            entries[lock['consumer']]['version'] == str(migrated_version(root, lock['consumer']+'/0.1.0-alpha.1')),
            'ontology version identity changed')
    require(entries[lock['module']]['imports'] == lock['direct_imports']['module'] and
            entries[lock['consumer']]['imports'] == lock['direct_imports']['consumer'],
            'direct import chain changed')

    visited,visiting = set(),set()
    def visit(iri):
        require(iri in entries, 'unresolved local import: ' + iri)
        require(iri not in visiting,'cyclic import: '+iri)
        if iri in visited:
            return
        visiting.add(iri)
        for dep in entries[iri]['imports']:
            visit(dep)
        visiting.remove(iri)
        visited.add(iri)
    visit(lock['consumer'])
    actual = {entries[iri]['path'] for iri in visited}
    expected = set(lock['expected_closure_paths'])
    require(len(expected) == 13 == lock['expected_closure_count'] and
            actual == expected, 'independent network import closure differs from 13-document lock')
    require(all(p in (CANONICAL,CONSUMER,'ontology/effo.ttl') or
                p.startswith(('ontology/core/','ontology/foundations/')) for p in actual),
            'network distribution imports unrelated specialist domain')

    profile = Graph().parse(root / CONSUMER, format='turtle')
    entry=URIRef(lock['consumer'])
    allowed = {RDF.type, OWL.versionIRI, OWL.imports, RDFS.label, RDFS.comment}
    require(all(s == entry and p in allowed and (p != RDF.type or o == OWL.Ontology)
                for s,p,o in profile), 'consumer profile contains additional semantic axioms')
    module = Graph().parse(root / CANONICAL, format='turtle')
    require(set(module.subjects(RDF.type, OWL.Ontology)) == {URIRef(lock['module'])},
            'ambiguous canonical module identity')
    declared={str(node) for node in module.subjects(RDF.type, OWL.Class)}
    require(declared == {BASE + x for x in TERM_NAMES}, 'unexpected network class declarations')
    for term in TERM_NAMES:
        require((URIRef(BASE+term), RDFS.subClassOf, URIRef(BASE+'InformationContent')) in module,
                'reified source-attributed record boundary changed: ' + term)
    require(len(list(module.subjects(RDF.type, OWL.ObjectProperty))) == lock['object_properties'] == 24,
            'object property count changed')
    historic_module = historical_graph(root, CANONICAL)
    historic_fields = set(historic_module.subjects(RDF.type, OWL.DatatypeProperty))
    require(len(historic_fields) == lock['datatype_properties'] == 17,
            'historical datatype property count changed')
    live_fields = {canonical_iri(root, field) for field in historic_fields} | SHARED_MODEL_FIELDS
    require(set(module.subjects(RDF.type, OWL.DatatypeProperty)) == live_fields,
            'unexpected live datatype properties')
    for graph in (module,profile):
        for predicate in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,
                          OWL.propertyChainAxiom):
            require(not list(graph.triples((None,predicate,None))),
                    'unreviewed ontology identity or inference')
    shapes = Graph().parse(root / SHAPES, format='turtle')
    require(len(list(shapes.subjects(RDF.type, SH.NodeShape))) == lock['shacl_shapes'] == 6,
            'mandatory shapes missing')
    require(len(list(shapes.triples((None,SH.select,None)))) == lock['shacl_sparql_controls'] == 16,
            'mandatory non-generative SPARQL controls missing')
    for predicate in (SH.rule,SH.construct,OWL.sameAs,OWL.equivalentClass):
        require(not list(shapes.triples((None,predicate,None))), 'SHACL inference/truth promotion forbidden')
    return {'consumer':lock['consumer'],'closure_documents':len(visited),
            'canonical_classes':len(declared),'historical_phase9_preserved':True,
            'release_certified':False}


if __name__ == '__main__':
    print(json.dumps(check(),indent=2))
