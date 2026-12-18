"""Model-local causal records. No causal discovery or effect identification."""
from rdflib import RDF, URIRef
from scripts.validate_mathematics import E, one, typed, R
from scripts.validate_inference import number

def graph_structure(g,n):
    typed(g,n,E.CausalGraph)
    mode=one(g,n,E.graphProfile)
    if mode not in (E.AcyclicGraphProfile,E.FeedbackGraphProfile): raise ValueError('unknown graph profile')
    nodes=set(g.objects(n,E.graphVariable)); edges=set()
    if not nodes: raise ValueError('empty graph')
    for v in nodes: typed(g,v,E.MathematicalSymbol)
    for edge in g.objects(n,E.graphEdge):
        typed(g,edge,E.CausalEdge); a=one(g,edge,E.edgeCause); b=one(g,edge,E.edgeEffect)
        if a not in nodes or b not in nodes or a==b or (a,b) in edges: raise ValueError('invalid edge')
        edges.add((a,b))
    if mode==E.AcyclicGraphProfile:
        remaining=set(nodes)
        while remaining:
            roots=remaining-{b for a,b in edges if a in remaining}
            if not roots: raise ValueError('cycle in DAG profile')
            remaining-=roots
    return nodes,edges,mode

def assignments(g,records,nodes):
    out={}
    for a in records:
        typed(g,a,E.InterventionAssignment); v=one(g,a,E.assignmentVariable)
        if v not in nodes or v in out or one(g,v,E.mathematicalSymbolSort)!=R: raise ValueError('invalid assignment variable')
        out[v]=number(g,a,E.assignmentNumber)
    return out

def query(g,n):
    typed(g,n,E.CausalQuery); nodes,edges,profile=graph_structure(g,one(g,n,E.queryGraph))
    mode=one(g,n,E.queryMode)
    if one(g,n,E.queryOutcome) not in nodes: raise ValueError('unknown query outcome')
    obs=assignments(g,g.objects(n,E.queryObservation),nodes); act=assignments(g,g.objects(n,E.queryIntervention),nodes)
    if mode==E.ObservationalQuery and not act: return
    if mode==E.InterventionalQuery and act and not obs: return
    if mode==E.CounterfactualQuery and act and obs: return
    raise ValueError('invalid query mode or assignments')

def intervened_edges(g,n,assign):
    """Graph surgery only for declared DAG; no numerical inference."""
    nodes,edges,mode=graph_structure(g,n)
    if mode!=E.AcyclicGraphProfile: raise ValueError('feedback surgery unsupported')
    targets=set(assignments(g,assign,nodes))
    if not targets: raise ValueError('missing intervention')
    return {(a,b) for a,b in edges if b not in targets}

def uncertainty(g,n):
    typed(g,n,E.UncertaintyDescription)
    if not isinstance(one(g,n,E.uncertaintyTarget),URIRef): raise ValueError('target must be named')
    if one(g,n,E.uncertaintyKind) not in (E.AleatoryUncertainty,E.ParameterUncertainty,E.StructuralUncertainty,E.AmbiguityUncertainty): raise ValueError('unsupported uncertainty kind')
    method=one(g,n,E.uncertaintyMethod); typed(g,method,E.AssessmentMethod)
    from rdflib import Literal
    version=one(g,method,E.methodVersion)
    if not isinstance(version,Literal) or not str(version).strip(): raise ValueError('missing method version')

def validate(g):
    errors=[]
    for t,fn,fields in [(E.CausalGraph,graph_structure,(E.graphProfile,E.graphVariable,E.graphEdge)),(E.CausalQuery,query,(E.queryGraph,E.queryMode,E.queryOutcome,E.queryObservation,E.queryIntervention)),(E.UncertaintyDescription,uncertainty,(E.uncertaintyTarget,E.uncertaintyKind,E.uncertaintyMethod))]:
        nodes=set(g.subjects(RDF.type,t))
        for field in fields: nodes.update(g.subjects(field,None))
        for n in sorted(nodes,key=str):
            try: fn(g,n)
            except ValueError as exc: errors.append(f'{n}: {exc}')
    # The complete causal-record profile requires edges and assignments to
    # be anchored in at least one graph or query. Sharing is permitted.
    for t,fields,owners in [
        (E.CausalEdge,(E.edgeCause,E.edgeEffect),(E.graphEdge,)),
        (E.InterventionAssignment,(E.assignmentVariable,E.assignmentNumber),(E.queryObservation,E.queryIntervention))
    ]:
        nodes=set(g.subjects(RDF.type,t))
        for field in fields: nodes.update(g.subjects(field,None))
        for owner in owners: nodes.update(g.objects(None,owner))
        for n in sorted(nodes,key=str):
            try:
                typed(g,n,t)
                if not any(list(g.subjects(owner,n)) for owner in owners):
                    raise ValueError('orphan causal record')
            except ValueError as exc: errors.append(f'{n}: {exc}')
    return errors
