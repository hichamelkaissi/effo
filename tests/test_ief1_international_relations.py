"""IEF1 schema and conditional competency regression; authored test fixtures only."""
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF,RDFS,OWL
from scripts.ief1_competency import E,H,SH,TBOX,SHAPES,DATA,ROOT,assess,closure,review_warnings

SCHEMA=Graph().parse(ROOT/TBOX,format='turtle')
SHAPE_GRAPH=Graph().parse(ROOT/SHAPES,format='turtle')
EXAMPLE=Graph().parse(ROOT/DATA,format='turtle')


def test_unique_ontology_identity_and_import_contract():
    ont=set(SCHEMA.subjects(RDF.type,OWL.Ontology))
    assert len(ont)==1
    onto=next(iter(ont))
    assert str(onto).endswith('/domains/international-economics-finance/international-relations-foundations')
    assert list(SCHEMA.objects(onto,OWL.imports))==[E['ontology/context']]
    assert len(list(SCHEMA.objects(onto,OWL.versionIRI)))==1


def test_all_new_declarations_are_labelled_explained():
    for kind in (OWL.Class, OWL.ObjectProperty):
        terms=set(SCHEMA.subjects(RDF.type,kind))
        assert terms
        for term in terms:
            assert str(term).startswith(str(E))
            assert list(SCHEMA.objects(term,RDFS.label)),term
            assert list(SCHEMA.objects(term,RDFS.comment)),term


def test_no_unguarded_equivalence_identity_or_global_chains():
    for p in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.inverseOf):
        assert not list(SCHEMA.triples((None,p,None)))


def test_no_named_individuals_or_real_world_claims_in_tbox():
    assert not list(SCHEMA.triples((None,RDF.type,OWL.NamedIndividual)))
    assert not list(SCHEMA.triples((None,RDF.type,E.SourceVersion)))
    assert not list(SCHEMA.triples((None,RDF.type,E.ScientificResult)))


def test_trade_classification_entails_external_description():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.trade,RDF.type,E.ExternalFlowDescription) in g
    assert (H.trade,RDF.type,E.InformationContent) in g


def test_financial_flow_inferred_without_claiming_payment_occurrence():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.unreviewed,RDF.type,E.ExternalFlowDescription) in g
    assert (H.unreviewed,RDF.type,E.PaymentActivity) not in g


def test_origin_destination_have_generic_superproperties():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.trade,E.iefFlowParticipant,H.producer) in g
    assert (H.trade,E.iefFlowParticipant,H.consumer) in g
    assert (H.trade,E.iefAreaInScope,H.zoneA) in g
    assert (H.trade,E.iefAreaInScope,H.zoneB) in g


def test_broad_structural_reuse_with_nonfinancial_case():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.healthcare,E.iefFlowParticipant,H.facility) in g
    assert (H.healthcare,RDF.type,E.ExternalFlowDescription) in g
    assert (H.healthcare,RDF.type,E.InternationalTradeFlowDescription) not in g


def test_cross_area_not_entailed_by_two_identifiers():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.unreviewed,RDF.type,E.CrossAreaClassificationRecord) not in g
    assert (H.zoneA,OWL.differentFrom,H.zoneB) not in g
    assert (H.zoneA,OWL.sameAs,H.zoneB) not in g


def test_conditional_propositions_are_not_adopted():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.mechanism,E.iefRelatedProposition,H.premise) in g
    assert (H.mechanism,E.iefRelatedProposition,H.conditionalResult) in g
    assert (H.mechanism,E.applicationPremise,H.premise) not in g
    assert (H.mechanism,RDF.type,E.ScientificResult) not in g


def test_accounting_basis_is_explicit_not_universal_identity():
    assert (H.account,E.iefAccountingBasis,H.convention) in EXAMPLE
    assert not list(SCHEMA.triples((None,RDF.type,OWL.AllDifferent)))
    assert not list(SCHEMA.triples((None,OWL.hasKey,None)))


def test_soft_shacl_review_reuses_defined_classes():
    shapes=set(SHAPE_GRAPH.subjects(RDF.type,SH.NodeShape))
    assert len(shapes)==3
    for shape in shapes:
        assert SHAPE_GRAPH.value(shape,SH.severity)==SH.Warning
        assert SHAPE_GRAPH.value(shape,SH.targetClass) in set(SCHEMA.subjects(RDF.type,OWL.Class))
    assert review_warnings(SHAPE_GRAPH,EXAMPLE)==[]


def test_incomplete_review_flagged_but_does_not_change_data():
    fresh=Graph()
    fresh.add((H.missing,RDF.type,E.CrossAreaClassificationRecord))
    snapshot=set(fresh)
    ws=review_warnings(SHAPE_GRAPH,fresh)
    assert len(ws)==2
    assert set(fresh)==snapshot


def test_assessment_passes_positive_and_forbidden_contract():
    result=assess(ROOT)
    assert result['status']=='passed'
    assert result['positive_checks']==10
    assert result['forbidden_checks']==7
    assert result['owl_2_dl_independent_reasoner']=='not_assessed'


def test_reversed_relation_does_not_appear():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.producer,E.iefFlowOrigin,H.trade) not in g
    assert (H.consumer,E.iefFlowDestination,H.trade) not in g


def test_no_universal_trade_direction_or_parity_law():
    g=closure(SCHEMA,EXAMPLE)
    assert (H.position,RDF.type,E.InternationalTradeFlowDescription) not in g
    assert (H.mechanism,RDF.type,E.InternationalFinancialFlowDescription) not in g
    assert (H.trade,RDF.type,E.EconomicActivity) not in g


def test_g5_proposes_structure_for_unfamiliar_financial_and_nonfinancial_cases():
    from scripts.g5_structural_generalisation import evaluate
    p=ROOT/'tests/fixtures/international-economics-finance/ief1_structural_bridge.ttl'
    g=Graph().parse(p,format='turtle')
    before=set(g)
    result=evaluate(g)
    assert result['status']=='finite_structural_evaluation'
    assert len(result['candidate_conclusions'])==2
    assert result['conditional_results']==[]
    assert result['derived_world_facts'] is False
    got={(r['subject']['iri'],r['object']['iri']) for r in result['candidate_conclusions']}
    assert got=={(str(H.producer),str(H.consumer)),(str(H.facility),str(H.regionalSupplyHub))}
    assert set(g)==before


def test_g5_ablated_premise_blocks_one_candidate_without_inventing_it():
    from scripts.g5_structural_generalisation import evaluate, G5
    p=ROOT/'tests/fixtures/international-economics-finance/ief1_structural_bridge.ttl'
    g=Graph().parse(p,format='turtle')
    g.remove((H.fact4,G5.factApplication,H.app))
    result=evaluate(g)
    assert len(result['candidate_conclusions'])==1
    assert result['candidate_conclusions'][0]['subject']['iri']==str(H.producer)
