# EFFO — Economic & Financial Foundational Ontology

[![Foundation validation](https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml/badge.svg)](https://github.com/hichamelkaissi/effo/actions/workflows/foundation-validation.yml)
[![Modular competency validation](https://github.com/hichamelkaissi/effo/actions/workflows/modular-competency-validation.yml/badge.svg)](https://github.com/hichamelkaissi/effo/actions/workflows/modular-competency-validation.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**EFFO** is a modular OWL 2 DL ontology for representing economic and financial reality, scientific models, assumptions, claims, evidence, and contextual applicability. It is designed for formal symbolic reasoning, interoperability, and use as a schema for knowledge graphs. It is not a populated knowledge graph, a financial calculator, or a catalogue of textbook-specific formulas.

## Structure

| Path | Purpose |
| --- | --- |
| `ontology/` | Foundational, economic-core and independently selectable domain modules |
| `constraints/` | SHACL validation profiles, including optional domain constraints |
| `mappings/` | Explicitly reviewed optional interoperability mappings |
| `registry/` | Machine-readable vocabulary and governance contracts |
| `tests/` | Semantic, positive, negative and cross-domain competency tests |
| `scripts/` | Import planning, checks, evidence and reproducible distribution utilities |
| `tools/owl-validation/` | OWL API and HermiT validation |
| `docs/specifications/`, `docs/validation/` | Machine-readable requirements, dependency locks and CI evidence contracts |

## Using the ontology

Load the chosen Turtle/OWL root, and resolve its declared imports locally. The foundation root is `ontology/effo.ttl`; the economic core root is `ontology/core/economic-financial-core.ttl`. Domain modules are independent or opt-in unless their imports state otherwise. Use `scripts/inspect_ontology_modules.py` or `scripts/build_alpha_candidate.py` for import closure and candidate packaging.

EFFO distinguishes assertions from reality, forecasts from observations, theoretical conclusions from evidence, and source-context justification from new-context applicability. Unfamiliar economic, financial and non-financial theories should remain representable without assuming a universal objective, model family or set of equations.

## Validation

Install `requirements-ci.txt` dependencies, then run `python scripts/run_strict_validation.py`. The GitHub Actions workflows additionally run OWL 2 DL/HermiT and modular competency checks and combine same-commit evidence. A passing test is evidence only for the scope tested, not proof that every claim is true or that the ontology is complete.

Research references and source books are **not distributed** in this repository. Papers and domain observations belong in appropriately attributed external datasets and knowledge graphs, separate from EFFO's schema.

Licensed under [MIT](LICENSE).
