# Mathematical foundations: reference register

Status: Alpha 6, experimental. The references inform original EFFO definitions and modelling decisions; the ontology does not reproduce textbook passages. Chapter and section references are used rather than unreliable PDF page offsets. This register is not a claim of exhaustive textbook review.

| Reference | Relevant sections | EFFO connection | Status |
|---|---|---|---|
| Kenneth H. Rosen, *Discrete Mathematics and Its Applications*, 2025 release, McGraw Hill, ISBN 9781266191541 | §§1.1, 1.4–1.5, 2.1–2.3, 2.6 | Quantifiers, scope, sets, functions, matrices | Primary conceptual reference for Alpha 6 |
| Sheldon Axler, *Linear Algebra Done Right*, 4th ed., Springer, 2024, DOI 10.1007/978-3-031-41026-0 | Chapters 1–3 | Distinguish vectors from coordinate representations and linear maps from matrices | Conceptual foundation; typed linear algebra deferred |
| Walter Rudin, *Principles of Mathematical Analysis*, 3rd ed., McGraw-Hill, 1976, ISBN 9780070542358 | Chapters 1–7 | Scalar systems, functions, limits, calculus | Future analysis profile; supplied copy is unofficial retypesetting with changes, not a definitive edition |
| Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, Cambridge University Press, 2004, ISBN 0521833787 | §§2.1, 3.1, 4.1–4.2, 5.1–5.5 | Optimisation objectives, constraints, domains and optimality | Planned optimisation profile |
| George Casella and Roger L. Berger, *Statistical Inference*, 2nd ed., CRC Press reprint 2024 (original 2001), DOI 10.1201/9781003456285 | §§1.2–1.6, 2.2, chapters 3–10 | Random variables, distributions, parameters, estimators and inference | Planned probability/statistics profile |

The source files were supplied for consultation. The register uses their bibliographic and contents information; it does not certify every definition against the complete text. No textbook files or copied textbook illustrations belong in the public MIT repository.

## Design choices versus mathematics

* Distinguishing syntax from mathematical denotation and using named symbol declarations is an EFFO engineering choice. The use of scope and binding reflects standard predicate logic (Rosen §§1.4–1.5).
* Domain and codomain are recorded separately; the range/image is not assumed to equal the codomain (Rosen §2.3). The current validator checks metadata, not totality or functionality.
* A vector is not identified with a particular coordinate list, and a linear map is not identified with a particular matrix representation (Axler chapters 1–3). The corresponding basis and linear map profiles are not implemented yet.
* Structural equivalence under bound-variable renaming is not general mathematical equivalence. No OWL identity axiom follows from a matching expression key.
* OpenMath, Content MathML and QUDT remain interoperability candidates; no formal mapping is claimed here.

## Alpha 8 — bounded mathematical modelling profiles

Boyd and Vandenberghe (2004), sections 4.1–4.2, provide the reference topics for separating objective, decision variables and constraints. Casella and Berger (2024 reprint), sections 1.2, 1.4–1.6 and 2.2, provide the reference topics for probabilities, random variables, distributions and expectations; chapters 7–9 distinguish point estimation, hypothesis testing and interval estimation. These section references are grounded in the supplied contents and bibliographic pages. The finite exact-decimal representation, RDF structures and Python checks are original EFFO design choices; the references do not certify the implementation. Full source-text verification of each mathematical definition and broader interoperability remain outstanding.
