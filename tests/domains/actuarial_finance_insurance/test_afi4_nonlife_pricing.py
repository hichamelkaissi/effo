"""AFI4 vocabulary, structural competence, open-world and regression tests."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
IRI=URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-nonlife-pricing')
TTL=ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-nonlife-pricing.ttl'
REG=ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json'
SH=ROOT/'constraints/domains/actuarial-finance-insurance/afi4-nonlife-pricing.shacl.ttl'

def graph():return Graph().parse(TTL, format='turtle')
def ancestors(g,subject):
    seen=set(); todo=[subject]
    while todo:
        node=todo.pop()
        if node in seen:continue
        seen.add(node);todo.extend(g.objects(node,RDFS.subClassOf))
    return seen

def test_afi4_metadata_and_import_closure_contract():
    g=graph()
    assert (IRI,RDF.type,OWL.Ontology) in g
    assert (IRI,OWL.versionIRI,migrated_version(ROOT, str(IRI)+'/0.1.0-alpha.1')) in g
    assert set(g.objects(IRI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/actuarial-finance-insurance-loss-models')}
    assert (ROOT/'ontology/domains/actuarial-finance-insurance/actuarial-finance-insurance-loss-models.ttl').exists()

def test_afi4_registry_phase_exact_and_cumulative():
    g=graph(); reg=json.loads(REG.read_text()); p=reg['phase_history']['AFI4']
    for typ,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
        actual=sorted(str(s)[len(str(E)):] for s in g.subjects(RDF.type,typ) if str(s).startswith(str(E)))
        assert actual==p[key]
        for prev in ('AFI1','AFI2','AFI3'):assert not set(p[key]).intersection(reg['phase_history'][prev][key])
    assert set(reg['new_classes'])==set().union(*(set(v['classes']) for v in reg['phase_history'].values()))
    assert set(reg['new_object_properties'])==set().union(*(set(v['object_properties']) for v in reg['phase_history'].values()))
    assert reg['ontology_iris']['AFI4']==str(IRI)

def test_afi4_all_vocabulary_annotated_and_typed():
    g=graph(); p=json.loads(REG.read_text())['phase_history']['AFI4']
    for name in p['classes']:
        x=E[name]; assert (x,RDF.type,OWL.Class) in g
        assert list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment))
        parents = set(g.objects(x,RDFS.subClassOf))
        if x == E.PricingRegulatoryApplicabilityAssessment:
            assert parents == {E.EvidenceAssessment, E.RegulatoryApplicabilityAssessment}
        else:
            assert len(parents) == 1
    for name in p['object_properties']:
        x=E[name]; assert (x,RDF.type,OWL.ObjectProperty) in g
        assert len(list(g.objects(x,RDFS.domain)))==1 and len(list(g.objects(x,RDFS.range)))==1
        assert list(g.objects(x,RDFS.comment)) and list(g.objects(x,RDFS.label))

def test_afi4_expected_subsumptions():
    g=graph()
    assert E.ActuarialModelAccount in ancestors(g,E.ExperienceRatingAccount)
    assert E.NonLifePricingModelAccount in ancestors(g,E.ExperienceRatingAccount)
    assert E.EvidenceAssessment in ancestors(g,E.PricingFairnessAssessment)
    assert E.ActuarialValuationAssessment in ancestors(g,E.TechnicalPremiumEstimate)

def test_afi4_price_vs_offer_vs_payment_semantics():
    g=graph()
    assert (E.TechnicalPremiumEstimate,OWL.disjointWith,E.PaymentActivity) in g
    assert (E.PremiumOfferAccount,OWL.disjointWith,E.PaymentActivity) in g
    assert (E.UnderwritingDecisionAccount,OWL.disjointWith,E.PaymentActivity) in g
    for n in ('TechnicalPremiumEstimate','PremiumOfferAccount','NonLifePricingModelAccount','PricingFairnessAssessment'):
        assert not list(g.objects(E[n],OWL.equivalentClass))

def test_afi4_multiple_candidate_models_and_ratings():
    g=graph(); x=Namespace('urn:synthetic:afi4:')
    for m in (x.novelMechanism,x.historicalModel):g.add((m,RDF.type,E.NonLifePricingModelAccount));g.add((x.comparison,E.pricingMechanismComparisonAccountCandidate,m))
    g.add((x.comparison,RDF.type,E.PricingMechanismComparisonAccount))
    assert len(set(g.objects(x.comparison,E.pricingMechanismComparisonAccountCandidate)))==2
    assert not (x.novelMechanism,RDF.type,E.PaymentActivity) in g

def test_afi4_credibility_not_a_fixed_estimator_or_functional_weight():
    g=graph()
    assert (E.credibilityMethodSpecificationInput,RDFS.range,E.InformationContent) in g
    assert (E.credibilityMethodSpecificationInput,RDF.type,OWL.FunctionalProperty) not in g
    assert not list(g.triples((None,OWL.hasKey,None)))
    assert not list(g.triples((None,OWL.allValuesFrom,None)))

def test_afi4_underwriting_no_automatic_acceptance():
    g=graph()
    assert (E.underwritingDecisionAccountProposition,RDFS.range,E.Proposition) in g
    assert (E.underwritingDecisionAccountEvidence,RDFS.range,E.EvidenceItem) in g
    assert not list(g.triples((E.UnderwritingDecisionAccount,OWL.equivalentClass,None)))

def test_afi4_regulatory_applicability_distinct_from_compliance():
    g=graph()
    rights = Graph().parse(ROOT / 'ontology/core/rights-obligations.ttl')
    assert (E.regulatoryAssessmentContext,RDFS.range,E.Context) in rights
    assert (E.regulatoryAssessmentClaim,RDFS.range,E.Proposition) in rights
    assert (E.regulatoryAssessmentSourceVersion,RDFS.domain,E.RegulatoryApplicabilityAssessment) in rights
    assert (E.regulatoryAssessmentSourceVersion,RDFS.range,E.SourceVersion) in rights
    assert not list(g.triples((None,OWL.propertyChainAxiom,None)))

def test_afi4_advisory_shacl_nonmandatory():
    g=Graph().parse(SH,format='turtle'); sh=Namespace('http://www.w3.org/ns/shacl#')
    for shape in ['AFI4PricingModelShape','AFI4CredibilityShape','AFI4RegulatoryApplicabilityShape']:
        assert (E[shape],RDF.type,sh.NodeShape) in g
    assert not list(g.triples((None,sh.closed,None)))
    assert not list(g.triples((None,sh.minCount,None)))

def test_afi4_roundtrip_and_no_old_class_redeclaration():
    g=graph(); h=Graph().parse(data=g.serialize(format='turtle'),format='turtle')
    assert len(g)==len(h)
    for x in [E.ActuarialLossModelAccount,E.ActuarialModelAccount,E.PaymentActivity,E.PricingExperienceAccount if False else E.InsuranceExperienceAccount]:
        assert (x,RDF.type,OWL.Class) not in g

def test_afi4_no_closed_world_implicit_truth_or_universal_distribution():
    g=graph()
    for n in ['PricingFairnessAssessment','InsuranceRiskClassificationAccount','CredibilityAssessment']:
        assert not list(g.triples((E[n],OWL.equivalentClass,None)))
    assert not list(g.triples((None,RDF.type,OWL.FunctionalProperty)))
