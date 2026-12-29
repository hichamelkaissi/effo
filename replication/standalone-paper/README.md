# Replicating the EFFO ontology paper

This package accompanies *The Economic & Financial Foundational Ontology: From economic claims to warranted conclusions*. It uses the ontology, gate and answer X-ray from EFFO commit [11f655e626c7](https://github.com/hichamelkaissi/effo/tree/11f655e626c73945c25abb05e7f0d135ce195c77). The import-free ontology at that commit is byte-identical to v1.1.0.

## Published markup study

[case.ttl](case.ttl) records ten assertions from seven passages of De Loecker, Eeckhout and Unger (2020), [doi:10.1093/qje/qjz041](https://doi.org/10.1093/qje/qjz041), and De Ridder, Grassi and Morzenti (2026), [doi:10.3982/ECTA22733](https://doi.org/10.3982/ECTA22733). The journal versions, locators, short text selectors, datasets, economic quantities, estimation procedures and source caveat are in the graph. The input consists of the published passages. Reproducing this comparison requires no underlying proprietary firm-level data.

Run the commands from this package directory. They work with either the downloadable archive or the package directory in the repository.

```sh
git clone https://github.com/hichamelkaissi/effo.git effo
git -C effo checkout --detach 11f655e626c73945c25abb05e7f0d135ce195c77
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r effo/requirements-dev.txt
python paper_check.py effo
```

The gate admits ten attributions and documentary agreement on the reported US trend. Independent corroboration remains unresolved, and the dependence trace identifies the source of the cited estimate. The graph distinguishes the US single-year level from French period-average levels. The answer X-ray checks a four-sentence synthesis, supports the first three sentences and holds the last sentence at zero-based character offsets [255, 330). The three-sentence revision is released. The complete wording and span assertions appear in [paper_check.py](paper_check.py).

## Systemic-risk literature case

[risk_case.ttl](risk_case.ttl) connects passages from Hicham El Kaissi’s working paper [arXiv:2611.38328v1](https://arxiv.org/abs/2611.38328v1) and Bryan Hardy, Felipe Saffie and Ina Simonovska’s *Journal of Financial Economics* article [doi:10.1016/j.jfineco.2026.104311](https://doi.org/10.1016/j.jfineco.2026.104311). The four-bank model compares early repayment across liability networks with the same bank-level totals (§VI.A, Table 2). The empirical article estimates how exposed non-exporting suppliers’ receivables and cash respond to depreciation (§4, Table 8 and the discussion on pp. 12–13). The authors’ interpretation of advance payment terms has a separate record from the estimates.

Run the following commands from the package directory in the environment described above. The OWL check also requires Java 17 and Maven.

```sh
python risk_check.py effo
python risk_shapes.py
python run_owl.py effo risk_case.ttl
```

The [case checks](risk_check.py) evaluate source attributions, a conditional model conclusion, a scoped association, an interpretation of the results and a proposed empirical transfer. All ten attributions pass. The answer X-ray supports the first three sentences and holds the claim of empirical confirmation of bank deferral at character offsets [587, 709). Deleting that sentence releases the synthesis. In a separate control, even a favourable transfer status and a candidate warrant citing the source evidence leave the bridge unresolved without evidence from the target setting. The [case-specific shapes](risk-shapes.ttl) test passage provenance, role assignment, the direction of cash from the actor’s perspective, and the relevant measures and dataset. Four controlled changes delete a locator, reverse the supplier’s role, reverse the bank’s cash leg or delete the panel dataset. Each must produce a violation on the affected node and property. The roles and direction values are explicit case annotations. The checks use the recorded graph without a language model or access to firm-level microdata.

## Controlled study and inventory

```sh
python verify_controlled.py effo
(cd effo && python -m pytest -q tests/test_evidence_review.py tests/test_meaning_review.py tests/test_answer_xray.py)
```

The controlled driver checks the three reference JSON files and runs six further analyses. These cover clearing and price-mediated contagion, the modular and single-file inventory, five specialist domains, claims reserving, equation-level model lineage and guardian oversight. The header comparison checks RDF graph isomorphism and records the status of PROV-O, SEPIO and FIBO mappings. The 29 focused EFFO tests overlap the upstream CI suite.

## SHACL, OWL 2 DL and HermiT

Run these checks with the same Python environment, a Java 17 JDK and Apache Maven on the path.

```sh
python check_shapes.py
python run_owl.py effo
```

[case-shapes.ttl](case-shapes.ttl) specifies the required source, passage, scope, measure, and dataset fields for this case. The SHACL driver tests the original data and then deletes a locator or a dataset link in separate in-memory graphs. The OWL driver checks the union of the case and the released ontology with the repository's OWLAPI profile checker and HermiT reasoner. It uses the Maven settings and dependency versions in the pinned checkout. Temporary files are removed after the run.
