# Specialised OWL reasoning profile: complete-union validation

The full-specialised reasoning profile (`ontology/profiles/effo-full-specialised-reasoning.ttl`) is an import-only aggregation of the previously published EFFO ontology modules. Historical module contents and their version locks remain immutable.

## Why the union matters

The early `epistemic-evaluation` module refers to `EvidenceItem`, `ModelSpecification` and `SourceVersion` as object-property ranges. These classes are declared in `ontology/foundations/context.ttl`, which is part of the full specialised import closure but not part of the old epistemic extension's *own* import closure. OWLAPI's per-import profile inspection consequently flags those class usages as undeclared when invoked directly against the aggregate importing ontology.

For the **complete combined profile**, the Java validator:

1. Inventories local ontology documents, resolves imports offline and rejects duplicate ontology IRIs.
2. Requires a single aggregate head and a complete import closure covering the ontology inventory.
3. Constructs a transient ontology containing the union of *all* imported OWL axioms (including declarations).
4. Runs the unmodified `OWL2DLProfile` checker on that transient union, failing on **any** remaining profile violation.
5. Uses HermiT on the actual imported aggregation to check consistency, satisfiability of all named classes, and the existing game-theory alignment entailments.

This is an **aggregate profile** guarantee, not an assertion that each archived module is independently OWL 2 DL compliant when loaded without its wider dependencies. It does not infer truth from cited evidence or upgrade any epistemic claim.

The preferable long-term way to make a future epistemic-evaluation module independently self-contained is to publish a **new, explicitly versioned** extension with a direct dependency on context, rather than rewriting existing pinned versions. The current repair preserves those historical published modules.
