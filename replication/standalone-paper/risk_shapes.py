"""Check source, scope, role, measure and dataset constraints for the systemic-risk case."""
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, SH


def main():
    directory = Path(__file__).resolve().parent
    shapes = Graph().parse(directory / "risk-shapes.ttl", format="turtle")
    data = Graph().parse(directory / "risk_case.ttl", format="turtle")
    e = Namespace("https://w3id.org/effo/")
    x = Namespace("urn:effo-paper:risk:")
    g = Namespace("urn:effo:gate:")

    conforms, _, text = validate(data, shacl_graph=shapes, inference="none", advanced=True)
    assert conforms, text
    print("Systemic-risk graph conforms to the passage, scope, role, cash-leg and dataset shapes.")

    passage = data.value(x.gBounds, e.hasProvenance, any=False)
    locator = data.value(passage, e.sourceLocator, any=False)
    controls = [
        ("Remove the graphon result's passage locator", passage, e.sourceLocator, locator, None),
        ("Reverse the supplier's role", x.supplierCreditorAssignment, e.roleType, x.Creditor, x.Debtor),
        ("Reverse the bank's cash leg", x.bankReading, x.cashLeg, x.outgoingExistingPayment, x.incomingSalePayment),
        ("Remove the JFE panel dataset", x.supplierReading, g.dataset, x.capitalIQPanel, None),
    ]
    for caption, subject, path, original, replacement in controls:
        assert original is not None and (subject, path, original) in data
        control = Graph()
        control += data
        control.remove((subject, path, original))
        if replacement is not None:
            control.add((subject, path, replacement))
        conforms, report, text = validate(control, shacl_graph=shapes, inference="none", advanced=True)
        assert not conforms, text
        violations = report.subjects(RDF.type, SH.ValidationResult)
        assert any((entry, SH.focusNode, subject) in report and (entry, SH.resultPath, path) in report
                   for entry in violations), text
        print(f"{caption}: violation at {subject}, path {path}.")


if __name__ == "__main__":
    main()
