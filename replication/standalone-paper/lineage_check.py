"""Follow a fixed-cost revision from its edit record to its two equation trees."""
import gzip
import json
import operator
from pathlib import Path
import sys

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF

root = Path(sys.argv[1]).resolve()
schema = Graph().parse(root / "effo-complete.ttl", format="turtle")
e = Namespace("https://w3id.org/effo/")
x = Namespace("urn:effo-paper:cost:")
g = Graph().parse(data="""
@prefix e: <https://w3id.org/effo/> .
@prefix x: <urn:effo-paper:cost:> .
x:lineage a e:EconomicModelLineage ; e:referencesAccount x:revision ;
    e:referencesModelSpecification x:base, x:extended .
x:base a e:ModelSpecification . x:extended a e:ModelSpecification .
x:revision a e:EconomicModelRevision ; e:economicModelRevisionKind "extension" .
x:edit a e:EconomicEquationChange ; e:economicAssumptionChangeOperation "replace" ;
    e:economicAssumptionChangeRationale "Allow fixed costs at zero output." .
x:before a e:MathematicalExpressionRecord ; e:mathematicalExpressionRecordRole e:ModelEquationRole ;
    e:mathematicalExpressionRecordContext x:base ; e:mathematicalExpressionRecordRoot x:eq1 ;
    e:mathematicalExpressionRecordFreeSymbol x:C,x:v,x:Q .
x:after a e:MathematicalExpressionRecord ; e:mathematicalExpressionRecordRole e:ModelEquationRole ;
    e:mathematicalExpressionRecordContext x:extended ; e:mathematicalExpressionRecordRoot x:eq2 ;
    e:mathematicalExpressionRecordFreeSymbol x:C,x:v,x:Q,x:F .
x:product a e:MathematicalExpression ; e:mathematicalExpressionConstructor e:ApplicationNode ;
    e:mathematicalExpressionOperator e:Multiply ; e:mathematicalExpressionArguments (x:var_v x:var_Q) .
x:sum a e:MathematicalExpression ; e:mathematicalExpressionConstructor e:ApplicationNode ;
    e:mathematicalExpressionOperator e:Add ; e:mathematicalExpressionArguments (x:product x:var_F) .
x:eq1 a e:MathematicalExpression ; e:mathematicalExpressionConstructor e:ApplicationNode ;
    e:mathematicalExpressionOperator e:EqualReal ; e:mathematicalExpressionArguments (x:var_C x:product) .
x:eq2 a e:MathematicalExpression ; e:mathematicalExpressionConstructor e:ApplicationNode ;
    e:mathematicalExpressionOperator e:EqualReal ; e:mathematicalExpressionArguments (x:var_C x:sum) .
x:comparison a e:EconomicModelEquivalenceAssessment ; e:referencesModelSpecification x:base,x:extended ;
    e:economicModelEquivalenceAssessmentScope "Predicted total costs for common v and Q when F=0." ;
    e:economicModelEquivalenceAssessmentStatus "supported" .
""", format="turtle")

for name in ("C", "v", "Q", "F"):
    symbol, node = x[name], x["var_" + name]
    g.add((symbol, RDF.type, e.MathematicalSymbol))
    g.add((symbol, e.mathematicalSymbolSort, e.RealSort))
    g.add((node, RDF.type, e.MathematicalExpression))
    g.add((node, e.mathematicalExpressionConstructor, e.SymbolNode))
    g.add((node, e.mathematicalExpressionSymbol, symbol))

with gzip.open(root / "registry/general-consolidation/workbook-mappings.json.gz") as stream:
    roles = {r["iri"]: URIRef(r["designator"]) for r in json.load(stream)["registry"]["properties"] if r["designator"]}

def record_role(subject, role, obj):
    record, designator = BNode(), roles[str(e[role])]
    g.add((record, RDF.type, e.QualifiedRelationRecord))
    g.add((record, e.qualifiedRelationSubject, subject))
    g.add((record, e.qualifiedRelationDesignator, designator))
    g.add((designator, RDF.type, e.RelationDesignator))
    g.add((record, e.qualifiedRelationObject, obj))

record_role(x.revision, "economicModelRevisionParentModel", x.base)
record_role(x.revision, "economicModelRevisionChildModel", x.extended)
record_role(x.revision, "economicModelRevisionEquationChange", x.edit)
record_role(x.edit, "economicEquationChangeBefore", x.before)
record_role(x.edit, "economicEquationChangeAfter", x.after)

def endpoint(subject, role):
    records = set(g.subjects(e.qualifiedRelationSubject, subject))
    records &= set(g.subjects(e.qualifiedRelationDesignator, roles[str(e[role])]))
    assert len(records) == 1
    return g.value(records.pop(), e.qualifiedRelationObject, any=False)

def arguments(node):
    return tuple(Collection(g, g.value(node, e.mathematicalExpressionArguments, any=False)))

def evaluate(node, values):
    symbol = g.value(node, e.mathematicalExpressionSymbol, any=False)
    if symbol is not None:
        return values[symbol]
    op = g.value(node, e.mathematicalExpressionOperator, any=False)
    return {e.Add: operator.add, e.Multiply: operator.mul}[op](*(evaluate(n, values) for n in arguments(node)))

assert all((p, RDF.type, OWL.ObjectProperty) in schema or (p, RDF.type, OWL.DatatypeProperty) in schema
           for p in set(g.predicates()) if str(p).startswith(e))
assert all((kind, RDF.type, OWL.Class) in schema for kind in set(g.objects(None, RDF.type)) if str(kind).startswith(e))
assert all((term, None, None) in schema for term in (e.Add, e.Multiply, e.EqualReal, e.SymbolNode, e.ApplicationNode, e.RealSort, e.ModelEquationRole))
assert (e.mathematicalExpressionBoundSymbol, RDF.type, OWL.ObjectProperty) in schema
edit = endpoint(x.revision, "economicModelRevisionEquationChange")
before, after = (endpoint(edit, "economicEquationChange" + suffix) for suffix in ("Before", "After"))
expressions = []
for record, role in ((before, "Parent"), (after, "Child")):
    assert g.value(record, e.mathematicalExpressionRecordContext) == endpoint(x.revision, "economicModelRevision" + role + "Model")
    tree = g.value(record, e.mathematicalExpressionRecordRoot, any=False)
    assert g.value(tree, e.mathematicalExpressionOperator) == e.EqualReal
    lhs, rhs = arguments(tree)
    assert g.value(lhs, e.mathematicalExpressionSymbol) == x.C
    expressions.append(rhs)
assert set(g.objects(after, e.mathematicalExpressionRecordFreeSymbol)) - set(g.objects(before, e.mathematicalExpressionRecordFreeSymbol)) == {x.F}
assert arguments(expressions[1]) == (expressions[0], x.var_F)
for fixed_cost, expected in ((0, (6, 6)), (4, (6, 10))):
    values = {x.v: 2, x.Q: 3, x.F: fixed_cost}
    actual = tuple(evaluate(expr, values) for expr in expressions)
    assert actual == expected
    print(f"F={fixed_cost}: base and extended costs = {actual}")
assert g.value(x.comparison, e.economicModelEquivalenceAssessmentStatus) == Literal("supported")
assert "F=0" in str(g.value(x.comparison, e.economicModelEquivalenceAssessmentScope))
assert (x.base, OWL.sameAs, x.extended) not in g
