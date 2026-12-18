"""Focus selection for the secondary bounded checks alongside real SHACL."""

from rdflib import RDF, SH


def focus_nodes(data, shapes, shape):
    nodes = {node for cls in shapes.objects(shape, SH.targetClass)
             for node in data.subjects(RDF.type, cls)}
    for target in shapes.objects(shape, SH.target):
        query = shapes.value(target, SH.select, any=False)
        if query is not None:
            nodes.update(row.this for row in data.query(str(query)))
    return sorted(nodes, key=str)
