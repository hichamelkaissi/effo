# Specialised domain implementation catalogue

This is an implementation inventory, not a claim of stable release or mathematical theorem certification. The Phase 3.1 `domain-manifest.json` retains its original design-time meaning.

| Area | Current module families | Development stage |
|---|---|---|
| Microeconomics | Consumer choice, mathematical theory, production, uncertainty, general equilibrium, welfare and social choice | Alpha implementations |
| Game theory | Strategic interaction, epistemic games, information structures, signalling and screening, equilibrium refinements, global games | Alpha implementations |
| Epistemological evaluation | Cross-cutting model-relative assessment of conditional claims | Permanent development extension |
| Cross-domain integration | Versioned semantic alignment of compatible game-theory concepts | Phase 3.9 validation profile |
| Macroeconomics | National accounts, model revision, Solow, Ramsey and Diamond growth | Alpha implementations |
| Accounting | Ledger, recognition, reporting, reconciliation and digital interoperability | Alpha implementations |
| Statistics and econometrics | Data, estimation, inference, causal identification and empirical evaluation | Alpha implementations |
| Asset pricing | Payoffs, portfolios, mechanisms and intertemporal valuation | Alpha implementations |
| Financial networks and support | Topology, clearing, strategic repayment and contingent support | Alpha implementations |

**Verification boundaries.** The byte-pinned specialised profile is additive and does not retroactively modify the historical Alpha 11 foundation. The new Java reasoner gate separately checks the specialised closure using OWL 2 DL and HermiT. SHACL tests classify premise metadata but do not establish theorem truth, empirical validity, actual agent knowledge or a proof of an equilibrium.

## Epistemic interpretation

The conditional rule-application statuses describe **premise disposition in a stated model**, not the theorem's correctness: `assumptions-satisfied` requires explicit adoption of every registered premise; `assumptions-violated` requires at least one explicitly rejected registered premise; and `unresolved` requires an unassessed or unresolved premise and no rejected registered premise. Conflicting assessments of one premise invalidate the record. This three-way classification does not prove a conclusion.

A modelled participant's beliefs remain distinct from the beliefs of an actual economic agent. A candidate strategy or equilibrium remains distinct from its independently checked solution properties.
