# LE1 — Domain architecture and semantic reuse audit

## Boundary and intent

This phase establishes only a broad reusable *foundation* and a model-qualified bridge. It does not attempt to formalise all labour-economic theories, nor does it claim external evidence or new papers are automatically understood. Open-world representation, epistemic qualifications and reuse of EFFO foundations take priority over domain-specific taxonomic proliferation.

### Reuse map (verified against main branch on 14 December 2026)

| EFFO reusable term | LE1 purpose |
|---|---|
| `EconomicAgent`, `Person`, `Firm`, `Household` | Agents and units; do not reinvent Worker and Employer as rigid ontological persons |
| `EconomicRoleAssignment`, `EconomicRoleType`, `RoleType` | Scoped participant roles; new role-type *individuals* only |
| `EconomicActivity`, `ProductionActivity` | Distinguish realised work from descriptions |
| `Market`, `Context`, `TemporalContext` | Market scoping, institutions and dates |
| `InformationContent`, `Proposition`, `ModelSpecification` | Supply/demand predictions and observational classifications |
| `EvidenceItem`, existing epistemic modules | Evidence and qualification without truth promotion |

### Do not conflate

1. Work with employment **for pay or profit** under an ILO statistical standard.
2. A person with a stable Worker class; roles change across time and context.
3. A job opportunity or model solution with an actual hire.
4. A statistical status observation with an immutable fact about an individual.
5. Market-power **hypotheses** with universal properties of markets.
6. Claims about labour-market effects with identified causal effects.

### Competency questions (LE1 / later-phase extension)

- CQ1: Can productive unpaid work be represented without inferring formal employment? (LE1)
- CQ2: Can a single person participate in multiple engagements and roles in different contexts? (LE1)
- CQ3: Can employment status according to one statistical scheme be recorded without overwriting another? (LE1)
- CQ4: Can a model-specific labour-supply statement exist without an observed supply outcome? (LE1)
- CQ5: Can a monopsony hypothesis and a competitive-market hypothesis coexist as competing model claims? (LE1 representation; evaluation later)
- CQ6: Can a new paper propose a task-substitution mechanism whose claims and assumptions are represented without new hard-coded AI-specific axioms? (future unseen-paper evaluation)
- CQ7: Can causal claims about minimum wages distinguish identification evidence from assumptions? (future)
- CQ8: Can empirical labour indicators retain jurisdiction, survey and reference-period provenance? (LE1 representation; formal validation later)

### Primary uploaded sources consulted

- Pierre Cahuc, Stephane Carcillo and Andre Zylberberg, *Labor Economics*, second edition (MIT Press, 2014): labour supply and demand, imperfect competition, search/matching, policy and causal identification.
- George J. Borjas, *Labor Economics*, eighth edition (McGraw-Hill, 2020): supply/demand, labour mobility, wages, unions, discrimination and unemployment.
- Ronald G. Ehrenberg and Robert S. Smith, *Modern Labor Economics: Theory and Public Policy*, thirteenth edition (Routledge, 2018): labour definitions, frictions and labour policy.
- Alan Manning, *Monopsony in Motion: Imperfect Competition in Labor Markets* (Princeton University Press, 2003): frictions and wage-setting power, which LE1 treats as model-contingent rather than universal.
- Dustmann and Lemieux (eds.), *Handbook of Labor Economics* (2024): supplied EPUB was available; not exhaustively analysed in this LE1 patch.

### External policy/statistical standards

- ILO 19th ICLS (2013), *Resolution concerning statistics of work, employment and labour underutilization*: https://www.ilo.org/resource/resolution-concerning-statistics-work-employment-and-labour-0
- ILO 21st ICLS (2023), updated resolution/amendments: https://www.ilo.org/resource/resolution-concerning-statistics-work-employment-and-labour
- ILOSTAT employment definitions: https://www.ilo.org/resource/employment-1

These standards are source-specific *classification frameworks*, not ontology-wide truths. The Bank of England and Federal Reserve matter primarily for the later labour-macroeconomics and monetary-policy bridge; Basel is less directly relevant to the LE1 foundational semantics and should not be introduced gratuitously.

### Deferred to LE2 onward

Labour-leisure and home-production optimisation, wage and remuneration mechanisms, own-/cross-wage elasticities, dynamic demand, monopsony and job-search models, bargaining, human capital, matching equilibria, unemployment policy, technological change, migration, comparative institutions, quantitative measurement profiles, causal identification and full unseen-paper evaluations.

### Release and testing boundaries

The LE1 tests check bounded syntactic and structural contracts; they do **not** certify full OWL entailment or consistency under complete repository imports. Use existing modular testing conventions when integrating into CI. Keep publication `.htaccess` unchanged until planned release certification.
