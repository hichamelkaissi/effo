"""AP4: scoped pricing accounts and epistemic boundaries; synthetic examples."""
from hashlib import sha1
from pathlib import Path
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
IRI = E['ontology/domains/asset-pricing-mechanisms']
CORE = E['ontology/core/decisions']
MODULE = ROOT/'ontology/domains/asset-pricing/asset-pricing-mechanisms.ttl'
SHAPES = ROOT/'constraints/domains/asset-pricing/asset-pricing-mechanisms-structural.ttl'
PROPS = {
    E.pricingRepresentation: E.InformationContent,
    E.pricingMarket: E.Market,
    E.pricingResult: E.ScientificResult,
    E.pricingAssessment: E.EvidenceAssessment,
    E.pricingEquilibriumCandidate: E.ModelEquilibriumSolution,
}


def parse(path):
    return Graph().parse(path, format='turtle')


def terms(g):
    return {t for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                        OWL.AnnotationProperty, OWL.NamedIndividual) for t in g.subjects(RDF.type, k)}


def test_minimal_open_schema():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {CORE}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/asset-pricing-mechanisms/0.1.0-alpha.1']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.PricingMechanismRecord}
    assert set(g.objects(E.PricingMechanismRecord, RDFS.subClassOf)) == {E.EconomicMechanismRecord}
    assert set(g.objects(E.PricingMechanismRecord, OWL.disjointWith)) == {E.Occurrence}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPS)
    for p, r in PROPS.items():
        assert set(g.objects(p, RDFS.domain)) == {E.PricingMechanismRecord}
        assert set(g.objects(p, RDFS.range)) == {r}
    for t in terms(g):
        assert (t, RDFS.label, None) in g and (t, RDFS.comment, None) in g
    for k in (OWL.NamedIndividual, OWL.DatatypeProperty, OWL.FunctionalProperty,
              OWL.InverseFunctionalProperty, OWL.Restriction):
        assert not list(g.subjects(RDF.type, k))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
              OWL.propertyChainAxiom, OWL.hasKey, OWL.oneOf, OWL.unionOf):
        assert not list(g.triples((None, p, None)))


def test_optional_structural_shapes():
    s = parse(SHAPES)
    for p in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.minInclusive,
              SH.maxInclusive, SH.rule, SH.select, SH.construct):
        assert not list(s.triples((None, p, None)))
    for p, r in PROPS.items():
        assert any((shape, SH.targetClass, E.PricingMechanismRecord) in s and
                   (prop, SH.path, p) in s and (prop, SH['class'], r) in s and
                   (prop, SH.nodeKind, SH.BlankNodeOrIRI) in s
                   for shape, prop in s.subject_objects(SH.property)), p


def selected_schema(*roots):
    from scripts.inspect_ontology_modules import inventory, plan
    entries = plan(inventory(ROOT), tuple(map(str, roots)))
    g = Graph()
    for entry in entries:
        g.parse(ROOT/entry['path'], format='turtle')
    return entries, g


def test_live_imports_and_no_duplicate_terms():
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    def select(*roots):
        return {x['iri'] for x in plan(modules, tuple(map(str, roots)))}
    assert len(select(CORE)) == 13
    assert select(IRI) == select(CORE) | {str(IRI)}
    new = terms(parse(MODULE))
    for iri, entry in modules.items():
        if iri != str(IRI):
            assert not new & terms(parse(ROOT/entry['path'])), iri
    for other in (E['ontology/domains/asset-pricing-payoffs'], E['ontology/domains/asset-pricing-portfolio'],
                  E['ontology/domains/statistical-evaluation'], E['ontology/epistemic-evaluation'],
                  E['ontology/profiles/effo-financial-networks'], E['ontology/profiles/effo-accounting'],
                  E['ontology/domains/microeconomics-welfare-social-choice']):
        assert str(other) not in select(IRI) and str(IRI) not in select(other)
        assert select(IRI, other) == select(IRI) | select(other)
    _, schema = selected_schema(IRI)
    for c in set(PROPS.values()) | {E.EconomicMechanismRecord, E.Occurrence}:
        assert (c, RDF.type, OWL.Class) in schema


