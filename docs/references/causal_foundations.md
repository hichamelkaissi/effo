# Causal foundations

Pearl, J. (2009). *Causality: Models, Reasoning, and Inference*, 2nd ed. Cambridge University Press. ISBN 978-0-521-89560-6.

Reference basis: supplied second edition, sections 1.2.1 (graph structure and feedback), 1.3 and 1.3.1 (distinction between statistical and causal graphs, fixed interventions), particularly Figure 1.4 and accompanying discussion on printed p. 23. Alpha 9 implements only structural graph checks and deletion of incoming edges in the declared DAG profile, not the probability factorisation or mechanism invariance assumptions needed to calculate causal effects. Sections 1.4, 3, 5 and 7 are planned references for structural equations, identification, economic models and counterfactual semantics, respectively; their full technical results are not implemented or reviewed exhaustively in this increment.

The graph profile labels, RDF record design, uncertainty categories and validation boundaries are EFFO design choices rather than a reproduction of Pearl's taxonomy. No textbook passages or figures are included. The uncertainty taxonomy requires further scholarly review.
