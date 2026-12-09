# Phase 1.2d.5d — Requirement traceability and release governance

Baseline: reconstructed Alpha 10 through D5c; 320 passed, 35 skipped. Final local execution: 329 passed, 35 skipped, 627 warnings (3.50 s). Nine new tests. The JUnit report and environment record accompany this increment. SHACL and Java reasoner execution are not established by this local report. No production ontology axioms or release scopes changed.

## Traceability results

The audit reads the 69 original requirement rows and their acceptance text, the scope decisions, original competency manifest and current ledger. It verifies 47 F and 22 L requirements, 83 parent questions, 22 explicit deferrals, and the partition of 13 mixed questions into 26 planned children. Four question entries now point to exact existing dependency, modularity and explicit cardinality tests instead of file-level references alone. The report links 126 distinct JUnit cases bidirectionally to questions; 238 cases have no exact question link in this bounded audit and need review, not automatic rejection. The counts of linked outcomes across questions can exceed distinct case counts. 45 F requirements have indirect links to at least one passing case; QA-01 and QA-02 remain unverified by this method. 53 of 59 applicable parent questions have at least one linked passing local case; six do not: CQ-24, CQ-52, CQ-64, CQ-65, CQ-66, CQ-81. No requirement or question is certified. Each linked test only contributes evidence; the audit does not prove that every acceptance condition of every linked requirement holds. File-level references are not promoted to executed tests.

## Usage

From the repository root:

```
python -m pytest -q --junitxml=validation-results/pytest.xml
python -m scripts.requirement_audit validation-results/pytest.xml --output validation-results/requirement-audit.json
python -m scripts.requirement_audit validation-results/pytest.xml --output validation-results/requirement-audit.json --require-release-ready
```

Create the output directory first if necessary. The last command intentionally exits 1: this increment implements a blocked-release guard, not a complete approval engine. The existing strict CI runner generates the traceability report from its JUnit output and continues to reject failures and skips. It does not treat pending release approval as a failed routine regression. No workflow file modification required. Input hashes describe the files inspected when the audit runs and the report hash identifies its input; they do not authenticate the report or prove that it was generated from those exact files. CI artifacts and commit identity still require independent review. The local recorded evidence applies to the reconstructed repository, not an independently verified live commit.

## Next work / release blockers

- Approve the original draft requirement and scope baseline through maintainer review.
- Review every applicable acceptance condition and mixed child contract; the ledger's remaining text is carried into the report, not resolved by the linkage audit.
- Confirm latest strict SHACL and HermiT evidence from both CI jobs, including negative controls.
- Review tests without explicit question links and file-level references; add exact links only where justified.
- Complete outstanding interoperability, identity, temporal, scientific and contextual acceptance gaps from D1-D5c; no deferral or acceptance condition has been weakened.
- Establish release version, migration documentation and independently reviewed release evidence before enabling release approval.

Supporting guidance: Traceability Audit skill; EFFO requirements, manifest and scope decisions remain authoritative. No new books used.
