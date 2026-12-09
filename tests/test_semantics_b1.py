from scripts.release_inventory import foundation_paths
"""B1 acceptance probes: explicit records, independent identities and retrieval.

Formal entailment/non-entailment probes are executed separately by HermiT.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, Literal, BNode, RDF, RDFS, OWL, XSD
from rdflib.namespace import SH
from scripts.validate_roles import E, validate, contextual_participants, FIELDS
from scripts.validate_expressions import Invalid, parse, iri, validate as expressions
from scripts.validate_provenance import validate as provenance

ROOT = Path(__file__).resolve().parents[1]
B = Namespace(str(E) + 'fixture/b1/')
F = Namespace(str(E) + 'fixture/')
EXPECTED = frozenset({(B.rL,B.A,B.Lender), (B.rB,B.B,B.Borrower),
                      (B.rG,B.C,B.Guarantor), (B.rO,B.obligation,B.Obligation),
                      (B.rC,B.GBP,B.Currency)})


def graph():
    return parse(ROOT/'tests/fixtures/foundation_b1.ttl')


def schema():
    g = Graph()
    for p in foundation_paths(ROOT):
        g += parse(p)
    return g


def test_b1_multiparty_retrieval():
    g = graph(); before = set(g)
    assert contextual_participants(g,B.loan) == EXPECTED
    rows = set(map(tuple,g.query('''PREFIX e: <https://w3id.org/effo/>
        PREFIX b: <https://w3id.org/effo/fixture/b1/>
        SELECT ?assignment ?bearer ?role WHERE {
          ?assignment a e:RoleAssignment ; e:assignmentContext b:loan ;
            e:roleBearer ?bearer ; e:roleType ?role .
        }''')))
    assert rows == EXPECTED
    assert contextual_participants(g,B.unrecorded) == frozenset()
    assert set(g) == before


def test_b1_claim_and_roles_independent():
    g = graph(); before = set(g)
    validate(g)
    expressions(parse(ROOT/'tests/fixtures/predicate_registry.ttl'),g,schema())
    provenance(g)
    assert set(g) == before
    assert set(g.subjects(E.assertsContent,B.p)) == {B.claim1,B.claim2}
    assert set(g.objects(B.atom,E.subjectResource)) == {B.loan}
    assert len({B.loan,B.p,B.atom,B.claim1,B.claim2,B.act,B.carrier1,B.carrier2,B.A,B.rL,B.Lender}) == 11
    assert not list(g.triples((None,OWL.sameAs,None)))  # asserted graph only
    assert (B.loan,F.hasRating,F.AAA) not in g
    g.set((B.claim1,E.stance,E.Denied))
    assert contextual_participants(g,B.loan) == EXPECTED
    assert not contextual_participants(g,B.p)


def test_b1_content_carrier_act():
    g = graph()
    rows = set(map(tuple,g.query('''PREFIX e: <https://w3id.org/effo/>
        PREFIX b: <https://w3id.org/effo/fixture/b1/>
        SELECT ?claim ?carrier ?act WHERE {
          ?claim a e:AssertionRecord ; e:assertsContent b:p ; e:hasProvenance ?prov .
          ?prov e:sourceVersion ?carrier .
          OPTIONAL { ?prov e:originalAct ?act }
        }''')))
    assert rows == {(B.claim1,B.carrier1,B.act),(B.claim2,B.carrier2,None)}
    assert set(g.subjects(E.sourceWork,B.work)) == {B.carrier1,B.carrier2}
    assert set(g.objects(B.act,RDF.type)) == {E.AssertionAct}
    assert set(g.objects(B.claim1,RDF.type)) == {E.AssertionRecord}
    assert set(g.objects(B.A,RDF.type)) == {E.PersistentEntity}
    assert set(g.objects(B.rL,RDF.type)) == {E.RoleAssignment}


def test_b1_shared_labels_distinct_identifiers():
    g = graph()
    assert g.value(B.A,RDFS.label) == g.value(B.B,RDFS.label)
    assert g.value(B.A,B.verifiedIdentifier) != g.value(B.B,B.verifiedIdentifier)
    assert (B.A,OWL.differentFrom,B.B) in g  # explicitly supplied synthetic evidence
    assert (B.A,OWL.sameAs,B.B) not in g
    assert (B.A,OWL.differentFrom,B.C) not in g  # not a logical claim


def test_b1_missing_zero_false_na():
    g = graph()
    rows = set(map(tuple,g.query('''
        PREFIX e: <https://w3id.org/effo/>
        PREFIX b: <https://w3id.org/effo/fixture/b1/>
        SELECT ?resource ?value ?flag ?qualification WHERE {
          ?resource a e:Entity .
          FILTER (?resource IN (b:missing,b:zero,b:falseRecord,b:na))
          OPTIONAL { ?resource b:reportedValue ?value }
          OPTIONAL { ?resource b:reportedFlag ?flag }
          OPTIONAL { ?resource b:applicability/e:qualificationState ?qualification }
        }''')))
    assert rows == {(B.missing,None,None,None), (B.zero,Literal(0),None,None),
                    (B.falseRecord,None,Literal(False),None), (B.na,None,None,E.NotApplicable)}


def test_b1_category_and_property_signature():
    g = schema()
    for child,parent in [(E.Event,E.Occurrence),(E.Process,E.Occurrence),
                         (E.AssertionAct,E.Occurrence),(E.Proposition,E.InformationContent),
                         (E.AssertionRecord,E.InformationContent),(E.SourceVersion,E.InformationArtefact),
                         (E.ModelSpecification,E.InformationContent)]:
        assert (child,parent) in {(child,p) for p in g.transitive_objects(child,RDFS.subClassOf)}
    assert {frozenset((s,o)) for s,o in g.subject_objects(OWL.disjointWith)} == {
        frozenset((E.PersistentEntity,E.Occurrence)),frozenset((E.ScientificModel,E.ModelSpecification))}
    for prop,target in zip(FIELDS,(E.Entity,E.RoleType,E.Entity)):
        assert set(g.objects(prop,RDFS.domain)) == {E.RoleAssignment}
        assert set(g.objects(prop,RDFS.range)) == {target}
        assert not list(g.objects(prop,OWL.inverseOf))
        assert not list(g.subjects(OWL.inverseOf,prop))
        for characteristic in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.SymmetricProperty,OWL.TransitiveProperty):
            assert (prop,RDF.type,characteristic) not in g


def test_b1_registry_text_matches_ontology():
    g = schema(); rows = json.loads((ROOT/'registry/terms.json').read_text())
    assert len(rows) == len({row['iri'] for row in rows})
    for row in rows:
        node = URIRef(row['iri']); assert iri(node)
        assert str(node).startswith(str(E))
        for key,predicate in [('label',RDFS.label),('definition',RDFS.comment)]:
            assert row[key].strip()
            assert row[key] in {str(value) for value in g.objects(node,predicate)}


def test_b1_duplicate_role_records_retained():
    g = graph()
    for p,o in list(g.predicate_objects(B.rL)):
        g.add((B.otherAssignment,p,o))
    assert contextual_participants(g,B.loan) == EXPECTED | {(B.otherAssignment,B.A,B.Lender)}


def test_b1_role_context_isolation():
    g = graph()
    for p,o in list(g.predicate_objects(B.rL)):
        g.add((B.otherAssignment,p,o))
    g.set((B.otherAssignment,E.assignmentContext,B.otherLoan))
    g.set((B.otherAssignment,E.roleType,B.Borrower))
    assert contextual_participants(g,B.loan) == EXPECTED
    assert contextual_participants(g,B.otherLoan) == {(B.otherAssignment,B.A,B.Borrower)}


@pytest.mark.parametrize('field', FIELDS, ids=['bearer','role','context'])
@pytest.mark.parametrize('operation',['missing','multiple','literal','blank','self'])
def test_b1_malformed_role_fields(field,operation):
    g = graph()
    if operation == 'missing': g.remove((B.rL,field,None))
    elif operation == 'multiple': g.add((B.rL,field,B.extra))
    else: g.set((B.rL,field,{'literal':Literal('x'),'blank':BNode(),'self':B.rL}[operation]))
    if operation == "self" and field == E.roleType:
        g.add((B.rL,RDF.type,E.RoleType))  # type alone cannot legitimate self-reference
    before = set(g)
    with pytest.raises(Invalid): validate(g)
    assert set(g) == before


def test_b1_untyped_assignment_discovered():
    g = graph(); g.remove((B.rL,RDF.type,E.RoleAssignment))
    with pytest.raises(Invalid,match='RoleAssignment'): validate(g)


def test_b1_untyped_role_rejected():
    g = graph(); g.remove((B.Lender,RDF.type,E.RoleType))
    with pytest.raises(Invalid,match='RoleType'): validate(g)


def test_b1_relative_identifier_rejected():
    g = graph(); g.set((B.rL,E.roleBearer,URIRef('relative')))
    with pytest.raises(Invalid,match='absolute'): validate(g)


@pytest.mark.parametrize('case,path,component',[
    ('missing',E.roleBearer,SH.MinCountConstraintComponent),
    ('multiple',E.assignmentContext,SH.MaxCountConstraintComponent),
    ('literal',E.roleBearer,SH.NodeKindConstraintComponent),
    ('untyped',RDF.type,SH.HasValueConstraintComponent),
    ('untyped_role',E.roleType,SH.NodeConstraintComponent),
    ('positive',None,None),
])
def test_b1_role_shapes(case,path,component):
    pyshacl = pytest.importorskip('pyshacl'); g = graph()
    if case == 'missing': g.remove((B.rL,E.roleBearer,None))
    if case == 'multiple': g.add((B.rL,E.assignmentContext,B.extra))
    if case == 'literal': g.set((B.rL,E.roleBearer,Literal('x')))
    if case == 'untyped': g.remove((B.rL,RDF.type,E.RoleAssignment))
    if case == 'untyped_role': g.remove((B.Lender,RDF.type,E.RoleType))
    conforms,report,_ = pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/roles.ttl'),inference='none')
    assert conforms == (case == 'positive')
    if not conforms:
        assert any((n,SH.resultPath,path) in report and (n,SH.sourceConstraintComponent,component) in report
                   for n in report.subjects(SH.focusNode,B.rL))
