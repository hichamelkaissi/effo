"""Validate the case and two one-triple ablations with pySHACL."""
from pathlib import Path
from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, SH

base = Path(__file__).resolve().parent
shapes = Graph().parse(base / 'case-shapes.ttl', format='turtle')
case = Graph().parse(base / 'case.ttl', format='turtle')
e = Namespace('https://w3id.org/effo/')
x = Namespace('urn:effo-paper:markups:')
g = Namespace('urn:effo:gate:')

passed, report, text = validate(case, shacl_graph=shapes, inference='none', advanced=True)
assert passed, text
print('Published graph conforms to the markup passage, assertion, and interpretation shapes.')
for node, path in [(x.qFig1, e.sourceLocator), (x.iLevelB, g.dataset)]:
    ablated = Graph()
    ablated += case
    item, = case.triples((node, path, None))
    ablated.remove(item)
    passed, report, text = validate(ablated, shacl_graph=shapes, inference='none', advanced=True)
    assert not passed, text
    assert any((entry, SH.focusNode, node) in report and (entry, SH.resultPath, path) in report
               for entry in report.subjects(RDF.type, SH.ValidationResult)), text
    print('Removing', path, 'produces the expected violation at', node)
