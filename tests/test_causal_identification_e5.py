from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
M=ROOT/'ontology/domains/statistics/causal-identification.ttl'
S=ROOT/'constraints/domains/statistics/causal-identification-structural.ttl'
IRI=E['ontology/domains/causal-identification']
def test_vocabulary():
 g=Graph().parse(M);assert set(g.objects(IRI,OWL.imports))=={E['ontology/effo']}
 assert set(g.subjects(RDF.type,OWL.Class))=={E.CausalIdentificationArgument}
 assert len(set(g.subjects(RDF.type,OWL.ObjectProperty)))==8
 assert not list(g.subjects(RDF.type,OWL.NamedIndividual))
 assert (E.CausalIdentificationArgument,OWL.disjointWith,E.Occurrence) in g
 for pred in (OWL.sameAs,OWL.propertyChainAxiom,OWL.equivalentClass,OWL.hasKey):assert not list(g.triples((None,pred,None)))
 for pred in (SH.minCount,SH.maxCount,SH.closed,SH['in']):assert not list(Graph().parse(S).triples((None,pred,None)))
def fixture(topic):
 n=Namespace('urn:e5:'+topic+':');g=Graph()
 for x,c in [('a','CausalIdentificationArgument'),('b','CausalIdentificationArgument'),('target','CausalQuery'),('method','AssessmentMethod'),('assumption','Proposition'),('claim','AssertionRecord')]:g.add((n[x],RDF.type,E[c]))
 # SHACL class checks follow explicit rdfs:subClassOf links even with inference='none'.
 # Include only the relevant schema axiom, not an inferred or asserted target type.
 g.add((E.CausalQuery,RDFS.subClassOf,E.InformationContent))
 for x in ('a','b'):
  for prop,y in [('identificationTarget','target'),('identificationMethod','method'),('identificationAssumption','assumption'),('identificationConclusion','claim')]:g.add((n[x],E[prop],n[y]))
 return g,n
@pytest.mark.parametrize('topic',['credit-policy','material-fatigue','unseen-design'])
def test_reusable_pattern(topic):
 g,n=fixture(topic);assert set(g.subjects(E.identificationTarget,n.target))=={n.a,n.b}
 assert (n.a,RDF.type,E.Occurrence) not in g
 assert (n.assumption,RDF.type,E.CausalEdge) not in g
def test_fixture_uses_foundation_subclass():
 schema=Graph().parse(ROOT/'ontology/foundations/context.ttl',format='turtle')
 axiom=(E.CausalQuery,RDFS.subClassOf,E.InformationContent)
 assert axiom in schema
 g,n=fixture('subclass')
 assert axiom in g
 assert (n.target,RDF.type,E.InformationContent) not in g
 assert E.InformationContent in set(g.objects(n.target,RDF.type / (RDFS.subClassOf * '*')))
@pytest.mark.parametrize('case',['complete','partial','wrong','occurrence','wrong-target','literal-target'])
def test_pyshacl(case):
 from pyshacl import validate
 g,n=fixture('validation')
 if case=='partial':g=Graph();g.add((n.a,RDF.type,E.CausalIdentificationArgument))
 if case=='wrong':g.set((n.a,E.identificationAssumption,Literal('not a proposition')))
 if case=='occurrence':g.add((n.a,RDF.type,E.Occurrence))
 if case=='wrong-target':
  g.add((n.unrelated,RDF.type,E.Occurrence));g.set((n.a,E.identificationTarget,n.unrelated))
 if case=='literal-target':g.set((n.a,E.identificationTarget,Literal('not a target resource')))
 ok,_,report=validate(g,shacl_graph=Graph().parse(S),inference='none');assert bool(ok)==(case in ('complete','partial')),str(report)
def test_planner_preserves_cases():
 from scripts.plan_modular_competencies import E5_CASES as CASES,E4_CASES,STAT_IDENTIFICATION
 assert len(CASES)==22 and len(E4_CASES)==19
 for a,b in zip(E4_CASES,CASES):
  assert (a.name,a.roots,a.links)==(b.name,b.roots,b.links)
  assert set(b.excluded)==set(a.excluded)|{STAT_IDENTIFICATION}
