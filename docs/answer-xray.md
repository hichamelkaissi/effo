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
- A link requires supported premises compatible with the conclusion's use and context. The cited propositions must occur together in one reviewed rule or warrant. A change of context or a step from reporting an assertion to adopting its content goes to review. Circular dependencies and conclusions relying on held spans are held as well.

The CLI returns 0 for release, 1 for a held answer and a nonzero error for invalid input. After any rewrite, run it again on the actual text. A supported span within a held answer remains visible in the report. Release covers the registered readings and assessed inferences. Semantic interpretation of unrestricted prose requires review.
