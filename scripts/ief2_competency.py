"""IEF2 bounded RDFS and structural-competency acceptance (not scientific proof)."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, OWL, RDFS
from scripts.ief1_competency import closure, review_warnings

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:ief2:test:')
MODULE = Path('ontology/domains/international-economics-finance/trade-production-networks.ttl')
BASE = Path('ontology/domains/international-economics-finance/international-relations-foundations.ttl')
SHAPES = Path('constraints/domains/international-economics-finance/trade-production-review.ttl')
DATA = Path('validation/examples/international-economics-finance/ief2_hypothetical_cases.ttl')
BRIDGE = Path('validation/examples/international-economics-finance/ief2_structural_bridge.ttl')


def assess(root: Path = ROOT):
    schema = Graph().parse(root / BASE, format='turtle')
    schema += Graph().parse(root / MODULE, format='turtle')
    input_graph = Graph().parse(root / DATA, format='turtle')
    old = set(input_graph)
    expanded = closure(schema, input_graph)
    positive = {
      'snapshot-structure': (X.tradeNetwork, RDF.type, E.ProductionStructureDescription),
      'sourcing-structure': (X.sourcing, RDF.type, E.ProductionStructureDescription),
      'trade-mechanism': (X.assessment, RDF.type, E.InternationalMechanismDescription),
      'comparison-superclass': (X.comparison, RDF.type, E.InternationalRelativeComparisonDescription),
      'comparative-parent': (X.comparison, E.crossAreaComparisonItem, X.areaA),
      'dependency-information': (X.dependency, RDF.type, E.InformationContent),
      'stage-information': (X.stage1, RDF.type, E.InformationContent),
      'care-structure': (X.careNetwork, RDF.type, E.ProductionStructureDescription),
      'care-input-entity': (X.medicalSupplies, RDF.type, E.Entity),
      'mechanism-premise-reference': (X.assessment, E.externalRelationProposition, X.assumedTechnology),
      'mechanism-conclusion-reference': (X.assessment, E.externalRelationProposition, X.conditionalSpecialisation),
    }
    forbidden = {
      'no-realised-process': (X.stage1, RDF.type, E.ProductionActivity),
      'no-flow-from-network': (X.tradeNetwork, RDF.type, E.InternationalTradeFlowDescription),
      'no-care-trade': (X.careNetwork, RDF.type, E.InternationalTradeFlowDescription),
      'no-inferred-international-flow': (X.careDependency, RDF.type, E.ExternalFlowDescription),
      'no-auto-payment': (X.dependency, RDF.type, E.PaymentActivity),
      'no-auto-truth': (X.assessment, RDF.type, E.ScientificResult),
      'no-auto-adoption': (X.assessment, E.applicationPremise, X.assumedTechnology),
      'no-auto-border': (X.stage1, OWL.differentFrom, X.stage2),
      'no-transitive-causal-fact': (X.stage1, X.causes, X.stage2),
      'no-equated-positions': (X.sourcing, RDF.type, E.ExternalPositionDescription),
    }
    failures = [f'missing:{k}' for k,t in positive.items() if t not in expanded]
    failures += [f'forbidden:{k}' for k,t in forbidden.items() if t in expanded]
    if set(input_graph) != old:
        failures.append('input_mutated')
    shapes=Graph().parse(root / SHAPES,format='turtle')
    from scripts.g5_structural_generalisation import evaluate
    bridge=Graph().parse(root / BRIDGE,format='turtle')
    old_bridge=set(bridge)
    match=evaluate(bridge)
    got={(r['subject']['iri'],r['object']['iri']) for r in match['candidate_conclusions']}
    if got != {(str(X.stage1),str(X.stage2)),(str(X.careStage),str(X.wardStage))}:
        failures.append('structural_reuse_mismatch')
    if match['conditional_results'] or set(bridge)!=old_bridge:
        failures.append('candidate_promoted_or_mutation')
    return {
       'stage':'IEF2', 'status':'passed' if not failures else 'failed',
       'positive_checks':len(positive),'forbidden_checks':len(forbidden),
       'structural_candidate_count':len(got),'validation_warnings':review_warnings(shapes,input_graph),
       'failures':failures, 'owl_2_dl_hermit':'not_run_locally',
       'independent_unseen_paper_evaluation':'not_assessed',
       'claim':'author-designed competency cases for reusable structural semantics, not empirical generality'
    }


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--output',type=Path);p.add_argument('--strict',action='store_true');a=p.parse_args()
    result=assess(a.root)
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(result,sort_keys=True))
    if a.strict and result['status']!='passed':raise SystemExit(1)

if __name__=='__main__':main()
