"""Read-only IEF1-IEF6 cross-module acceptance; not independent scientific validation.

Operates on six authored modules and illustrative fixtures. Not a complete OWL DL
reasoner, market-data oracle, scientific inference judge, or live KG builder.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
DIR=Path('ontology/domains/international-economics-finance')
REVIEW=Path('constraints/domains/international-economics-finance')
FIX=Path('validation/examples/international-economics-finance')
PROFILE='international-economics-finance-integration-profile'
EXPECTED_MODULES={
    'international-relations-foundations',
    'trade-production-networks',
    'external-accounts-positions-valuation',
    'exchange-rates-parity-arbitrage',
    'international-financial-markets-exposures',
    'international-crises-integration',
}


def _read(root):
    files=sorted((root/DIR).glob('*.ttl'))
    indexed={}
    for p in files:
        g=Graph().parse(p,format='turtle')
        ids=list(g.subjects(RDF.type,OWL.Ontology))
        if len(ids)!=1 or str(ids[0]) in indexed:
            raise ValueError('duplicate_or_missing_ontology_iri:'+str(p))
        indexed[str(ids[0])]=(g,p)
    return indexed


def _import_closure(index, root_iri):
    seen=set();active=set()
    def visit(iri):
        if iri in active:
            raise ValueError('import_cycle:'+iri)
        if iri in seen:
            return
        if iri not in index:
            raise ValueError('unresolved_local_ief_import:'+iri)
        active.add(iri)
        g,_=index[iri]
        for dep in g.objects(URIRef(iri),OWL.imports):
            key=str(dep)
            if key in index:
                visit(key)
            elif key!='https://w3id.org/effo/ontology/context':
                raise ValueError('unexpected_external_import:'+key)
        active.remove(iri)
        seen.add(iri)
    visit(root_iri)
    return seen


def _rdfs_entailments(schema:Graph,data:Graph):
    """Finite selected RDFS closure over the supplied modules, not an OWL2 reasoner."""
    triples=set(data)
    subcls=set(schema.subject_objects(RDFS.subClassOf))
    subprop=set(schema.subject_objects(RDFS.subPropertyOf))
    for pairs in (subcls,subprop):
        while True:
            added={(a,c) for a,b in pairs for b2,c in pairs if b==b2}
            if added <= pairs:break
            pairs |= added
    domains=list(schema.subject_objects(RDFS.domain))
    ranges=list(schema.subject_objects(RDFS.range))
    while True:
        extra=set()
        for s,p,o in triples:
            extra.update((s,parent,o) for child,parent in subprop if child==p)
            extra.update((s,RDF.type,c) for prop,c in domains if prop==p)
            if isinstance(o,URIRef):
                extra.update((o,RDF.type,c) for prop,c in ranges if prop==p)
            if p==RDF.type:
                extra.update((s,RDF.type,c) for child,c in subcls if child==o)
        if extra <= triples:break
        triples |= extra
    return triples


def assess(root=ROOT):
    root=Path(root)
    errors=[]
    index=_read(root)
    profile='https://w3id.org/effo/ontology/domains/international-economics-finance/'+PROFILE
    if profile not in index:
        raise ValueError('IEF integration profile missing')
    included=_import_closure(index,profile)
    included_names={iri.rsplit('/',1)[-1] for iri in included}-{PROFILE}
    if included_names!=EXPECTED_MODULES:
        errors.append('missing_or_extra_module_imports:'+repr(sorted(included_names)))
    schema=Graph()
    for iri in included:
        schema+=index[iri][0]
    module_ontology=set(index)-{profile}
    decl={}
    for iri in module_ontology:
        g=index[iri][0]
        for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            for term in g.subjects(RDF.type,kind):
                decl.setdefault(term,[]).append(iri)
                if not g.value(term,RDFS.label) or not g.value(term,RDFS.comment):
                    errors.append('undocumented_term:'+str(term))
    duplicate=[str(x) for x,y in decl.items() if len(y)!=1]
    if duplicate:errors.append('duplicate_vocabulary_declarations:'+repr(duplicate[:10]))
    prohibited=(OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.inverseOf)
    for p in prohibited:
        if list(schema.triples((None,p,None))):errors.append('unexpected_global_axiom:'+str(p))
    if list(schema.subjects(RDF.type,OWL.NamedIndividual)):
        errors.append('production_TBox_contains_named_individuals')
    shape_files=sorted((root/REVIEW).glob('*.ttl'))
    if len(shape_files)!=6:errors.append('expected_six_IEF_soft_review_files')
    properties=0
    for path in shape_files:
        shapes=Graph().parse(path,format='turtle')
        for node in shapes.subjects(RDF.type,SH.NodeShape):
            if shapes.value(node,SH.severity)!=SH.Warning:
                errors.append('nonwarning_node:'+str(node))
            for pshape in shapes.objects(node,SH.property):
                properties+=1
                if shapes.value(pshape,SH.severity)!=SH.Warning:
                    errors.append('nonwarning_property:'+str(node))
                if not shapes.value(pshape,SH.path):
                    errors.append('missing_review_path:'+str(node))
    data=Graph()
    fixture_files=sorted((root/FIX).glob('ief[1-6]_hypothetical_cases.ttl'))
    if len(fixture_files)!=6:errors.append('expected_six_hypothetical_fixtures')
    for path in fixture_files:data+=Graph().parse(path,format='turtle')
    original=set(data)
    consequences=_rdfs_entailments(schema,data)
    forbidden_classes={E.PaymentActivity,E.ScientificResult,E.LossOccurrence,E.EconomicActivity}
    unexpected=[(str(s),str(o)) for s,p,o in consequences-original if p==RDF.type and o in forbidden_classes]
    if unexpected:errors.append('unexpected_world_promotion:'+repr(unexpected[:10]))
    from scripts.ief5_competency import two_step_candidates
    from scripts.ief6_competency import evaluate
    paths5=two_step_candidates(data)
    paths6=evaluate(data)
    if len(paths5)!=4 or len(paths6['candidate_paths'])!=2:
        # Each of the two fixture files IEF5/IEF6 contains 2 distinct cases.
        errors.append(f'unexpected_structural_candidates:{len(paths5)}/{len(paths6["candidate_paths"])}')
    if set(data)!=original:errors.append('modified_original_graph')
    return dict(
        status='engineering_passed_local_ief_scope' if not errors else 'engineering_failed',
        stage='IEF1-IEF6',
        included_modules=sorted(included_names),
        ontology_triples=len(schema),
        schema_classes=sum(1 for x in decl if (x,RDF.type,OWL.Class) in schema),
        declared_terms=len(decl),
        shacl_property_shapes=properties,
        authored_fixture_files=len(fixture_files),
        authored_structural_candidates={'ief5':len(paths5),'ief6':len(paths6['candidate_paths'])},
        full_repository_owl_dl_reasoning='not_assessed',
        independent_unseen_paper_reasoning='not_assessed',
        scientific_acceptance='pending_independent_blinded_adjudication',
        failures=errors)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--strict',action='store_true')
    a=ap.parse_args()
    result=assess(a.root)
    blob=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(blob,encoding='utf-8')
    print(blob,end='')
    if a.strict and result['status']!='engineering_passed_local_ief_scope':raise SystemExit(1)
if __name__=='__main__':main()
