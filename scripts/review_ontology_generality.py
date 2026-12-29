"""Read-only semantic review inventory. Findings are review prompts, not errors."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from rdflib import Graph, RDF, RDFS, OWL, URIRef
from rdflib.namespace import SH


def review(root):
    root = Path(root)
    owners = defaultdict(set)
    labels = defaultdict(set)
    rows = []
    for path in sorted((root / 'ontology').rglob('*.ttl')):
        g = Graph().parse(path, format='turtle')
        rel = path.relative_to(root).as_posix()
        terms = {s for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                 for s in g.subjects(RDF.type, t) if isinstance(s, URIRef)}
        for term in terms:
            owners[str(term)].add(rel)
            for label in g.objects(term, RDFS.label):
                labels[(label.language or '', ' '.join(str(label).casefold().split()))].add(str(term))
        counts = {str(p).split('#')[-1]: len(list(g.triples((None,p,None))))
                  for p in (OWL.disjointWith, OWL.equivalentClass, OWL.someValuesFrom,
                            OWL.allValuesFrom, OWL.cardinality, OWL.minCardinality,
                            OWL.maxCardinality, OWL.qualifiedCardinality,
                            OWL.minQualifiedCardinality, OWL.maxQualifiedCardinality,
                            OWL.oneOf, RDFS.domain, RDFS.range)}
        rows.append({'path':rel,'named_terms':len(terms),'axiom_counts':counts})
    profiles=[]
    for path in sorted((root/'constraints').rglob('*.ttl')):
        g=Graph().parse(path,format='turtle')
        profiles.append({'path':path.relative_to(root).as_posix(),
                         'counts':{str(p).split('#')[-1]:len(list(g.triples((None,p,None))))
                                   for p in (SH.minCount,SH.maxCount,SH['in'],SH.closed,SH.select)}})
    return {'ontology_modules':rows,'constraint_profiles':profiles,
            'repeated_declarations':{k:sorted(v) for k,v in sorted(owners.items()) if len(v)>1},
            'shared_labels':[{'language':k[0],'label':k[1],'terms':sorted(v)} for k,v in sorted(labels.items()) if len(v)>1],
            'interpretation':'Review prompts only; neither duplicate meaning nor invalidity is established.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
    print(json.dumps(review(p.parse_args().repo),indent=2))
