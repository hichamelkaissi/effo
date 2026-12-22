"""Write the independent OWL reasoner's local catalogue and entry-point plan."""
import argparse
from pathlib import Path

from scripts.inspect_ontology_modules import inventory, plan


def prepare(root, output):
    modules = inventory(root)
    plan(modules, modules)
    advertised = {iri for iri, module in modules.items()
                  if module["path"].startswith("ontology/profiles/")
                  or module["path"] in {"ontology/effo.ttl", "ontology/effo-general-consolidation.ttl"}}
    query_profiles = {iri for iri, module in modules.items()
                      if module["path"] == "ontology/profiles/effo-shared-knowledge-graph-queries.ttl"}
    query_layers = {dependency for entry in query_profiles for dependency in modules[entry]["imports"]}
    aggregates = {iri for iri, module in modules.items()
                  if module["path"] == "ontology/effo-general-consolidation.ttl"}
    # Keep narrower authoring and domain entry points independently testable.
    dependencies = {dependency for iri, module in modules.items()
                    if iri not in query_profiles | query_layers | aggregates
                    for dependency in module["imports"]}
    roots = sorted(advertised | query_layers | (modules.keys() - dependencies))
    output.mkdir(parents=True, exist_ok=True)
    with (output / "owl-ontology-catalogue.tsv").open("w", encoding="utf-8") as catalogue:
        for iri, module in sorted(modules.items()):
            catalogue.write(f'{iri}\t{module["path"]}\n')
    with (output / "owl-profile-plan.tsv").open("w", encoding="utf-8") as manifest:
        for root_iri in roots:
            members = [item["iri"] for item in plan(modules, [root_iri])]
            manifest.write("\t".join([root_iri, *members]) + "\n")
    print(f"Planned {len(roots)} independent OWL entry points across {len(modules)} ontology documents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    prepare(options.repo, options.output)
