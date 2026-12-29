# X-ray an answer before release

An answer can cite a real source and still overstate its conclusion. The X-ray reads the **final text**, checks each recognised statement with EFFO's epistemic gate and examines the links between statements. A headline receives the same scrutiny as a sentence in the body.

## Try an attribution

Save this hand-built review as `reviewed.ttl`:

```turtle
@prefix e: <https://w3id.org/effo/> .
@prefix x: <urn:example:> .

x:assertion a e:AssertionRecord ; e:assertsContent x:claim ; e:hasProvenance x:provenance .
x:provenance a e:ProvenanceRecord ; e:sourceVersion x:report .
x:report a e:SourceVersion .
```

In a separate file, `readings.json`, record the wording checked by the reviewer against the source, its speaker and its stance:

```json
[{
  "proposition": "urn:example:claim",
  "record": "urn:example:assertion",
  "scope": "urn:example:report",
  "use": "attribution",
  "clause": "funding stress reduced lending.",
  "qualifiers": [["scope", "according to the report,"]]
}]
```

Save the proposed answer in `answer.txt` and run:

```bash
python -m scripts.answer_xray reviewed.ttl readings.json answer.txt
```

“According to the report, funding stress reduced lending.” passes. “Funding stress reduced lending.” is held. The report identifies the original character offsets, the omitted attribution and the wording the reviewed record can support. A changed claim such as “Funding stress always reduces lending.” is unassessed until someone reviews that reading.

## Review contract

- Supply an independent Turtle snapshot and reviewed wording catalogue. Keep both separate from the draft. A phrase added by an answer generator cannot establish a reading, an assumption or a warrant. The default output is JSON. Use `--format turtle` to produce a separate Web Annotation graph with character selectors, findings, references to review records and links between spans.
- Each reading has an exact clause and an ordered array of qualification key/phrase pairs. The full wording is the prefixes followed by the clause, joined with spaces. Sentence-initial capitalisation is accepted. Use a separate entry for a reviewed paraphrase. The reviewer is responsible for matching the actual meaning of the wording to its proposition, scope and record.
- Every use requires a `scope` phrase. For attribution, name the source and preserve the speaker and stance. For a model conclusion, identify the model context and give a phrase keyed by `premise:<IRI>` for **each** required assumption. For empirical causality, identify the reviewed context and supply `limitation:<value>` for each limitation on the warrant. Use the exact RDF IRI or limitation string. Extra reviewed qualifications are binding too.
- The report includes gate grounds and the applicable model premise dispositions, causal warrant premises, evidence/source pairs and recorded challenges. An empty premise disposition means its adoption is unresolved. Optional `possible_alternatives` are reviewer-supplied questions. They are reported separately and never count as evidence or as a recorded challenge.
- Write one statement per sentence or line. The matcher checks the whole span, including negation and punctuation. Markdown ATX headings are supported. Abbreviations, complex formatting and unfamiliar constructions may require manual review. Empty answers, unmatched spans, ambiguous matches and unsupported uses are held.
- An initial “Therefore”, “Thus”, “Hence”, “Consequently” with a following space (optionally a comma first), or “So,” followed by a space, proposes the preceding span as a premise. For other links, inspect the numbered spans and supply `--links links.json`, an array such as `[[0,2],[1,2]]`. Each pair points from premise to conclusion. A headline may depend on a later span. Where links are implicit, a reviewer must supply them or confirm independent statements with `[]`. Recheck links after edits. Links identify proposed inferences and supply no evidence themselves.
- A link requires supported premises compatible with the conclusion's use and context. The cited propositions must occur together in one reviewed rule or warrant. A cross-context step requires a matching, supported transfer assessment. Using an attributed statement as an empirical premise requires separate grounds. Circular dependencies and conclusions relying on held spans are held as well.

The CLI returns 0 for release, 1 for a held answer and a nonzero error for invalid input. After any rewrite, run it again on the actual text. A supported span within a held answer remains visible in the report. Release covers the registered readings and assessed inferences. Semantic interpretation of unrestricted prose requires review.

## Evidence and argument review

