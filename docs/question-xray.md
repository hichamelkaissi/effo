# Question X-ray

This extension consumes a separately reviewed RDF snapshot and JSON catalogue. It does not extract or certify arbitrary question meanings. Keep agent proposals separate from reviewed input. The catalogue contains `record` (IRI of a QuestionAssessment), `original` (exact question), `coverage` (`reviewed`), optional `commitments`, `findings`, `answerability`, and `reformulation`. Each commitment identifies `role` (presupposition, assumption, hypothetical), `origin` (explicit or inferred), and `proposition` (IRI linked from the question by representationProposition). A presupposition may nominate `gate` with `use`, `scope`, `record`. Findings specify `kind`, `reason`, and `grounds` (review evidence IRIs). Reformulation requires `text`, `reason`, `intent`; it is always proposed. See tests for concrete examples.

```bash
python -m scripts.question_xray reviewed.ttl catalogue.json question.txt urn:q urn:c
```

The question file must match the stored question exactly, including whitespace. Exit 1 indicates hold or unassessed. The primary verdict concerns framing, not whether the answer exists. Gate calls use the existing implementation. Attribution alone does not establish a presupposition. A reviewed catalogue is a trust boundary, not a proof of semantic correctness.
