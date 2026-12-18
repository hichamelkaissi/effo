"""AFI2 tests for standalone Turtle syntax, semantic safeguards and cross-module reuse.
Requires AFI1 previously unpacked at repository root. Full OWL 2 DL/HermiT CI is separate.
"""
import json
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
import pytest
E=Namespace('https://w3id.org/effo/')
ROOT=Path(__file__).resolve().parents[3]
F=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-loss-models.ttl'
AFI1=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-foundations.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SHAPE=ROOT/'constraints/domains/actuarial-finance-insurance/afi2-loss-models.shacl.ttl'
IRI=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-loss-models')

def graph():
    return Graph().parse(F,format='turtle')

def taxonomy(g,child,ancestor):
    seen=set(); stack=[child]
    while stack:
        x=stack.pop()
        if x==ancestor:return True
        if x in seen:continue
        seen.add(x)
        stack.extend(g.objects(x,RDFS.subClassOf))
    return False

def test_metadata_import_and_af1_exists():
    g=graph(); assert AFI1.exists(), 'AFI1 must be uploaded before AFI2'
    assert (IRI,RDF.type,OWL.Ontology) in g
    assert (IRI,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-foundations')) in g
    assert (IRI,OWL.versionIRI,migrated_version(ROOT, str(IRI)+'/0.1.0-alpha.1')) in g

def test_phase_registry_matches_exact_axiom_declarations():
    g=graph(); m=json.loads(REG.read_text()); a=m['phase_history']['AFI2']
    for t,k in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
        got=sorted(str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,t) if str(x).startswith(str(E)))
        assert got==a[k], (k,got,a[k])
    assert len(m['new_classes'])==len(set(m['new_classes']))
    assert len(m['new_object_properties'])==len(set(m['new_object_properties']))
    assert set(a['classes']).isdisjoint(m['phase_history']['AFI1']['classes'])
    assert set(a['object_properties']).isdisjoint(m['phase_history']['AFI1']['object_properties'])

def test_annotations_property_types_and_ranges():
    g=graph(); a=json.loads(REG.read_text())['phase_history']['AFI2']
    for name in a['classes']:
        assert list(g.objects(E[name],RDFS.subClassOf)),name
        assert list(g.objects(E[name],RDFS.comment)),name
    for name in a['object_properties']:
        assert len(list(g.objects(E[name],RDFS.domain)))==1,name
        assert len(list(g.objects(E[name],RDFS.range)))==1,name
        assert list(g.objects(E[name],RDFS.comment)),name

def test_model_subsumption_and_no_distributions_forced():
    g=graph()
    for n in ['ClaimFrequencyModelAccount','ClaimSeverityModelAccount','AggregateLossModelAccount']:
        assert taxonomy(g,E[n],E.ActuarialLossModelAccount)
    assert taxonomy(g,E.ActuarialLossModelAccount,E.ActuarialModelAccount)
    for n in ['ClaimFrequencyModelAccount','ClaimSeverityModelAccount','AggregateLossModelAccount']:
        assert not list(g.triples((E[n],OWL.equivalentClass,None)))

def test_qualified_observations_never_equal_realised_loss():
    g=graph()
    assert taxonomy(g,E.LossObservationAccount,E.InsuranceExperienceAccount)
    assert taxonomy(g,E.LossObservationMechanismSpecification,E.InformationContent)
    assert (E.ActuarialLossModelAccount,OWL.disjointWith,E.FinancialLossEvent) in g
    assert not list(g.triples((E.LossObservationAccount,OWL.equivalentClass,E.FinancialLossEvent)))

def test_aggregate_components_infer_broader_component_relation():
    g=graph()
    for p in [E.aggregateLossModelAccountFrequencyModel,E.aggregateLossModelAccountSeverityModel]:
        assert (p,RDFS.subPropertyOf,E.aggregateLossModelAccountAggregationComponentModel) in g
    assert (E.aggregateLossModelAccountAggregationComponentModel,RDFS.range,E.ActuarialLossModelAccount) in g
    assert not list(g.triples((E.aggregateLossModelAccountDependence,RDF.type,OWL.FunctionalProperty)))
    assert not list(g.triples((E.aggregateLossModelAccountAggregationComponentModel,RDF.type,OWL.FunctionalProperty)))

def test_new_model_rival_and_unseen_mechanism_fixture():
    # A model with a previously unnamed catastrophe mechanism is expressible
    # without adding that mechanism as a subclass or asserting occurrence.
    g=graph(); x=Namespace('urn:afi2:synthetic:')
    g.add((x.novelModel,RDF.type,E.AggregateLossModelAccount))
    g.add((x.novelModel,E.aggregateLossModelAccountDependence,x.newMechanism))
    g.add((x.rivalModel,RDF.type,E.AggregateLossModelAccount))
    g.add((x.comparison,RDF.type,E.LossModelComparisonAccount))
    g.add((x.comparison,E.lossModelComparisonAccountCandidate,x.novelModel))
    g.add((x.comparison,E.lossModelComparisonAccountCandidate,x.rivalModel))
    assert len(list(g.objects(x.comparison,E.lossModelComparisonAccountCandidate)))==2
    assert not list(g.triples((x.newMechanism,RDF.type,E.FinancialLossEvent)))
    assert not list(g.triples((x.novelModel,E.aggregateLossModelAccountFrequencyModel,None)))

def test_advisory_constraints_are_not_closed_world_requirements():
    g=Graph().parse(SHAPE,format='turtle')
    sh=Namespace('http://www.w3.org/ns/shacl#')
    assert (E.AFI2LossModelShape,RDF.type,sh.NodeShape) in g
    assert not list(g.triples((None,sh.minCount,None)))
    assert not list(g.triples((None,sh.closed,None)))

def test_roundtrip_and_no_global_modification():
    g=graph(); h=Graph().parse(data=g.serialize(format='turtle'),format='turtle')
    assert len(h)==len(g)
    assert not list(g.triples((E.FinancialInstrument,RDF.type,OWL.Class)))
    assert not list(g.triples((E.EvidenceAssessment,RDF.type,OWL.Class)))
