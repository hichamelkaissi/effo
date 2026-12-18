import json
from decimal import Decimal
import pytest
from rdflib import Namespace,RDF,RDFS,OWL,URIRef,Literal,XSD,Graph
from rdflib.compare import isomorphic
from scripts.validate_core_decisions import E,ROOT,MODULE,decisions_closure,schema_graph,validate,historical_forecasts
from scripts.validate_expressions import parse
F=Namespace(str(E)+'fixture/core/decisions/')
def data():return parse(ROOT/'tests/fixtures/core_decisions_positive.ttl')
def test_decisions_closure_registry():
    lock=decisions_closure();assert len(lock['modules'])==13
    g=parse(ROOT/MODULE);rows=json.loads((ROOT/'registry/core/decisions-terms.json').read_text())['terms'];ids={URIRef(x['iri']) for x in rows}
    assert len(ids)==len(rows)==61
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,k)}
    for x in lock['modules'].values():
        if x['path']!=MODULE:assert not ids & set(parse(ROOT/x['path']).subjects())
    for row in rows:assert str(g.value(URIRef(row['iri']),RDFS.comment))==row['definition']

def test_ecq027():
    g=data();validate(g)
    assert g.value(F.pref,E.preferenceSituation)==g.value(F.choice,E.choiceSituation)==F.situation
    assert g.value(F.utility,E.utilityPreference)==F.pref and g.value(F.utility,E.utilityFunction)==F.fun
    assert g.value(F.choice,E.selectedAlternative)==F.c
    assert g.value(F.situation,E.decisionScope)==F.ctx
    assert len({F.pref,F.utility,F.choice})==3

def test_ecq028():
    g=data();validate(g)
    # Incomplete recorded comparison relation and choice of an unranked alternative are valid.
    assert set(g.objects(F.pref,E.preferenceComparison))=={F.pair}
    assert F.c not in set(g.objects(F.pair,E.weaklyPreferredAlternative))|set(g.objects(F.pair,E.weaklyDispreferredAlternative))
    # Two candidate representations are allowed; no unique utility or maximisation claim.
    assert set(g.subjects(E.utilityPreference,F.pref))=={F.utility,F.utility2}
    assert g.value(F.utility,E.utilityFunction)!=g.value(F.utility2,E.utilityFunction)
    g.add((F.choice,RDF.type,E.PreferenceRelationRecord))
    with pytest.raises(ValueError,match='categories'):validate(g)

def test_ecq029():
    g=data();validate(g)
    assert Decimal(str(g.value(F.forecast,E.forecastRateFraction)))==Decimal('0.02')
    assert Decimal(str(g.value(F.outcome,E.outcomeRateFraction)))==Decimal('0.03')
    assert g.value(F.forecast,E.expectationIssued)==F.issue
    assert g.value(F.forecast,E.expectationPeriod)==g.value(F.outcome,E.outcomePeriod)==F.period
    assert g.value(F.outcome,E.outcomeObserved)==F.observed

def test_ecq030():
    g=data();validate(g)
    assert historical_forecasts(g,F.agent,'2025-12-31T00:00:00Z')==frozenset()
    assert historical_forecasts(g,F.agent,'2026-01-01T00:00:00Z')=={F.forecast}
    assert historical_forecasts(g,F.authorB,'2026-05-01T00:00:00Z')==frozenset()
    assert F.outcome not in historical_forecasts(g,F.agent,'2026-05-01T00:00:00Z')
    g.add((F.forecast,E.forecastInputSource,F.outcomeSource))
    with pytest.raises(ValueError,match='not definitely available'):validate(g)

def test_ecq035():
    g=data();validate(g)
    for p in (E.mechanismSpecification,E.mechanismContext,E.mechanismClaim,E.mechanismAssumption,E.mechanismEvidence,E.mechanismAttribution):
        assert g.value(F.mechanismA,p)!=g.value(F.mechanismB,p)
    assert g.value(F.mechanismA,E.competingMechanism)==F.mechanismB
    assert g.value(F.assumeA,E.roleContext)==F.specA and g.value(F.assumeB,E.roleContext)==F.specB

def test_ecq036():
    g=data();validate(g)
    assert (F.mechanismA,RDF.type,E.CausalMechanismHypothesis) not in g
    assert (F.pA,OWL.sameAs,F.pB) not in g
    g.add((F.pA,OWL.sameAs,F.bridge));g.add((F.pB,OWL.sameAs,F.bridge))
    with pytest.raises(ValueError,match='merged by identity'):validate(g)

