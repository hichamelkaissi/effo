# Amānah and Question X-ray: extension evaluation

Validated snapshot: [1626a1c](https://github.com/hichamelkaissi/effo/commit/1626a1cbf042a24840fff0f7a2c3c641d6622971).
[Foundation validation](https://github.com/hichamelkaissi/effo/actions/runs/51698498107): 223 passed, 28206 warnings, 46.68 seconds; OWL job passed.
[OWL profile validation](https://github.com/hichamelkaissi/effo/actions/runs/51698498013): passed.

## Protocol

Run from the repository root:

```sh
python -m pytest tests/test_paper_epistemic_evaluation.py tests/test_paper_pipeline.py tests/test_paper_projection_ablation.py tests/test_paper_evidence_faithfulness.py tests/test_paper_published_extensions.py tests/test_paper_risk_extensions.py -q
```

The six files comprise 31 controlled cases (14 + 4 + 2 + 3 + 4 + 4), included in the 223-case suite. They are not an independent statistical sample.

## Observed contrasts

- CQ6: reviewed faithful encodings, additions, omissions and distortions are distinguished; unrelated references remain unassessed. Reporting omission and missing review coverage remain distinct.
- CQ7: six isolated question-policy contrasts use supplied gate decisions. Unsupported or challenged presuppositions are held; assumptions and hypothetical stipulations are conditional.
- CQ8: four payroll cases invoke actual question, gate and answer functions. The equivalence-of-work presupposition remains unresolved; qualified attribution is released for faithful or unassessed encoding, but not for unfaithful encoding. Omitted scope holds the answer. Question and answer dispositions are separate; there is no automatic question-to-answer orchestration.
- Projection: changing the reviewed role with fixed graph and wording changes the question disposition. Removing the model premise disposition makes the adopted/rejected graphs isomorphic and both model decisions unresolved. Removing the encoding review removes the encoding-based restriction.
- Evidence: applicable distortion holds observation; unrelated-context distortion does not.
- Published markup case: controlled encoding reviews change attribution release; reporting fidelity can remain positive. The same-level conflict presupposition is held because estimands differ; hypothetical framing is conditional.
- Published risk case: controlled supplier-evidence distortion holds association but leaves independent model application permitted. Transfer remains unresolved; presupposing empirical confirmation is held and hypothetical framing is conditional.

## Scope and limitations

Reviews are supplied as controlled annotations, not automatically inferred from unrestricted prose. Published source graphs are loaded without editing their on-disk originals. The perturbations are not new economic estimates or allegations of errors in the publications. Some question tests supply gate decisions; the pipeline and literature tests invoke production functions. The projection contrasts are not a full factorial architectural ablation. Encoding coverage is limited to attribution and explicitly reported evidence-to-source dependencies. No LLM performance claims follow. The development version is 1.2.0-dev, not a published release.