def test_archived_adapters_and_previous_evidence():
    expected = {
        'tests/test_specialised_reasoning_closure.py':'5494fc58d989b397eabeb1bf6093e3e1744955b3',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'d50cfbef0d0ef8aadbe5d6ffd7d1e19326a9e3f8',
        'docs/validation/owl-pass-contract.json':'f7bc217b448548d69b57473359f2907df0811f98',
        'tests/test_unified_evidence.py':'f2cdeaca04d588fbb47f6a06357eb04dd57dbd1f',
    }
    archive = ROOT/'docs/validation/archive/asset-pricing-ap4/pre-integration'
    for rel, h in expected.items():
        raw = (archive/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == h, rel
    old = json.loads((archive/'docs/validation/owl-pass-contract.json.txt').read_text())
    new = json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    entries = new['expected_pass_entries']
    assert entries[:242] == migrated_owl_pass_entries(ROOT, old['expected_pass_entries'])
    assert len(entries) == len(set(entries)) >= 250
    assert sum(label.startswith('AP4: ') for label in entries) == 8
    assert new['question_controls'] == old['question_controls']
    assert new['requirement_controls'] == old['requirement_controls']
    java = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text()
    for label in entries[242:250]:
        assert label.startswith('AP4: ') and java.count('"'+label+'"') == 1


def fixture(topic):
    g = Graph(); n = Namespace('urn:effo:ap4:'+topic+':')
    def t(node, cls): g.add((node, RDF.type, cls))
    def l(a,p,b): g.add((a,p,b))
    for node,cls in [(n.a,E.PricingMechanismRecord),(n.b,E.PricingMechanismRecord),
                     (n.modelA,E.ModelSpecification),(n.modelB,E.ModelSpecification),
                     (n.ruleA,E.MathematicalSymbol),(n.ruleB,E.InformationContent),
                     (n.premise,E.Proposition),(n.role,E.ScientificRoleAssignment),
                     (n.conclusion,E.Proposition),(n.result,E.ScientificResult),
                     (n.support,E.EvidenceAssessment),(n.challenge,E.EvidenceAssessment),
                     (n.incomplete,E.PricingMechanismRecord)]: t(node,cls)
    for a,p,b in [(n.a,E.mechanismSpecification,n.modelA),(n.b,E.mechanismSpecification,n.modelB),
                  (n.a,E.pricingRepresentation,n.ruleA),(n.b,E.pricingRepresentation,n.ruleB),
                  (n.ruleA,E.symbolScope,n.modelA),(n.a,E.mechanismAssumption,n.role),
                  (n.role,E.roleContext,n.modelA),(n.role,E.roleContent,n.premise),
                  (n.role,E.scientificRole,E.AssumptionRole),(n.a,E.pricingResult,n.result),
                  (n.result,E.resultSpecification,n.modelA),(n.result,E.resultContent,n.conclusion),
                  (n.a,E.pricingAssessment,n.support),(n.a,E.pricingAssessment,n.challenge),
                  (n.support,E.assessmentTarget,n.conclusion),(n.challenge,E.assessmentTarget,n.conclusion),
                  (n.support,E.assessmentConclusion,E.Supports),(n.challenge,E.assessmentConclusion,E.Challenges),
                  (n.a,E.competingMechanism,n.b)]: l(a,p,b)
    # Contradictory reports, not contradictory axioms about reality.
    for report,provenance,source,stance in [(n.reportA,n.provenanceA,n.sourceA,E.Affirmed),
                                            (n.reportB,n.provenanceB,n.sourceB,E.Denied)]:
        t(report,E.AssertionRecord);t(provenance,E.ProvenanceRecord);t(source,E.SourceVersion)
        l(report,E.assertsContent,n.conclusion);l(report,E.stance,stance)
        l(report,E.hasProvenance,provenance);l(provenance,E.sourceVersion,source)
    # One shared evidence source; neither independent confirmation nor truth is asserted.
    t(n.evidence,E.EvidenceItem);l(n.evidence,E.evidenceSource,n.sourceA)
    l(n.support,E.hasEvidence,n.evidence);l(n.challenge,E.hasEvidence,n.evidence)
    if topic=='market':
        t(n.market,E.Market);t(n.candidate,E.ModelEquilibriumSolution)
        l(n.a,E.pricingMarket,n.market);l(n.b,E.pricingMarket,n.market)
        l(n.a,E.pricingEquilibriumCandidate,n.candidate);l(n.candidate,E.equilibriumSpecification,n.modelA)
        l(n.premise,RDFS.label,Literal('No arbitrage within the specified admissible strategies'))
    else:
        # Non-market resource allocation: a hypothetical shadow price, no exchange or equilibrium required.
        l(n.premise,RDFS.label,Literal('Capacity constraint for a computational resource allocation'))
        t(n.NovelAllocationPricing,OWL.Class);l(n.NovelAllocationPricing,RDFS.subClassOf,E.PricingMechanismRecord)
        t(n.b,n.NovelAllocationPricing)
    return g,n


@pytest.mark.parametrize('topic',['market','computational-allocation'])
def test_kg_scoped_claims_and_competing_assessments(topic):
    g,n=fixture(topic); before=set(g)
    rows=g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?model ?premise ?conclusion ?stance ?source WHERE {
          ?account e:mechanismSpecification ?model ; e:mechanismAssumption ?role ; e:pricingResult ?result .
          ?role e:roleContext ?model ; e:roleContent ?premise .
          ?result e:resultSpecification ?model ; e:resultContent ?conclusion .
          ?report e:assertsContent ?conclusion ; e:stance ?stance ; e:hasProvenance/e:sourceVersion ?source .
        }''')
    assert set(map(tuple,rows))=={(n.modelA,n.premise,n.conclusion,E.Affirmed,n.sourceA),
                                (n.modelA,n.premise,n.conclusion,E.Denied,n.sourceB)}
    assert set(g.objects(n.a,E.pricingAssessment))=={n.support,n.challenge}
    assert set(g.objects(n.support,E.hasEvidence))==set(g.objects(n.challenge,E.hasEvidence))=={n.evidence}
    assert set(g.objects(n.a,E.competingMechanism))=={n.b}
    assert not list(g.objects(n.b,E.mechanismAssumption))
    for p in (E.marketNoArbitrageAssessment,E.marketClearingAssessment,E.marketEfficiencyAssessment,OWL.sameAs):
        assert not list(g.triples((None,p,None)))
    assert not list(g.subjects(RDF.type,E.MarketTransaction))
    if topic!='market': assert not list(g.subjects(RDF.type,E.Market))
    assert set(g)==before  # Explicit retrieval, not formal non-entailment.


def test_incomplete_account_can_be_extended():
    g,n=fixture('computational-allocation')
    assert set(g.predicate_objects(n.incomplete))=={(RDF.type,E.PricingMechanismRecord)}
    g.add((n.incomplete,E.pricingRepresentation,n.ruleB))
    assert set(g.objects(n.incomplete,E.pricingRepresentation))=={n.ruleB}
    assert not list(g.objects(n.incomplete,E.pricingMarket))


def shape_case(case):
    if case=='incomplete':
        g=Graph();g.add((E['test-ap4-incomplete'],RDF.type,E.PricingMechanismRecord));return g
    g,n=fixture('computational-allocation' if case=='computational-allocation' else 'market')
    if case=='wrong-market': g.add((n.a,E.pricingMarket,n.result))
    if case=='literal-representation': g.add((n.a,E.pricingRepresentation,Literal('formula')))
    if case=='wrong-result': g.add((n.a,E.pricingResult,n.conclusion))
    if case=='wrong-assessment': g.add((n.a,E.pricingAssessment,n.modelA))
    if case=='wrong-candidate': g.add((n.a,E.pricingEquilibriumCandidate,n.market))
    if case=='actual-occurrence': g.add((n.a,RDF.type,E.Occurrence))
    return g


@pytest.mark.parametrize('case,expected',[
    ('market',True),('computational-allocation',True),('incomplete',True),
    ('wrong-market',False),('literal-representation',False),('wrong-result',False),
    ('wrong-assessment',False),('wrong-candidate',False),('actual-occurrence',False),
])
def test_pyshacl(case,expected):
    from pyshacl import validate
    _,schema=selected_schema(IRI)
    conforms,_,report=validate(shape_case(case),shacl_graph=parse(SHAPES),ont_graph=schema,inference='none')
    assert conforms is expected, report
