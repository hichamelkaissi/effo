"""Run EFFO's OWLAPI / HermiT validator on a literature case and the released EFFO ontology."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from rdflib import Graph
from rdflib.namespace import OWL, RDF

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("checkout", type=Path, help="EFFO repository checkout")
parser.add_argument("case", type=Path, nargs="?", default=Path(__file__).with_name("case.ttl"),
                    help="Turtle case graph (defaults to the markup case)")
args = parser.parse_args()
repo = args.checkout.resolve()
case = args.case.resolve()
schema = Graph().parse(repo/"effo-complete.ttl", format="turtle")
graph = schema + Graph().parse(case, format="turtle")
ontology_iri, = graph.subjects(RDF.type, OWL.Ontology)
with TemporaryDirectory(prefix="effo-case-") as folder:
    root = Path(folder)
    (root/"ontology").mkdir()
    # OWLAPI reads all instance triples and schema axioms in the same module.
    graph.serialize(root/"ontology/case.ttl", format="turtle")
    catalogue, plan, report = [root / name for name in ("catalogue.tsv", "plan.tsv", "report.tsv")]
    catalogue.write_text(f"{ontology_iri}\tontology/case.ttl\n")
    plan.write_text(f"{ontology_iri}\t{ontology_iri}\n")
    project = repo / "tools/owl-validation"
    command = ["mvn", "-B", "-ntp", "-C", "-s", str(project/"settings.xml"), "-f", str(project/"pom.xml"),
               "compile", "org.codehaus.mojo:exec-maven-plugin:3.5.0:exec", "-Dexec.executable=java",
               f'-Dexec.args=-classpath %classpath org.effo.validation.OwlProfileSweep "{root}" "{catalogue}" "{plan}" "{report}"']
    subprocess.run(command, check=True)
    lines = report.read_text().splitlines()
    assert len(lines) == 2 and lines[1].split("\t")[:3] == [str(ontology_iri), "1", "PASS"], lines
    print(f"{case.name} + released ontology: OWL 2 DL; HermiT consistent; zero unsatisfiable named classes.")
