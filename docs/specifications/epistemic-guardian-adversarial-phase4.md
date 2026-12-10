# Phase 4 — institutional authority, systemic-risk scepticism and adversarial validation

**Status:** executable synthetic regression scenarios; not an empirical analysis, a certification of institutional facts, or release approval.

## Goal

Distinguish five non-interchangeable objects of study:

1. **Source authenticity:** a genuine publication or an authenticated record;
2. **Attribution:** what that source actually claims, within its authority;
3. **Reliance:** a bank's or other agent's recorded decision to use that claim;
4. **Inferential warrant:** an explicitly stated, challengeable argument from particular premises and evidence to a conclusion; and
5. **Economic truth:** the actual resilience, repayment performance, solvency or outcome, which none of the preceding four automatically establishes.

The synthetic test case represents a genuine low-documentation-loan policy announcement, a genuinely reported bank loan book, and a genuinely published favourable rating. The record can authenticate *all three*. The purported conclusion that the financial system is safe remains unresolved. This is not a claim that any historical government implemented such a policy, or that any named bank or agency did so.

## Two distinct ingestion contexts

**Routine verified-source workflow:** An application may accept the authenticated *transaction record* as an authoritative statement about the recording act, subject to the application's trust and operating assumptions. That limited acceptance cannot be silently upgraded into a proposition about the underlying economic exposure, current market valuation, repayment or future resilience.

**Systemic-risk / institutional failure analysis:** An authentic legal act, a bank's accurate report of what it recorded and a correctly attributed rating can all be misleading as evidence of systemic safety. This is the intentionally sceptical scenario. A credit rating may depend on the same loan-level data and model assumptions as bank reporting. Counting those documents as independent confirmations is unjustified without a separate independence assessment. Recorded reliance can explain the propagation of beliefs even where the belief is wrong.

## Executable controls

- Two typed, source-attributed Turtle fixtures: a three-institution policy/bank/rating chain and opposed source opinions about an economic pool.
- Positive real pySHACL validation of both fixtures using the existing Guardian constraint graph, with no replacement or permissive fallback validator.
- Seventeen mutation tests that must be **rejected** by real pySHACL, covering authentication scope, source/provenance mismatches, claim-proposition boundaries, unsupported inference, invalid evidence placeholders, current support without a warrant, corrupt belief revisions and malformed reliance records.
- Bounded OWL-RL inference with a **positive entailment control** and negative entailment checks verifying that source-scoped policy and rating assertions are not promoted to the systemic-safety proposition.
- Explicit evidence-dependence identifiers and preservation of the earlier, superseded, supported disposition beside the currently unresolved disposition.

The challenge from correlated evidence is represented, but the existing Guardian shapes do **not** prove evidence independence or adequacy. Likewise, the apparently opposed English sentences are attributed propositions; their labels do not alone formalise logical negation. These limitations are deliberate and documented, not falsely passed as stronger tests.

## Compatibility and acceptance boundary

No production OWL, SHACL constraints, class or property IRIs, historical locks, CI dependency pins or unified-evidence requirements are changed. The fixture examples are hypothetical and make no actual economic-performance assertion. The new tests are mandatory under the existing full-suite runner; a missing pySHACL or owlrl dependency is a failure, not a skip.

The formal result is **bounded semantic non-promotion under tested rule systems**, not proof of objective truth, causal inference, external source reliability or financial stability. EFFO's existing OWL/HermiT acceptance checks and strict same-run unified evidence remain necessary.

## Follow-on architectural question

A further, separately reviewed optional profile could make epistemic defeaters and conflicting source dependencies first-class validation policies. Such a profile must not equate weak evidence with falsehood, nor grant objective truth to a claim because it passes SHACL. It should be tested with opposing evidence, correlated rating processes, stale publications, withdrawn methods and changing financial conditions before any release decision.
