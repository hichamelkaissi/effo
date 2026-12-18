"""LE5 structural competencies: precise conclusions, preservation of epistemic boundaries."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, RDF, RDFS, OWL, Namespace, URIRef
from rdflib.collection import Collection
E=Namespace('https://w3id.org/effo/')
D='https://w3id.org/effo/ontology/domains/'
ROOT=Path(__file__).resolve().parents[3]
B=ROOT/'ontology/domains/labour-economics'
NEW=['labour-economics-macro','labour-economics-econometrics','labour-economics-policy-evaluation','labour-economics-epistemic-transfer','labour-economics-le5']
@pytest.fixture(scope='module')
def graphs():return {n:Graph().parse(B/(n+'.ttl'),format='turtle') for n in NEW}
def test_ontologies_and_version_iris(graphs):
    for n,g in graphs.items():
        u=URIRef(D+n)
        assert (u,RDF.type,OWL.Ontology) in g
        assert (u,OWL.versionIRI,migrated_version(ROOT, D+n+'/0.1.0-alpha.1')) in g
        assert list(g.objects(u,OWL.imports))
def test_le5_import_chain(graphs):
    assert (URIRef(D+'labour-economics-le5'),OWL.imports,URIRef(D+'labour-economics-epistemic-transfer')) in graphs['labour-economics-le5']
    assert (URIRef(D+'labour-economics-macro'),OWL.imports,URIRef(D+'labour-economics-le4')) in graphs['labour-economics-macro']
def test_referenced_domain_imports_resolve(graphs):
    local={p.stem for p in B.glob('*.ttl')}
    # LE1-LE4 must be present in the target repository. In an isolated LE5 patch
    # we verify imports to LE5 files and the declared LE4 interface separately.
    assert 'labour-economics-le5' in local
    for n,g in graphs.items():
        for obj in g.objects(URIRef(D+n),OWL.imports):
            v=str(obj)[len(D):]
            if v in NEW:assert v in local
            elif v.startswith('labour-economics-'):assert v=='labour-economics-le4' or v in {'labour-economics-institutions','labour-economics-structural-change'}
def test_terms_defined_and_scoped(graphs):
    for n,g in graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty):
            for term in g.subjects(RDF.type,kind):
                assert (term,RDFS.label,None) in g,(n,term)
                assert (term,RDFS.comment,None) in g,(n,term)
                if kind==OWL.ObjectProperty:
                    assert (term,RDFS.domain,None) in g,(n,term)
                    assert (term,RDFS.range,None) in g,(n,term)
def test_new_identifiers_unique(graphs):
    seen=set()
    for n,g in graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty):
            for term in g.subjects(RDF.type,kind):
                assert term not in seen,(n,term)
                seen.add(term)
def test_no_collision_with_prior_labour_modules(graphs):
    prior=set()
    for f in B.glob('*.ttl'):
        if f.stem in NEW:continue
        g=Graph().parse(f,format='turtle')
        for kind in (OWL.Class,OWL.ObjectProperty):prior.update(g.subjects(RDF.type,kind))
    if not prior:pytest.skip('requires earlier domain modules; validated in integration staging')
    for n,g in graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty):
            assert not prior.intersection(g.subjects(RDF.type,kind)),n
def test_no_unqualified_prediction_to_observation(graphs):
    g=graphs['labour-economics-macro']
    assert (E.MacroLabourForecast,OWL.disjointWith,E.LabourWorkActivity) in g
    assert (E.MaximumEmploymentAssessment,OWL.disjointWith,E.LabourWorkActivity) in g
    assert (E.macroForecastClaim,RDFS.range,E.Proposition) in g
def test_estimate_not_estimand_and_not_event(graphs):
    g=graphs['labour-economics-econometrics']
    assert (E.LabourCausalEstimandSpecification,OWL.disjointWith,E.LabourEstimateRecord) in g
    assert (E.LabourEstimateRecord,OWL.disjointWith,E.LabourWorkActivity) in g
    assert (E.labourEstimateEstimand,RDFS.range,E.LabourCausalEstimandSpecification) in g
def test_identification_not_automatically_satisfied(graphs):
    g=graphs['labour-economics-econometrics']
    assert (E.LabourIdentificationAssumption,RDFS.subClassOf,E.Proposition) in g
    assert (E.labourIdentificationEvidence,RDFS.range,E.EvidenceItem) in g
    assert not list(g.triples((E.LabourIdentificationAssessment,OWL.equivalentClass,None)))
def test_policy_counterfactual_not_implementation(graphs):
    g=graphs['labour-economics-policy-evaluation']
    assert (E.LabourPolicyCounterfactualScenario,OWL.disjointWith,E.LabourPolicyImplementationEpisode) in g
    assert (E.policyEffectStudy,RDFS.range,E.LabourResearchDesign) in g
def test_candidate_cannot_be_promoted_to_truth(graphs):
    g=graphs['labour-economics-epistemic-transfer']
    for p in (E.labourCandidateSource,E.labourCandidateTarget,E.labourCandidateBridge):
        assert (p,RDFS.range,E.Proposition) in g
    assert (E.LabourUnseenClaimIntake,OWL.disjointWith,E.LabourWorkActivity) in g
    evaluation = Graph().parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    assert (E.transferEvaluationClaim,RDFS.range,E.Proposition) in evaluation
    assert not list(evaluation.triples((E.transferEvaluationClaim,OWL.propertyChainAxiom,None)))
def test_safe_property_chain(graphs):
    g=graphs['labour-economics-epistemic-transfer']
    node=g.value(E.labourInferenceApplicationTarget,OWL.propertyChainAxiom)
    assert node is not None
    assert list(Collection(g,node))==[E.labourInferenceApplicationCandidate,E.labourCandidateTarget]
def test_positive_negative_chain_inference(graphs):
    g=graphs['labour-economics-epistemic-transfer']
    p,q=list(Collection(g,g.value(E.labourInferenceApplicationTarget,OWL.propertyChainAxiom)))
    x=Namespace('https://example.org/le5/')
    data=Graph();data.add((x.application,p,x.candidate));data.add((x.candidate,q,x.target))
    data.add((x.other,p,x.other_candidate))
    inferred={(s,E.labourInferenceApplicationTarget,o) for s,_,mid in data.triples((None,p,None)) for _,__,o in data.triples((mid,q,None))}
    assert (x.application,E.labourInferenceApplicationTarget,x.target) in inferred
    assert not any(s==x.other for s,_,_ in inferred)
    assert (x.target,RDF.type,E.LabourWorkActivity) not in inferred
    # Property range entails the target is a Proposition, not that it is true.
def test_source_provenance_for_unseen_claim(graphs):
    g=graphs['labour-economics-epistemic-transfer']
    assert (E.labourUnseenClaimSource,RDFS.range,E.SourceVersion) in g
    assert (E.labourUnseenClaimProposition,RDFS.range,E.Proposition) in g
def test_policy_regulatory_reuse(graphs):
    g=graphs['labour-economics-policy-evaluation']
    assert (E.policyEvaluationIntervention,RDFS.range,E.LabourPolicyInterventionDescription) in g
    assert (E.policyImplementationReference,RDFS.range,E.LabourPolicyInterventionDescription) in g
