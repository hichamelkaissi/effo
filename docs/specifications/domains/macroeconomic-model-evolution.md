# Model identity, revisions and open-ended theory formation

An EFFO economic model is a **versioned specification**, not an immutable textbook family. A published paper may modify a hypothesis, production function, expectation rule, agent, budget constraint, proof technique or equilibrium concept. The revision is a relationship between two models, with independent source attribution, **not** an assertion that the new specification inherits all properties or theorems of the older one.

New theories need not have a textbook family. For a macroeconomic model, a previously unknown family can be declared as a new individual of the open `MacroeconomicModelFamily` class. A model may belong to more than two families. A novel theory can also be entered simply as `ModelSpecification`, with a versioned source and a separate `EconomicNovelModelRegistration`; the evolution vocabulary places no mandatory family requirement on this wider base class.

Model lineage supports assumptions and equations being added, removed, relaxed, strengthened, replaced or retained. If a paper changes an assumption, EFFO requires a new, model-indexed assessment before applying a theorem or empirical interpretation from the original model. `EconomicModelChangeImpact` records its currently qualified state, including **unresolved**; recording a supported status alone does not constitute a mathematical proof. `EconomicModelEquivalenceAssessment` is also explicitly separate from version lineage.

The prior macroeconomic models' SHACL family cardinality cap of two has been removed in the new phase; this is the only modification to the previous macroeconomic SHACL constraints. The old ontology modules and their hash-locked profiles are unchanged.
