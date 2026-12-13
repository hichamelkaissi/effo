# EFFO Gate 2 — Externally grounded generalisation pilot and independent benchmark protocol

**Status:** implemented pilot; independently blinded research benchmark **not yet executed**.

## Scope and immutable baseline

- Frozen reference commit: `d4f632bb3968e1500a93569c8da8bbb5dade8324` (G1).
- The pilot adds **no ontology class, property, restriction, individual or import**.
- G1's source code and optional OWL module are hashed in `g2-research-challenges.json`; the GitHub workflow checks no TBox changes relative to the frozen commit.
- Ontology files remain separate from all test-owned synthetic RDF instances and their source records.
- **Ten conditional pilot cases** were written by the evaluator, after selecting four journal publications. They are *not* independently adjudicated held-out tasks.

## Source selection and interpretation

Six independently authored research publications are used as externally grounded source prompts:

1. Eisenberg and Noe (2001), *Systemic Risk in Financial Systems*, DOI `10.1287/mnsc.47.2.236.9835` (clearing payments under a specified network model).
2. Brunnermeier and Pedersen (2009), *Market Liquidity and Funding Liquidity*, DOI `10.1093/rfs/hhn098` (conditional market/funding liquidity feedback).
3. Kiyotaki and Moore (1997), *Credit Cycles*, DOI `10.1086/262072` (secured credit, collateral and asset-price feedback).
4. Buldyrev et al. (2010), *Catastrophic cascade of failures in interdependent networks*, DOI `10.1038/nature08932` (potential cascading failures in coupled networks).
5. *Water-Food-Energy Nexus Vulnerability and Sustainable Development* (2026), DOI `10.1002/sd.71666` (reported non-association in one empirical analysis; not a general zero-causation theorem).
6. *Systemically important supply chains in crisis* (2026), DOI `10.1016/j.nhres.2025.09.003` (modelled essential infrastructure interdependence).

The available publisher abstracts support the broad motivating mechanisms, but **do not prove each authored Horn abstraction** or the synthetic four-paper combination. G2 explicitly labels that combination as a *hypothesis not established by any one paper*. In particular, a paper mentioning a possible mechanism is not evidence of an observed bank failure, healthcare loss, actual infrastructure disruption or universal price response.

The fixture records versions, provenance and quoted propositions using existing `SourceVersion`, `ProvenanceRecord`, `AssertionRecord` and `Proposition` vocabulary. A quoted assertion is not an adopted model premise. Different papers keep different source IRIs. The test-only cross-domain descriptions reuse EFFO financial-network, banking, monetary-transmission and economic-resource concepts without asserting a physical network is a financial network.

## Benchmark families exercised *in this pilot*

| Existing G0 family | What G2 now tests | What remains unassessed |
|---|---|---|
| BENCH-01 — unseen-paper representation | Six publisher-abstract-grounded candidate representations | Genuine held-out/full-paper coverage and independent semantic fidelity |
| BENCH-02 — new logical conclusions | G1 finite deductions checked against exhaustive truth-table model enumeration | Scientific truth, numerical derivation and full theorem reproduction |
| BENCH-03 — conflicting scientific claims | Separate attributed propositions; competing applications cannot leak | Independent evidential adjudication and justification |
| BENCH-04 — interdisciplinary composition | Four-paper hypothetical network/liquidity/credit/infrastructure chain and non-financial care-resource analogy | Whether the proposed bridge is empirically or causally warranted |
| BENCH-05 — revision and withdrawal | Perturb assumed premises, models, contexts and quoted source versions | Longitudinal empirical revision or Guardian disposition updating |
| BENCH-06 — FIBO/XBRL | Not tested | External semantic mapping and matched benchmark |
| BENCH-07 — document extraction | Source/claim provenance safety only | LLM extraction precision, recall and update handling |

**No unassessed benchmark family is silently marked passed.**

## Formal methods and measurement boundaries

- **Positive Horn consequences:** the G1 proof-traced engine operates on explicitly adopted premises. A separately implemented Boolean model enumeration serves as a finite logical oracle. This tests closure, not the scientific plausibility of the rules.
- **Negative checks:** `not entailed` means the proposed proposition is not forced by the current premises/rules; it does not mean the proposition is false.
- **Epistemology:** no `AssertionRecord` becomes an `applicationPremise` automatically; source version changes alone do not rewrite accepted assumptions or Guardian verdicts.
- **Revision:** snapshots are recomputed afresh and source data are not overwritten.
- **OWL:** the separate GitHub HermiT check uses the complete selected import closure for monetary operations, bank liquidity, physical resources and G1 conditional inference; OWL type entailments are not presented as new conditional economic conclusions.
- **SPARQL:** source-sensitive domain joins are tested separately; retrieval is not proof.
- **Generality:** the non-financial analogy and cross-paper case reuse existing vocabulary, but this evaluator-authored pilot alone cannot establish performance on unseen research.

## Run locally from the repository root

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_evaluation_baseline.py tests/test_g1_scoped_reasoning.py tests/test_g2_external_generalisation.py
python -m scripts.g2_external_generalisation --root . --full-tbox --strict \
  --output validation-results/g2-external-pilot.json
python -m scripts.plan_g2_competencies --output validation-results/g2-owl-plans
```

The `--full-tbox` option deliberately fails in a partial checkout. It requires the actual repository, not the staging subset used to test these files. HermiT execution requires Java/Maven and runs in `.github/workflows/g2-generalisation-acceptance.yml`.

## G1 foundation regression compatibility repair

At frozen G1 commit `d4f632bb3968e1500a93569c8da8bbb5dade8324`, the dedicated G1 job completed its 58 Python cases, import planning and independent HermiT checks, but failed during `actions/upload-artifact` with `The server is busy`. That is an evidence-upload infrastructure failure, **not** a successful workflow outcome.

The Foundation Python/SHACL job at that commit reported 6,579 passing tests and one failed assertion in `test_derivatives_reference_grounded_enhancements.py::test_vocab_is_minimal_and_no_asserted_instances`: the old test expected exactly nine object properties in the optional scoped-inference module. G1 had intentionally added three audited proof-witness properties; the correct set now has twelve. G2 includes a targeted replacement of that one assertion with an exact-set check for the nine legacy and three G1 properties. All other tests in the derivatives file are preserved. The G2 acceptance workflow runs that entire derivatives regression; successful full Foundation validation still requires the post-upload GitHub run.

## Publication discipline and next gate

The prospective human-independent benchmark protocol is in `g2-heldout-protocol.json` with `status: NOT_EXECUTED`. Independent experts should select and annotate at least 12 papers after the version is frozen, including at least four genuinely non-financial papers, without seeing model output or adapting cases to EFFO's vocabulary. The evaluation must measure failures, representational gaps and out-of-scope conclusions, as well as successes.

Neither a successful GitHub workflow nor a high pilot score warrants claims of scientific validity, epistemic certainty, causal identification or superiority over FIBO. The philosophical stance follows Nagel's distinction between evidence and knowledge and Godfrey-Smith's distinction between models, predictions and the world.
