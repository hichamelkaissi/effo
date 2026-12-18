"""IEF6 read-only scoped scenario integration on top of IEF5 structural matching.

Candidate paths are not crises, causation, contagion, welfare claims or world facts.
No ontology graph or input KG is mutated; absent data is unknown, never false.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL
from scripts.ief5_competency import two_step_candidates

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:ief6:fixture:')
TBOX = Path('ontology/domains/international-economics-finance/international-crises-integration.ttl')
DATA = Path('tests/fixtures/international-economics-finance/ief6_hypothetical_cases.ttl')
SHAPES = Path('constraints/domains/international-economics-finance/international-crises-review.ttl')


def exactly_one(graph, subject, pred):
    found = set(graph.objects(subject, pred))
    return next(iter(found)) if len(found) == 1 else None


def evaluate(graph: Graph):
    """Find *candidate* two-step directed structures for explicitly scoped scenarios.

    Consumes IEF5's candidate finder, but only aligns exact view/context pairs.
    Does not assign causal direction, adopt hypotheses or derive empirical outcomes.
    """
    before = set(graph)
    paths = two_step_candidates(graph)
    by_view = {}
    for candidate in paths:
        by_view.setdefault((candidate['view'], candidate['context']), []).append(candidate)
    output, rejected = [], []
    for scenario in sorted(set(graph.subjects(RDF.type, E.InterdisciplinaryScenarioDescription)), key=str):
        ctx = exactly_one(graph, scenario, E.interdisciplinaryScenarioDescriptionContext)
        model = exactly_one(graph, scenario, E.interdisciplinaryScenarioDescriptionModel)
        view = exactly_one(graph, scenario, E.interdisciplinaryScenarioDescriptionView)
        if not all(isinstance(x, URIRef) for x in (ctx, model, view)):
            rejected.append({'scenario': str(scenario), 'reason':'ambiguous_or_missing_model_context_view'})
            continue
        # Require the declared IEF5 view/context to be exact and unique.
        if exactly_one(graph, view, E.scopedNetworkViewDescriptionContext) != ctx:
            rejected.append({'scenario': str(scenario), 'reason':'view_context_mismatch'})
            continue
        for path in by_view.get((str(view), str(ctx)), []):
            output.append({
                'scenario': str(scenario), 'model': str(model), 'context': str(ctx),
                'view': str(view), 'origin': path['origin'],
                'destination': path['destination'], 'witnesses': path['witnesses'],
                'qualification': 'structural_candidate_only_no_contagion_or_policy_effect',
            })
    assert set(graph) == before
    return {'stage':'IEF6','candidate_paths': sorted(output,key=lambda x:(x['scenario'],x['origin'],x['destination'])),
            'rejected_scenarios': rejected,'input_unchanged':True,'world_facts_derived':False,
            'independent_unseen_paper_performance':'unassessed','causal_validity':'not_assessed'}


def schema_closure(schema:Graph, data:Graph):
    """Local finite RDFS lower bound (NOT full OWL 2 DL reasoning)."""
    triples=set(data)
    subclasses={(s,o) for s,_,o in schema.triples((None,RDFS.subClassOf,None))}
    subprops={(s,o) for s,_,o in schema.triples((None,RDFS.subPropertyOf,None))}
    for relation in (subclasses,subprops):
        while True:
            new={(a,c) for a,b in relation for x,c in relation if b==x}
            if new <= relation: break
            relation |= new
    for s,p,o in list(triples):
        triples |= {(s,q,o) for a,q in subprops if p==a}
    domains=list(schema.triples((None,RDFS.domain,None)))
    ranges=list(schema.triples((None,RDFS.range,None)))
    for s,p,o in list(triples):
        triples |= {(s,RDF.type,c) for a,_,c in domains if a==p}
        triples |= {(o,RDF.type,c) for a,_,c in ranges if a==p}
    for s,p,o in list(triples):
        if p==RDF.type:
            triples |= {(s,RDF.type,sup) for sub,sup in subclasses if sub==o}
    return triples


def assess(root=ROOT):
    tbox=Graph().parse(root/TBOX,format='turtle')
    data=Graph().parse(root/DATA,format='turtle')
    original=set(data)
    closure=schema_closure(tbox,data)
    expected={
       'crisis_is_mechanism_description':(H.crisis,RDF.type,E.InternationalMechanismDescription),
       'disturbance_information':(H.fundingShock,RDF.type,E.InformationContent),
       'care_information':(H.care,RDF.type,E.InformationContent),
       'policy_information':(H.facility,RDF.type,E.InformationContent),
       'policy_effect_is_hypothesis':(H.policyEffect,RDF.type,E.ScopedMechanismHypothesis),
       'scenario_view_link':(H.finance,E.interdisciplinaryScenarioDescriptionView,H.financeView),
    }
    forbidden={
       'not_an_observed_crisis':(H.crisis,RDF.type,E.EconomicActivity),
       'not_an_actual_loss':(H.reportedExposure,RDF.type,E.LossOccurrence),
       'no_policy_execution':(H.facility,RDF.type,E.PaymentActivity),
       'no_policy_success':(H.policyEffect,RDF.type,E.ScientificResult),
       'care_not_financial_crisis':(H.care,RDF.type,E.InternationalCrisisAssessment),
       'care_not_financial_network':(H.careView,RDF.type,E.InternationalFinancialNetworkView),
       'no_auto_adopted_premise':(H.crisis,E.applicationPremise,H.fundingConstraintPremise),
       'no_contagion_event':(H.fin1,RDF.type,E.ContagionTransmissionHypothesis),
    }
    fails=['missing '+n for n,t in expected.items() if t not in closure]
    fails+=['forbidden '+n for n,t in forbidden.items() if t in closure]
    result=evaluate(data)
    pairs={(x['scenario'],x['origin'],x['destination']) for x in result['candidate_paths']}
    want={(str(H.finance),str(H.bank),str(H.fund)),(str(H.care),str(H.hospital),str(H.supplier))}
    if pairs!=want:fails.append('wrong scenarios / unseen-domain candidates')
    if result['rejected_scenarios']:fails.append('unexpected rejected scenarios')
    if set(data)!=original:fails.append('modified input graph')
    return {'stage':'IEF6','status':'passed' if not fails else 'failed','positive_checks':len(expected),
            'forbidden_checks':len(forbidden),'candidate_count':len(result['candidate_paths']),
            'failures':fails,'input_unchanged':set(data)==original,
            'owl_dl_validation':'not_assessed','independent_unseen_research':'not_assessed'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--output',type=Path)
    p.add_argument('--strict',action='store_true')
    a=p.parse_args()
    report=assess(a.root)
    text=json.dumps(report,indent=2,sort_keys=True)+'\n'
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(text,encoding='utf-8')
    print(text,end='')
    if a.strict and report['status']!='passed':raise SystemExit(1)

if __name__=='__main__': main()