Use `python -m scripts.epistemic_gate reviewed.ttl USE PROPOSITION SCOPE RECORD --explain` to see the decision behind a span. The `routes` list includes eligible and challenged arguments. Only eligible arguments appear in `warrants`, which the X-ray uses to check proposed inference steps. Each review describes one current snapshot. Record a fresh review when its evidence or status changes.

| Use | Required evidence and wording |
| --- | --- |
| `observation` | A scoped `ScientificRoleAssignment` with `ObservationRole`, the proposition, and sourced evidence. Restrict the wording to what was observed. |
| `association` | A matching `AssociationMechanismRecord` with its claim, context and sourced mechanism evidence. Include a `use` phrase identifying the association. |
| `hypothesis` | A scoped `ScientificRoleAssignment` with `HypothesisRole`. Include a `use` phrase identifying the explanation as proposed. Nomination alone suffices for that use. |
| `prediction` | An `EconomicForecastRecord` referencing the proposition, with matching expectation context, issue time, forecast period and input source. Include `use` and `horizon` phrases. Release covers reporting the forecast. Predictive accuracy requires a separate evaluation. |
| `empirical-cause` | A supported disposition and an eligible causal argument. Keep the conditions and limitations in the wording. |
| `corroboration` | At least two eligible causal arguments and positive reviews of independence across their evidence. Include a `use` phrase identifying the independent corroboration. |
| `transfer` | A reviewed source result and an evidenced bridge to a distinct target proposition and setting. Include `use`, `origin`, `differences`, all required premises and limitations, and the target `scope`. |

### Constructing a reviewed graph

The policy reads EFFO terms (`e:`), the Phase 6 accountability profile (`a:`), Phase 5 evidence reviews (`p:`) and Phase 8 identification reviews (`i:`). The prefix `g:` denotes `urn:effo:gate:`, the executable policy's supplementary fields. These fields do not change the public OWL vocabulary. The gate reads explicit review records. Run the applicable SHACL profiles separately for full shape validation.

- **Challenges.** Link an objection to the affected warrant with `e:guardianChallengeWarrant`. Use `e:guardianChallengeDefeater`, `e:candidateDefeaterChallengeKind` and `e:candidateDefeaterTargetProposition` to distinguish a rebuttal from an undercutter. Identify a particular premise, evidence item, source or measurement with `g:affectedGround`. A rebuttal to the conclusion holds all routes. An undercutter can leave another route usable if the affected ground is absent and evidence independence has been reviewed. An unclassified warrant challenge remains open. To resolve an objection, provide the scoped proposition, current addressed or withdrawn status, response rationale, response source and sourced evidence. Link a documented `a:ReassessmentRecord` naming the reviewer, date, method and rationale, and distinct, dated prior and resulting reviews of the same warrant, and an explicit Guardian belief revision linking the old and new dispositions for the same claim and setting. Superseded records stay queryable. Forks and cycles require review. If several reassessments exist, identify the current one with `g:currentReassessment`.
- **Diagnostics.** On a warrant, `g:requiresDiagnostic` identifies a material premise and `g:diagnostic` links a scoped `e:SensitivityAssessment` targeting that premise. Record the threat, method, scale, sourced evidence, material error magnitude and detectable error magnitude. Both magnitudes use the same scale and must be finite and positive. The recorded outcome `excluded-at-material-size` is usable only if the detectable magnitude is at most the material magnitude. Reviewers supply these quantities and the underlying interpretation. Residual `e:assessmentCaveat` values travel into the answer. A linked `g:identificationReview` additionally checks Phase 8 identification status, strategy, assumption evidence, confounder and alternative reviews. Legacy warrants can still be reported at their original level of review. An absent diagnostic supplies no evidence of diagnostic sensitivity.
- **Dependence.** Evidence items may identify shared `g:dataset`, `g:measurementProcedure` or `g:identifyingAssumption`. A shared source version, shared origin on these dimensions or recorded `e:dependenceBasis` bars a claim of independent corroboration under this policy. For different origins, pair the evidence items in an `e:EvidenceDependenceRecord`. An examined Phase 6 dependency investigation must identify the proposition and setting, source, method, sourced evidence and finding, with `g:dependenceOutcome "independent-for-this-threat"`. When an objection names a `g:threat`, the investigation must cover it. Merely changing the identifier or publishing the same result twice establishes no independence.
- **Transfer.** Reuse `e:ContextTransferAssessment`, the source and target contexts, `e:empiricalTransferPremise`, `e:transferBridgePremise`, `e:empiricalTransferWarrant`, `e:empiricalTransferStatus` and the adoption profile's target proposition. Identify the source record and use with `g:sourceRecord` and `g:sourceUse`. Describe material differences with `g:materialDifferences`. Each `g:bridgeAssessment` must explicitly support its premise in the target context with sourced evidence. A withdrawn or challenged source result holds the transfer.

