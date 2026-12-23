"""Run EFFO's OWLAPI / HermiT validator on the markup ABox and release TBox."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

from rdflib import Graph
from rdflib.namespace import OWL, RDF

repo = Path(sys.argv[1]).resolve()
case = Path(__file__).with_name("case.ttl")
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
    print("Case + released ontology: OWL 2 DL; HermiT consistent; zero unsatisfiable named classes.")
