# EFFO epistemology and philosophy of science review (alpha proposal)

Read `docs/reviews/2026-12-09-philosophy-epistemology-review.md` first.

This is a conservative *additive* optional extension based on the philosophy texts, not a replacement of any EFFO foundation module. No previous file is overwritten and the root ontology import chain is left unchanged. Review and integrate at your discretion before running formal CI.

Run focused tests from the repository root after extraction:

    python -m pytest -q tests/test_epistemic_evaluation_extension.py

If pySHACL is installed in your project environment, the test suite also checks both positive and negative SHACL fixtures. Full CI and OWL DL reasoning must be run before canonical adoption.

Suggested commit message:

    docs(ontology): review epistemic foundations and propose scoped evaluations