See the [hand-built graphs and expected decisions](../tests/test_evidence_review.py) for complete examples of each input. On a held reading the X-ray can return independently supported wordings from the catalogue that use the same proposition. Recheck the edited answer, including its links.

### Proposed interpretations of unfamiliar text

Pass `--proposals proposals.json` to inspect suggested mappings. Each object in the array supplies `start`, `end`, exact `text`, `use`, `proposition`, `scope`, `record`, `speaker`, `polarity`, `population` and `period`. The report shows the gate decision **if the mapping were correct**. The proposal contributes no evidence, and an unmatched span remains unassessed. An independent reviewer can register a verified paraphrase as another catalogue reading.

### Comparing meanings across papers

A paper may use *demand* for units purchased and another for money spent. Fewer units and higher expenditure can coexist. EFFO can report both passages individually while holding a headline that calls them contradictory. Different terminology can also support a comparison when a reviewer establishes equivalent meanings for the particular conclusion.

Run the [hand-built demand example](../validation/examples/epistemology/demand_meaning_comparison.ttl) from the repository root:

```bash
python -m scripts.epistemic_gate validation/examples/epistemology/demand_meaning_comparison.ttl \
  contradiction urn:demand:papersDisagree urn:demand:reviewSetting urn:demand:comparison --explain
```

Each side is an `e:ScopedReferentInterpretationRecord` identifying the considered proposition, interpretation context, candidate referent and source assertion. The assertion identifies its proposition and `e:representationSource`. Its provenance must point to that source version and supply an `e:sourceLocator`. An optional `rdfs:label` on the assertion gives the paper’s term. `g:operationalMeasure` on the interpretation records how the paper measures the concept.

Use an `e:ScopedGeneralisationAssessment` to identify the **source and target interpretations, candidate conclusion and review context**. Record the rationale in `g:meaningRationale` and the judgement in `g:meaningOutcome`:

| Reviewed outcome | Decision for this comparison |
| --- | --- |
| `equivalent` | Proceed to the evidential checks. |
| `conditional` | Supply the condition or conversion in `g:meaningCondition`. Carry it into the reviewed wording under `limitation:<exact condition>`. |
| `different` | Hold the joint inference and report the source-specific meanings. |
| `unclear` or incomplete | Hold the joint inference for review. Each independently grounded attribution remains available. |

For the documentary uses `agreement` and `contradiction`, pass the assessment itself as the gate record. The reviewer must **separately** record the relation between the findings in `g:findingRelation` (`agreement` or `contradiction`). Use a `use` phrase alongside the usual `scope` in the wording catalogue. An explicit X-ray inference from two attribution spans must cite the reviewed assertions. These uses describe what the papers report.

For cross-paper corroboration, attach the assessments to the disposition with `g:meaningReview`. For transfer, attach them to the transfer assessment in source-to-target order. For a cross-paper inference between answer spans, attach them to the conclusion’s review record. The gate checks coverage of the actual source versions and propositions. An evidence item can use `e:referencesProposition` to identify the paper’s own claim when it differs from the nominated conclusion. When the source-local propositions differ, corroboration also requires a reviewed agreement on the finding. An independence review alone now leaves cross-paper corroboration unresolved.

The X-ray includes source passages, candidate referents, measures, review outcomes and reasons. Register individual attributions in the wording catalogue to obtain separately releasable sentences when a joint claim is held. Interpretations and conditions come from the independently reviewed snapshot.
