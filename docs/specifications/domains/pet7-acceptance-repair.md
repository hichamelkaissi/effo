# PET1–PET7 acceptance repair: zero-vocabulary P0 gate

Base commit: `373a615325cf05ce4036db41af18b7d456ffa602` (PET7).
Date: 13 December 2026. The ZIP is an **overlay**: retain all existing PET modules and tests.

## What changes and what deliberately does not

- Add **PET-specific offline OWL reasoning selection** for the existing `org.effo.validation.ModularCompetencyChecks` HermiT engine. The planner fails if any of the six PET1–PET6 ontology IRIs is absent from the PET7 import closure, if local imports are unresolved, or if required domain/range contracts are missing. The OWL checker (not Python) verifies OWL 2 DL profile, consistency, unsatisfiable named classes, positive domain/range/superclass entailments and **non-entailment** of several unwarranted event, observed-choice and legal-applicability classifications. The cases use fresh synthetic *property assertions only*, not hand-asserted expected types. One case uses the complete PET7 import closure, and a second uses the smaller PET1 closure to exercise the open-world boundary independently without repeating the full reasoning workload.
- Add a dedicated CI workflow that **fails closed** if collected pytest tests skip/fail, if pySHACL is missing, if import closure validation fails, if HermiT does not finish, or if the expected checker success message is absent. Same-commit XML and HermiT evidence are uploaded (even on failing jobs when possible).
- Add SHACL behaviour tests for PET7: an incomplete information record produces **four `sh:Warning` diagnostic results**; an adequately linked record produces none. Tests also evaluate the warning SPARQL expressions directly without requiring pySHACL locally. Warnings are informational and **never** a finding of unlawful conduct, insufficient knowledge, policy failure, or legal applicability.
- Add `pet7-acceptance-matrix.json` as a concise evidence/claims-boundary register. It distinguishes SPARQL retrieval, RDFS inference, HermiT OWL entailment/non-entailment, SHACL review and epistemic limitations.
- **No changes** to any of the seven PET ontology TTL files, existing PET1–PET7 tests or fixture graphs, class/property names, original 253 competency questions or original 31-link PET7 mutations.

## Exact local verification and remaining CI gate

Local isolated overlay: `pytest -q tests/test_public_economics_pet*.py tests/domains/public_economics/test_pet_acceptance_repair.py --disable-warnings` => **333 passed, 16 skipped, 0 failed**. Sixteen skips: seven original phase full-repository-planner checks, seven original phase pySHACL checks and two new pySHACL checks. Those **must not be described as passed**. The direct SHACL SPARQL diagnostic tests passed locally. Full HermiT and full import closure cannot be run from this partial PET-only source package and are **not claimed to have passed**.

After overlaying the ZIP onto the complete EFFO repository, watch the **PET1-PET7 dedicated OWL acceptance** workflow on the exact uploaded commit. Require a green workflow, a `pet-plan.txt` showing two planned cases, `pet-hermit.txt` with the 2-case HermiT success footer, and `pet-pytest.xml` with no skips/failures. Verify separate generic Foundation validation as well, including Java OWL and Python SHACL evidence; a PET workflow cannot substitute for the generic full-repository Foundation workflow.

If Java HermiT proves a forbidden class assertion unexpectedly, do not hide it or remove the guardrail: inspect imported axioms and determine whether it is a real semantic problem or an incorrectly chosen expectation. Under OWL's open-world semantics, lack of an entailment is **not logical negation**. Negative class assertion entailment, when available, is a different proof obligation. No business-law status, compliance, causal effect, optimality or tax amount is inferred by these checks.

## Knowledge and philosophy-of-science boundary

Following the guiding distinction between belief, testimony, evidence and knowledge in Jennifer Nagel, *Knowledge: A Very Short Introduction*, and between models, observations, competing theories and testing in Peter Godfrey-Smith, *Theory and Reality*: `SourceVersion` and `EvidenceAssessment` links remain separately attributed claims, not truth guarantees. A synthetic fiscal assertion cannot become a universal tax law; a policy appraisal cannot become an observed implemented policy; an institutional rule does not confer compliance or public authority by mere association.

Official framework distinctions preserved: IMF Government Finance Statistics Manual 2014 (government accounting and financing); OECD Revenue Statistics 2026 (statistical tax categorisation); HM Treasury Green Book/Magenta Book (UK appraisal/evaluation); FCA SUP 15 (scoped notification duties); Basel Core Principles 2024 (bank supervisory standards). These are contextual references, **not** globally applicable OWL axioms. No additional tax or banking regulatory rule is embedded by this acceptance patch.

Official primary entry points: <https://www.imf.org/en/data/statistics/government-finance-statistics-manual>; <https://www.oecd.org/en/publications/revenue-statistics-2026_a8a96038-en.html>; <https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026>; <https://handbook.fca.org.uk/handbook/sup15>; <https://www.bis.org/publications/202404-standards-core-principles-effective-banking-supervision>.

## Deferred shared reasoning goals

Conditional incidence under alternative elasticities; source-to-claim-to-evidence defeater chains; intertemporal fiscal reconciliation; jurisdiction/period rule application; truly held-out scientific-paper intake and KG-grounding metrics. These are **not** manufactured as PET acceptance results or forced into a larger tax-specific class hierarchy. They belong in the shared EFFO reasoning and epistemic programme after broad domain coverage.
