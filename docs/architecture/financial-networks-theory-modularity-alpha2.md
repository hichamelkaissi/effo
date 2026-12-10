# EFFO financial-network theory independence: alpha.2 implementation

**Status:** development-only semantic refactor after the Phase 5 successful baseline
commit `773ef4a9325331d08d472c32807ab15864ba05a4` (GitHub validation #154).

This is an **OWL 2 DL ontology**, not a knowledge graph of observed banks.
The only new ABox-like content is synthetic data used in tests. No empirical
provenance, source authenticity, assertion or mathematical candidate becomes
an observed payment, enforceable obligation or real-world equilibrium.

## The reviewed semantic change

| Module | Direct import | Import closure (unique OWL files) |
|--|--|--:|
| Original financial-network consumer | financial-network-foundations | 13 |
| Topology and settlement | financial-network-foundations | 13 |
| Eisenberg–Noe clearing | financial-network-topology | 14 |
| Strategic repayment alpha.2 | financial-network-topology | 14 |

Historical specialised reasoning stays at **55 documents**; accounting remains
**23**. With both sibling theory modules, the inventory contains **61 documents**
and the 5 independent heads are historical specialised, accounting consumer,
financial-network consumer, EN clearing and strategic repayment. No old TBox
source outside Phase 5 was changed.

The alpha.1 strategic ontology imported EN and asserted that two classes of
model-specific candidates were disjoint. That coupling is not necessary to
represent either theory. In alpha.2, the two theories share the neutral topology
ontology, and only the strategic candidate's disjointness with `PaymentActivity`
remains. Removing an EN-specific disjointness **does not** claim model
equivalence or shared equilibrium; optional comparison will need an explicitly
reviewed mapping if ever required.

## Two opt-in SHACL profiles

1. **Structural**: `financial-network-strategic-structural.ttl` accepts partial
   and disputed descriptions. Optional links are checked for declared type
   and single-valued slots, where present. No specific shock law is required;
   no exact parameter coverage or complete best-response assessment is demanded.
   A partially specified case *conforms structurally* but is **not validated**
   as a model-complete equilibrium. Candidate/decision information classes must
   not simultaneously be typed as actual payment activities.
2. **Theory-complete**: existing `financial-network-strategic-repayment.ttl`
   checks the current El Kaissi reserve/best-response scenario, including
   strict assumption and parameter presence. It remains byte-for-byte
   unchanged and must be selected by callers who request complete evaluation.
   The exact-decimal checker remains restricted to its documented synthetic
   shock-law family; it cannot certify unsupported distributions.

Neither profile is imported into the OWL ontology. All earlier strict positive,
adversarial and numerical regression cases remain mandatory; they are neither
skipped nor softened. The structural profile adds *a separate valid use case*.

## Source versioning and release integrity

The prior `strategic-repayment/0.1.0-alpha.1` ontology source and original
Phase 5 manifest are archived byte-for-byte as text under
`docs/validation/archive/financial-networks-phase5/`. Their SHA-256 hashes
are rechecked by tests; the current source carries `0.1.0-alpha.2`, and the
active phase-5 governance record is updated accordingly. The Phase 4 source
and historical 55-ontology closure are untouched.

## Deliberate non-changes

- Do **not** make imported game-theory, accounting or Epistemic Guardian
  specialist modules mandatory just to claim cross-domain reuse.
- Do **not** replace source-qualified model candidates with asserted payments.
- Do **not** relax the complete-theory SHACL or exact-arithmetic checks.
- Do **not** generalise the current numeric checker to every strategic model.
- Do **not** treat the valid structure of an incomplete/disputed claim as
  independent verification of the claim.

## Future modularity work (not bundled)

Possible *optional* mappings to existing `GameStrategyProfile`,
`GameEquilibriumCandidate`, `GameBestResponseAssessment` should be reviewed
using competency questions rather than introduced as unconditional equivalent
classes. Future risk, liquidity or graphon models should import the shared
network layer, not a preferred clearing mechanism.
