"""Explicit scientific record profile; no theorem proving or model equivalence inference."""
from pathlib import Path
from functools import lru_cache
from rdflib import RDF, RDFS, Graph
if __package__:
    from .validate_provenance import E, one, typed, require, ProvenanceError
    from .validate_temporal import _iri
else:
    from validate_provenance import E, one, typed, require, ProvenanceError
    from validate_temporal import _iri


@lru_cache(maxsize=1)
def content_classes():
    """Use only the shipped schema, never instance-supplied subclass axioms."""
    schema=Graph()
    for path in (Path(__file__).resolve().parents[1]/'ontology').rglob('*.ttl'):
        schema.parse(path, format='turtle')
    return frozenset(schema.transitive_subjects(RDFS.subClassOf,E.InformationContent))


def validate(g):
    def records(c, *props):
        nodes=set(g.subjects(RDF.type,c))
        for p in props: nodes.update(g.subjects(p,None))
        for n in nodes: typed(g,n,c)
        return nodes
    def link(n,p,c): return typed(g,one(g,n,p),c)
    for n in records(E.ModelSpecification,E.specifiesModel,E.specificationComponent):
        m=link(n,E.specifiesModel,E.ScientificModel)
        require(n!=m and (n,RDF.type,E.ScientificModel) not in g,'Model/specification identity collision')
        for x in g.objects(n,E.specificationComponent):
            require(_iri(x) and bool(set(g.objects(x,RDF.type)) & content_classes()),'Component must be named and explicitly typed as information content or a recognised subclass')
    for n in records(E.ScientificModel,E.memberOfFamily):
        for x in g.objects(n,E.memberOfFamily): typed(g,x,E.ModelFamily)
    for n in records(E.ModelApplication,E.usesSpecification): link(n,E.usesSpecification,E.ModelSpecification)
    for n in records(E.ScientificResult,E.resultContent,E.resultSpecification):
        link(n,E.resultContent,E.Proposition); link(n,E.resultSpecification,E.ModelSpecification)
    # Existing legacy assignments are left to the Alpha 4 validator unless using this profile's roles.
    roles={E.AssumptionRole,E.HypothesisRole,E.DefinitionRole,E.LimitationRole,E.NecessaryConditionRole,E.SufficientConditionRole,E.ObservationRole}
    for n in records(E.ScientificRoleAssignment,E.scientificRole,E.roleContent,E.roleContext):
        link(n,E.roleContent,E.Proposition)
        role=one(g,n,E.scientificRole); context=one(g,n,E.roleContext)
        require(_iri(role) and _iri(context),'Invalid role assignment')
        kinds={role}
        contexts={context}
        scoped=any((c,RDF.type,k) in g for c in contexts for k in (E.ModelSpecification,E.ScientificInvestigation,E.ScientificResult))
        if not (kinds & roles or scoped): continue
        typed(g,n,E.ScientificRoleAssignment); link(n,E.roleContent,E.Proposition)
        k=one(g,n,E.scientificRole); ctx=one(g,n,E.roleContext)
        require(k in roles,'Unknown scientific role in scientific profile')
        allowed={E.ModelSpecification,E.ScientificInvestigation,E.ScientificResult}
        if k in {E.NecessaryConditionRole,E.SufficientConditionRole}: allowed={E.ScientificResult}
        if k==E.ObservationRole: allowed={E.ScientificInvestigation}
        require(_iri(ctx) and any((ctx,RDF.type,c) in g for c in allowed),'Invalid scientific role context')
    for n in records(E.ModelComparison,E.comparisonBaseline,E.comparisonTarget,E.comparisonKind,E.comparisonAssertion,E.comparisonCondition):
        a=link(n,E.comparisonBaseline,E.ModelSpecification); b=link(n,E.comparisonTarget,E.ModelSpecification)
        require(a!=b,'Comparison endpoints must differ')
        k=one(g,n,E.comparisonKind)
        require(k in {E.ExtensionComparison,E.GeneralisationComparison,E.SpecialisationComparison,E.RelaxationComparison,E.ConditionalEquivalenceComparison,E.AlternativeFormulationComparison},'Unknown comparison kind')
        ar=link(n,E.comparisonAssertion,E.AssertionRecord); link(ar,E.assertsContent,E.Proposition)
        conditions=list(g.objects(n,E.comparisonCondition))
        if k==E.ConditionalEquivalenceComparison: require(bool(conditions),'Conditional equivalence requires explicit condition')
        for x in conditions: typed(g,x,E.Proposition)
    for n in records(E.ScientificContribution,E.contributionAgent,E.contributionModel,E.contributionSource,E.contributionKind):
        require(_iri(one(g,n,E.contributionAgent)),'Contribution needs named agent')
        link(n,E.contributionModel,E.ScientificModel); link(n,E.contributionSource,E.SourceVersion)
        require(one(g,n,E.contributionKind) in {E.IntroductionContribution,E.ExtensionContribution,E.FormalisationContribution},'Unknown contribution kind')


def contextual_roles(g, context, role):
    """Return explicit (assignment, proposition) pairs, not truth or proof claims.

    Empty means no matching recorded assignments, not absence of assumptions.
    """
    validate(g)
    require(_iri(context) and any((context,RDF.type,c) in g for c in
        (E.ModelSpecification,E.ScientificResult,E.ScientificInvestigation)), 'Expected named scientific context')
    require(role in {E.AssumptionRole,E.HypothesisRole,E.DefinitionRole,E.LimitationRole,
        E.NecessaryConditionRole,E.SufficientConditionRole,E.ObservationRole},'Unknown requested role')
    return frozenset((n,one(g,n,E.roleContent)) for n in g.subjects(E.roleContext,context)
        if (n,E.scientificRole,role) in g)
