"""IEF1 read-only RDF/RDFS lower-bound and selected SHACL-shape diagnostic.

This checks narrow positive/forbidden semantic consequences for authored examples.
It does NOT claim OWL 2 DL consistency, scientific truth, or independent generalisation.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:ief1:example:')
SH = Namespace('http://www.w3.org/ns/shacl#')
TBOX = Path('ontology/domains/international-economics-finance/international-relations-foundations.ttl')
SHAPES = Path('constraints/domains/international-economics-finance/international-relations-review.ttl')
DATA = Path('validation/examples/international-economics-finance/ief1_hypothetical_cases.ttl')


def closure(schema: Graph, data: Graph) -> Graph:
    """Finite RDFS subclass/subproperty/domain/range materialisation of supplied TBox.

    No owl:sameAs, owl:equivalentClass, OWL property chains or closed-world negation.
    This deliberately implements a limited, independently auditable oracle.
    """
    out = Graph()
    out += data
    before = set(out)
    subclass = set(schema.triples((None, RDFS.subClassOf, None)))
    subprop = set(schema.triples((None, RDFS.subPropertyOf, None)))
    domains = set(schema.triples((None, RDFS.domain, None)))
    ranges = set(schema.triples((None, RDFS.range, None)))
    # Upward transitive closure: cycles are harmless in finite vocabulary.
    for rels in (subclass, subprop):
        changed = True
        while changed:
            changed = False
            new = {(a, pred, c) for a, pred, b in rels
                   for b2, _, c in rels if b == b2}
            if not new <= rels:
                rels.update(new)
                changed = True
    for s,p,o in before:
        for pred, _, superpred in subprop:
            if p == pred:
                out.add((s, superpred, o))
    for s,p,o in list(out):
        for pred, _, cls in domains:
            if p == pred:
                out.add((s,RDF.type,cls))
        for pred, _, cls in ranges:
            if p == pred:
                out.add((o,RDF.type,cls))
    for s,_,cls in list(out.triples((None,RDF.type,None))):
        for sub,_,sup in subclass:
            if cls == sub:
                out.add((s,RDF.type,sup))
    return out


def review_warnings(shapes: Graph, data: Graph) -> list[dict]:
    """Selected SHACL minCount diagnostics. Use pySHACL for full SHACL execution."""
    out=[]
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        target=shapes.value(shape,SH.targetClass)
        for instance in data.subjects(RDF.type,target):
            for property_shape in shapes.objects(shape,SH.property):
                path=shapes.value(property_shape,SH.path)
                min_count=shapes.value(property_shape,SH.minCount)
                if min_count is not None and len(set(data.objects(instance,path))) < int(min_count):
                    out.append({'focus':str(instance),'path':str(path),'severity':'warning'})
    return sorted(out,key=lambda d:(d['focus'],d['path']))


def assess(root: Path=ROOT) -> dict:
    schema=Graph().parse(root/TBOX,format='turtle')
    shapes=Graph().parse(root/SHAPES,format='turtle')
    data=Graph().parse(root/DATA,format='turtle')
    old=set(data)
    expanded=closure(schema,data)
    positive={
      'trade_is_external_flow':(H.trade,RDF.type,E.ExternalFlowDescription),
      'trade_is_international_description':(H.trade,RDF.type,E.InternationalEconomicRelationDescription),
      'trade_origin_participant':(H.trade,E.describedFlowParticipant,H.producer),
      'flow_has_origin_area':(H.trade,E.externalRelationArea,H.zoneA),
      'flow_has_counterparty_area':(H.trade,E.externalRelationArea,H.zoneB),
      'financial_is_external_flow':(H.unreviewed,RDF.type,E.ExternalFlowDescription),
      'conditional_premise_is_proposition_reference':(H.mechanism,E.externalRelationProposition,H.premise),
      'conditional_conclusion_is_proposition_reference':(H.mechanism,E.externalRelationProposition,H.conditionalResult),
      'external_position_is_international_description':(H.position,RDF.type,E.InternationalEconomicRelationDescription),
      'healthcare_reuses_generic_flow_participant':(H.healthcare,E.describedFlowParticipant,H.facility),
    }
    forbidden={
      'no_trade_event':(H.trade,RDF.type,E.EconomicActivity),
      'no_realised_payment':(H.trade,RDF.type,E.PaymentActivity),
      'no_unreviewed_cross_area_record':(H.unreviewed,RDF.type,E.CrossAreaClassificationRecord),
      'no_auto_adopted_premise':(H.mechanism,E.applicationPremise,H.premise),
      'no_mechanism_result':(H.mechanism,RDF.type,E.ScientificResult),
      'no_automatic_export':(H.trade,RDF.type,E.AccountingTransaction),
      'no_identity':(H.zoneA,OWL.sameAs,H.zoneB),
    }
    failures=[f'absent: {key}' for key, triple in positive.items() if triple not in expanded]
    failures.extend(f'forbidden: {key}' for key,triple in forbidden.items() if triple in expanded)
    if set(data)!=old:
        failures.append('input data mutated')
    return {'status':'passed' if not failures else 'failed',
      'positive_checks':len(positive),'forbidden_checks':len(forbidden),
      'warnings':review_warnings(shapes,data), 'failures':failures,
      'evaluation_type':'author-generated structural/RDFS lower-bound, not scientific unseen-paper evaluation',
      'owl_2_dl_independent_reasoner':'not_assessed'}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--output',type=Path)
    p.add_argument('--strict',action='store_true')
    a=p.parse_args()
    result=assess(a.root)
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,sort_keys=True))
    if a.strict and result['status']!='passed':
        raise SystemExit(1)

if __name__=='__main__':
    main()