def test_incentive_belief_behaviour():
    g=data();validate(g)
    assert g.value(F.incentive,E.incentiveAlternative)==F.a and g.value(F.choice,E.selectedAlternative)==F.c
    assert g.value(F.belief,E.beliefHolder)==F.agent
    assert g.value(F.behaviour,E.behaviouralModel)==F.specA

def mutate(g,defect):
    if defect=='missing_scope':g.remove((F.situation,E.decisionScope,None))
    elif defect=='untyped_choice':g.remove((F.choice,RDF.type,E.ObservedChoiceRecord))
    elif defect=='choice_outside':g.set((F.choice,E.selectedAlternative,F.outside))
    elif defect=='preference_outside':g.set((F.pair,E.weaklyPreferredAlternative,F.outside))
    elif defect=='incentive_outside':g.set((F.incentive,E.incentiveAlternative,F.outside))
    elif defect=='missing_function':g.remove((F.utility,E.utilityFunction,None))
    elif defect=='missing_domain':g.remove((F.fun,E.mathematicalFunctionDomain,None))
    elif defect=='forecast_as_outcome':g.add((F.forecast,RDF.type,E.RealisedOutcomeRecord))
    elif defect=='future_input':g.set((F.inputAvail,E.availabilityTime,F.observed))
    elif defect=='unknown_input':g.remove((F.inputSource,E.hasAvailability,None))
    elif defect=='publication_only':g.remove((F.inputSource,E.hasAvailability,None));g.add((F.inputSource,E.publicationTime,F.earlier))
    elif defect=='no_evidence':g.remove((F.inputAvail,E.availabilityEvidence,None))
    elif defect=='wrong_audience':g.set((F.inputAvail,E.audience,F.authorB))
    elif defect=='late_issue':g.set((F.forecast,E.expectationIssued,F.observed))
    elif defect=='premature_outcome':g.set((F.outcome,E.outcomeObserved,F.issue))
    elif defect=='self_input':g.add((F.forecast,E.forecastInputSource,F.forecastSource))
    elif defect=='wrong_rate_datatype':g.set((F.forecast,E.forecastRateFraction,Literal('0.02')))
    elif defect=='wrong_assumption':g.set((F.assumeA,E.roleContext,F.specB))
    elif defect=='missing_attribution':g.remove((F.mechanismA,E.mechanismAttribution,None))
    elif defect=='missing_evidence':g.remove((F.mechanismA,E.mechanismEvidence,None))
    elif defect=='merge_mechanisms':g.add((F.mechanismA,OWL.sameAs,F.mechanismB))
    elif defect=='same_claim':g.set((F.mechanismB,E.mechanismClaim,F.pA))
    elif defect=='association_causal':g.add((F.mechanismA,RDF.type,E.CausalMechanismHypothesis))
    return g
@pytest.mark.parametrize('defect',['missing_scope','untyped_choice','choice_outside','preference_outside','incentive_outside','missing_function','missing_domain','forecast_as_outcome','future_input','unknown_input','publication_only','no_evidence','wrong_audience','late_issue','premature_outcome','self_input','wrong_rate_datatype','wrong_assumption','missing_attribution','missing_evidence','merge_mechanisms','same_claim','association_causal'])
def test_decisions_rejects(defect):
    with pytest.raises(ValueError):validate(mutate(data(),defect))

def test_late_forecast_publication():
    g=data();g.set((F.forecastAvail,E.availabilityTime,F.observed));validate(g)
    assert historical_forecasts(g,F.agent,'2026-01-01T00:00:00Z')==frozenset()
    assert historical_forecasts(g,F.agent,'2026-04-02T00:00:00Z')=={F.forecast}

@pytest.mark.parametrize('defect',['none','missing_scope','untyped_choice','missing_function','forecast_as_outcome','wrong_rate_datatype','missing_attribution','missing_evidence','association_causal'])
def test_decisions_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=mutate(data(),defect)
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/decisions.ttl'),inference='none')
    assert conforms==(defect=='none')

@pytest.mark.parametrize('path',[MODULE,'constraints/core/decisions.ttl','tests/fixtures/core_decisions_positive.ttl','tests/fixtures/core_decisions_registry.ttl'])
def test_decisions_roundtrip(path):
    g=parse(ROOT/path);assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))


def test_decisions_foundational_integration():
    from scripts.validate_expressions import validate as expressions
    from scripts.validate_provenance import validate as provenance
    from scripts.validate_science import validate as science
    g=data();before=set(g);validate(g)
    assert expressions(parse(ROOT/'tests/fixtures/core_decisions_registry.ttl'),g,schema_graph())==2
    provenance(g);science(g)
    assert (F.indicator,F.associatedWith,F.agent) in g
    assert not list(g.triples((None,F.causes,None)))
    assert set(g)==before
