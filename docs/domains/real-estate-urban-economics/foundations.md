# Real estate and urban economics foundations

Overlay this archive at the root of EFFO main commit d868d3cadead9fcf023c3afca34d9cca1a97d986. Import `https://w3id.org/effo/ontology/domains/real-estate-urban-economics-foundations` explicitly and resolve dependencies locally. This opt-in module does not update W3ID or existing global profiles. The package includes an updated historical migration test; do not overwrite a changed upstream version without checking the patch.

Land and physical structures are separate from legal rights, titles, tenancies and valuations. Land use and spatial interaction accounts may describe observed, disputed, hypothetical or modelled situations, and do not themselves establish occurrence, permission or causal validity. Existing `EconomicResource`, `ResourceEntitlement`, `EconomicRight`, `ResourceHoldingRecord`, `Market`, `ModelSpecification` and epistemic generalisation vocabulary remain available where their semantics fit. No land area is automatically classified as an owned resource or economic asset. Existing development-economics land-access and urbanisation assessments should be reused for their respective scoped questions.

Source basis: Brueckner, *Lectures on Urban Economics* (2011), introductory discussion and contents; O'Sullivan, *Urban Economics* (2012); Town and Country Planning Act 1990 section 55 and Land Registration Act 2002. The legal documents concern specific jurisdictional settings, not universal definitions or automatic applicability. The philosophy references guide separation of propositions, models, evidence and events.

Historical compatibility: `tests/test_vocabulary_removal_round_two.py` retains the global retired-term scan and replacement checks while keeping the original migration inventory count scoped to its pre-existing domains. The included test is based on the exact commit above; review differences before replacing a newer file.

Validation: run the included domain tests and full repository Python/SHACL and OWL workflows in the actual checkout. The authored example is not a blinded evaluation on unseen papers. Independent generalisation testing and full GitHub Actions validation are outstanding.
