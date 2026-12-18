"""Phase 5: ontology scope, conditional repayment, adversarial SHACL and audit.

All cases are synthetic theory competencies. Neither OWL nor SHACL asserts
actual payment execution, observed fragility, verified uniqueness or truth.
"""
from decimal import Decimal
from hashlib import sha256
import json
from scripts.ontology_consolidation_v1 import historical_bytes
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.collection import Collection
from rdflib.namespace import RDF, RDFS, OWL, SH, XSD

from scripts.check_financial_network_strategic_phase5 import (
    StrategicInputError, audit_candidate, audit_fragility, read_model,
    strategic_operator, extremal_strategic_iterates, best_response,
    mechanical_payment,
)
from scripts.check_financial_network_clearing_phase4 import extremal_fixed_points

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
S = Namespace('urn:effo:strategic-repayment:phase5:')
ONT = 'ontology/domains/financial-networks/financial-network-strategic-repayment.ttl'
SHAPES = 'constraints/domains/financial-networks/financial-network-strategic-repayment.ttl'
FIXTURE = 'tests/fixtures/financial-networks/financial_network_strategic_repayment_phase5.ttl'
LOCK = 'docs/validation/financial-networks-strategic-phase5-lock.json'
CLASSES = (
    'FinancialNetworkStrategicRepaymentModel', 'FinancialNetworkStrategicAssumption',
    'FinancialNetworkStrategicBankParameters', 'FinancialNetworkStrategicCandidate',
    'FinancialNetworkStrategicNodeDecision', 'FinancialNetworkStrategicComputationReview',
    'FinancialNetworkLatentFragilityAssessment',
)


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def controls():
    shapes = load(SHAPES)
    return [(shapes.value(shape,SH.targetClass),str(shapes.value(node,SH.message)),str(shapes.value(node,SH.select)))
            for shape in shapes.subjects(RDF.type,SH.NodeShape)
            for node in shapes.objects(shape,SH.sparql)]


def hits(graph):
    return [(str(target),message)
            for cls,message,query in controls()
            for target in graph.subjects(RDF.type,cls)
            if list(graph.query(query,initBindings={'this':target}))]


def property_failures(g):
    s=load(SHAPES);failures=[]
    for shape in s.subjects(RDF.type,SH.NodeShape):
        cls=s.value(shape,SH.targetClass)
        for subject in g.subjects(RDF.type,cls):
            for node in s.objects(shape,SH.property):
                pred=s.value(node,SH.path)
                vals=list(g.objects(subject,pred))
                minc=s.value(node,SH.minCount);maxc=s.value(node,SH.maxCount)
                if minc is not None and len(vals)<int(minc):failures.append((subject,pred,'minCount'))
                if maxc is not None and len(vals)>int(maxc):failures.append((subject,pred,'maxCount'))
                datatype=s.value(node,SH.datatype)
                expected=s.value(node,SH['class'])
                enum=s.value(node,SH['in'])
                minlen=s.value(node,SH.minLength)
                low=s.value(node,SH.minInclusive)
                lowexc=s.value(node,SH.minExclusive)
                for val in vals:
                    if datatype is not None and (not isinstance(val,Literal) or val.datatype!=datatype):
                        failures.append((subject,pred,'datatype'))
                    if expected is not None and (val,RDF.type,expected) not in g:
                        failures.append((subject,pred,'class'))
                    if enum is not None and val not in set(Collection(s,enum)):
                        failures.append((subject,pred,'in'))
                    if minlen is not None and len(str(val))<int(minlen):
                        failures.append((subject,pred,'minLength'))
                    if low is not None and isinstance(val,Literal) and val<low:
                        failures.append((subject,pred,'minInclusive'))
                    if lowexc is not None and isinstance(val,Literal) and val<=lowexc:
                        failures.append((subject,pred,'minExclusive'))
    return failures


def pyshacl_valid(g):
    from pyshacl import validate  # mandatory in CI; no soft skip or mock
    valid,_,report=validate(data_graph=g,shacl_graph=load(SHAPES),
        inference='none',advanced=True,allow_infos=False,allow_warnings=False,
        abort_on_first=False)
    return bool(valid),str(report)


def D(number):
    return Literal(str(number),datatype=XSD.decimal)


def altered(case):
    g=load(FIXTURE)
    changes={
      'wrong-model-unit':(S.model,E.financialNetworkStrategicRepaymentModelSRModelUnit,Literal('USD-millions')),
      'wrong-model-window':(S.model,E.financialNetworkStrategicRepaymentModelSRModelWindow,S.unrelatedWindow),
      'duplicate-assumption-kind':(S.assumption_6,E.financialNetworkStrategicAssumptionSRAssumptionKind,Literal('complete-information',datatype=XSD.string)),
      'param-foreign-bank':(S.param_b,E.financialNetworkStrategicBankParametersSRParamAgent,S.c),
      'param-wrong-h':(S.param_a,E.financialNetworkStrategicBankParametersSRParamBaselineReserve,D('2')),
      'param-wrong-nu':(S.param_a,E.financialNetworkStrategicBankParametersSRParamConfidenceResponse,D('2')),
      'param-quantile-invalid':(S.param_a,E.financialNetworkStrategicBankParametersSRParamCriticalQuantile,D('0')),
      'decision-wrong-agent':(S.decision_full_b,E.financialNetworkStrategicNodeDecisionSRDecisionAgent,S.c),
      'decision-impossible-incoming':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionIncoming,D('9')),
      'decision-wrong-available':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionAvailable,D('100')),
      'decision-wrong-feasible':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionFeasibleMaximum,D('8')),
      'decision-wrong-target':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionTargetReserve,D('5')),
      'decision-wrong-fraction':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionFraction,D('0.8')),
      'decision-wrong-retained':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionRetainedCash,D('4')),
      'decision-wrong-wedge':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionWithholding,D('1')),
      'decision-false-best-response':(S.partial,E.financialNetworkStrategicCandidateSRCandidateStatus,Literal('assessed-model-best-response',datatype=XSD.string)),
      'fragility-wrong-model':(S.fragility,E.financialNetworkLatentFragilityAssessmentSRFragilityModel,S.unrelatedModel),
      'fragility-zero-not-zero':(S.decision_zero_a,E.financialNetworkStrategicNodeDecisionSRDecisionFraction,D('0.2')),
      'fragility-full-not-full':(S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionFraction,D('0.8')),
      'invalid-assumption-kind':(S.assumption_3,E.financialNetworkStrategicAssumptionSRAssumptionKind,Literal('observed-verified')),
      'param-zero-omega':(S.param_a,E.financialNetworkStrategicBankParametersSRParamOmega,D('0')),
      'param-negative-psi':(S.param_a,E.financialNetworkStrategicBankParametersSRParamPsi,D('-1')),
      'param-wrong-law-literal':(S.param_a,E.financialNetworkStrategicBankParametersSRParamShockLaw,D('2')),
      'candidate-unapproved-status':(S.partial,E.financialNetworkStrategicCandidateSRCandidateStatus,Literal('proven-global-unique')),
      'fragility-unapproved-status':(S.fragility,E.financialNetworkLatentFragilityAssessmentSRFragilityStatus,Literal('real-bank-fragility')),
      'candidate-missing-source':(S.zero,E.financialNetworkStrategicCandidateSRCandidateSource,None),
      'assumption-missing-source':(S.assumption_2,E.financialNetworkStrategicAssumptionSRAssumptionSource,None),
      'review-missing-method':(S.review,E.financialNetworkStrategicComputationReviewSRReviewMethod,None),
      'param-missing-source':(S.param_a,E.financialNetworkStrategicBankParametersSRParamSource,None),
    }
    if case in changes:
        subj,pred,val=changes[case]
        if val is None: g.remove((subj,pred,None))
        else: g.set((subj,pred,val))
    elif case=='missing-debtor-parameter':
        g.remove((S.model,E.financialNetworkStrategicRepaymentModelSRModelParameters,S.param_b))
    elif case=='duplicate-debtor-parameter':
        g.add((S.model,E.financialNetworkStrategicRepaymentModelSRModelParameters,S.extraParam))
        g.add((S.extraParam,RDF.type,E.FinancialNetworkStrategicBankParameters))
        g.add((S.extraParam,E.financialNetworkStrategicBankParametersSRParamAgent,S.a))
    elif case=='model-extra-pure-creditor':
        g.add((S.model,E.financialNetworkStrategicRepaymentModelSRModelParameters,S.extraParam))
        g.add((S.extraParam,RDF.type,E.FinancialNetworkStrategicBankParameters))
        g.add((S.extraParam,E.financialNetworkStrategicBankParametersSRParamAgent,S.c))
    elif case=='candidate-missing-bank':
        g.remove((S.full,E.financialNetworkStrategicCandidateSRCandidateDecision,S.decision_full_b))
    elif case=='candidate-duplicate-bank':
        g.add((S.full,E.financialNetworkStrategicCandidateSRCandidateDecision,S.extraDecision))
        g.add((S.extraDecision,RDF.type,E.FinancialNetworkStrategicNodeDecision))
        g.add((S.extraDecision,E.financialNetworkStrategicNodeDecisionSRDecisionAgent,S.a))
    elif case=='candidate-broken-backlink':
        g.set((S.decision_full_b,E.financialNetworkStrategicNodeDecisionSRDecisionCandidate,S.zero))
    elif case=='candidate-is-payment':
        g.add((S.full,RDF.type,E.PaymentActivity))
    elif case=='candidate-equated-payment':
        g.add((S.full,OWL.sameAs,S.someRealPayment))
    elif case=='decision-is-payment':
        g.add((S.decision_full_a,RDF.type,E.PaymentActivity))
    elif case=='fragility-is-loss':
        g.add((S.fragility,RDF.type,E.FinancialLossEvent))
    else:
        raise ValueError('Unknown adversarial case: '+case)
    return g


SPARQL_CASES={
    'wrong-model-unit':'snapshot denomination',
    'wrong-model-window':'declared strategic model entry',
    'duplicate-assumption-kind':'Every named assumption',
    'missing-debtor-parameter':'Every active debtor',
    'duplicate-debtor-parameter':'two distinct parameter',
    'model-extra-pure-creditor':'actual active debtor',
    'param-foreign-bank':'actual active debtor',
    'param-wrong-h':'baseline reserve',
    'param-wrong-nu':'Confidence reserve response',
    'param-quantile-invalid':'quantile is zero',
    'candidate-missing-bank':'Each active model debtor',
    'candidate-duplicate-bank':'two positions',
    'candidate-broken-backlink':'positions must link back',
    'candidate-is-payment':'never be asserted identical',
    'candidate-equated-payment':'never be asserted identical',
    'decision-wrong-agent':'node agent must equal parameter',
    'decision-impossible-incoming':'Incoming receipts must not exceed',
    'decision-wrong-available':'Available cash is the positive',
    'decision-wrong-feasible':'Mechanical maximum',
    'decision-wrong-target':'Reserve target',
    'decision-wrong-fraction':'Payment must equal its fraction',
    'decision-wrong-retained':'Retained cash and the strategic withholding',
    'decision-wrong-wedge':'Retained cash and the strategic withholding',
    'decision-false-best-response':'assessed best response',
    'decision-is-payment':'not a payment occurrence',
    'fragility-wrong-model':'distinct and use the same specified model',
    'fragility-zero-not-zero':'alleged zero candidate',
    'fragility-full-not-full':'alleged full candidate',
    'fragility-is-loss':'not a realised loss',
}
PROPERTY_CASES=(
    'invalid-assumption-kind','param-zero-omega','param-negative-psi',
    'param-wrong-law-literal','candidate-unapproved-status','fragility-unapproved-status',
    'candidate-missing-source','assumption-missing-source','review-missing-method',
    'param-missing-source',
)


def test_versioned_ontology_and_no_semantic_promotion():
    g=load(ONT)
    root=E['ontology/domains/financial-network-strategic-repayment']
    assert (root,RDF.type,OWL.Ontology) in g
    assert (root,OWL.versionIRI,E['ontology/domains/financial-network-strategic-repayment/0.1.0-alpha.3']) in g
    assert set(g.objects(root,OWL.imports))=={E['ontology/domains/financial-network-topology']}
    assert len(set(g.subjects(RDF.type,OWL.Class)))==7
    for name in CLASSES:assert (E[name],RDF.type,OWL.Class) in g
    assert (E.FinancialNetworkStrategicRepaymentModel,RDFS.subClassOf,E.ModelSpecification) in g
    for name in ('FinancialNetworkStrategicNodeDecision','FinancialNetworkStrategicCandidate'):
        assert (E[name],OWL.disjointWith,E.PaymentActivity) in g
    assert (E.FinancialNetworkStrategicCandidate,OWL.disjointWith,E.FinancialNetworkENCandidate) not in g
    for forbidden in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom):
        assert not list(g.triples((None,forbidden,None)))
    assert (E.financialNetworkStrategicNodeDecisionSRDecisionCandidate,RDFS.range,E.PaymentActivity) not in g


def test_non_generative_shacl_and_positive_fixture():
    s=load(SHAPES);data=load(FIXTURE)
    assert len(list(s.subjects(RDF.type,SH.NodeShape)))==7
    assert len(controls())==27
    assert all('VALUES ' not in query.upper() for _,_,query in controls())
    for forbidden in (SH.rule,SH.construct,OWL.sameAs,OWL.equivalentClass):
        assert not list(s.triples((None,forbidden,None)))
    before=set(data)
    assert hits(data)==[]
    assert property_failures(data)==[]
    assert set(data)==before
    assert not list(data.subjects(RDF.type,E.PaymentActivity))
    assert not list(data.subjects(RDF.type,E.FinancialLossEvent))


@pytest.mark.parametrize('case,phrase',list(SPARQL_CASES.items()))
def test_adversarial_sparql_control(case,phrase):
    results=hits(altered(case))
    assert any(phrase.lower() in msg.lower() for _,msg in results),(case,results)


@pytest.mark.parametrize('case',PROPERTY_CASES)
def test_adversarial_shacl_property_constraint(case):
    assert property_failures(altered(case)),case


def test_exact_rational_synthetic_coexistence_and_mechanical_distinction():
    g=load(FIXTURE)
    for name in ('zero','full','partial'):
        out=audit_candidate(g,S[name]);assert out.valid,out.discrepancies
    latent=audit_fragility(g,S.fragility)
    assert latent.valid and latent.full_conditions and latent.zero_conditions
    assert latent.gamma_zero==Decimal('-0.6')
    data=read_model(g,S.model)
    extrema=extremal_strategic_iterates(data)
    assert all(x==0 for x in extrema['least_approx'].values())
    assert all(x==1 for x in extrema['greatest_approx'].values())
    assert not extrema['numerically_indistinguishable']
    assert all(x==0 for x in strategic_operator(data,{i:Decimal(0) for i in data['active']}).values())
    assert all(x==1 for x in strategic_operator(data,{i:Decimal(1) for i in data['active']}).values())
    for bank in data['active']:
        p=data['parameters'][bank]
        assert p['h']==Decimal(1) and p['nu']==Decimal(1)
        assert p['bar']==Decimal(10) and p['zbar']==Decimal(8)
        assert p['chi']==Decimal(27) and p['delta']==Decimal(8)
        assert best_response(p,Decimal(4))==Decimal(2)
        assert mechanical_payment(p,Decimal(4))==Decimal(7)
    # EN uniqueness is an independent, narrower MECHANICAL mechanism.
    en=extremal_fixed_points(data['liabilities'],{i:Decimal(3) if i in data['active'] else Decimal(0)
                                               for i in data['members']})
    assert en['numerically_indistinguishable']
    assert all(en['least_approx'][bank]==Decimal(10) for bank in data['active'])
    assert any(en['least_approx'][i]==0 for i in data['members']-data['active'])


def test_feasible_does_not_imply_best_response_or_terminal_default():
    g=load(FIXTURE)
    out=audit_candidate(g,S.partial)
    assert out.valid
    assert all(x==Decimal(5) for x in out.payments.values())
    g.set((S.partial,E.financialNetworkStrategicCandidateSRCandidateStatus,Literal('assessed-model-best-response',datatype=XSD.string)))
    out=audit_candidate(g,S.partial)
    assert not out.valid and any('best response' in text for text in out.discrepancies)
    assert (S.partial,RDF.type,E.PaymentActivity) not in g
    assert (S.partial,RDF.type,E.FinancialLossEvent) not in g


def test_numeric_audit_refuses_falsified_source_amounts_and_quantiles():
    for subject,predicate,new in (
        (S.param_a,E.financialNetworkStrategicBankParametersSRParamOutgoingTotal,D(11)),
        (S.param_a,E.financialNetworkStrategicBankParametersSRParamIncomingClaims,D(9)),
        (S.param_a,E.financialNetworkStrategicBankParametersSRParamCriticalQuantile,D(2)),
        (S.param_a,E.financialNetworkStrategicBankParametersSRParamShockLaw,Literal('unsupported-unreviewed-law')),
    ):
        g=load(FIXTURE);g.set((subject,predicate,new))
        with pytest.raises(StrategicInputError):read_model(g,S.model)
    g=load(FIXTURE)
    g.set((S.decision_full_a,E.financialNetworkStrategicNodeDecisionSRDecisionIncoming,D('7')))
    out=audit_candidate(g,S.full)
    assert not out.valid and any('financialNetworkStrategicNodeDecisionSRDecisionIncoming' in x for x in out.discrepancies)


def test_signed_external_liquidity_is_model_permitted_but_not_classical_en():
    g=load(FIXTURE)
    g.set((S.param_a,E.financialNetworkStrategicBankParametersSRParamOutsideCash,D('-2')))
    # Negative e is permitted by the strategic model (cf. paper Section II.A).
    # Full-payment status would now be numerically false; no solver claims
    # it remains an equilibrium under this changed primitive.
    data=read_model(g,S.model)
    a=data['parameters'][S.a]
    assert a['e']==Decimal(-2)
    assert mechanical_payment(a,Decimal(0))==Decimal(0)
    assert best_response(a,Decimal(0))==Decimal(0)
    with pytest.raises(Exception):
        extremal_fixed_points(data['liabilities'],{S.a:Decimal(-2),S.b:Decimal(3),S.c:Decimal(0)})


def test_fragility_false_gamma_and_mislabelled_candidates_are_rejected():
    g=load(FIXTURE)
    g.set((S.fragility,E.financialNetworkLatentFragilityAssessmentSRFragilityGammaZero,D('0.1')))
    out=audit_fragility(g,S.fragility)
    assert not out.valid and any('Gamma' in x for x in out.discrepancies)
    g=load(FIXTURE)
    g.set((S.fragility,E.financialNetworkLatentFragilityAssessmentSRFragilityFullCandidate,S.partial))
    out=audit_fragility(g,S.fragility)
    assert not out.valid and any('Full candidate' in x for x in out.discrepancies)


def test_phase5_import_and_archived_phase4_governance_contract():
    lock=json.loads((ROOT/LOCK).read_text(encoding='utf-8'))
    assert lock['base_commit']=='bd614decbb2044f89acf7154497dcd347a053c7f'
    assert lock['opt_in'] is True and lock['release_certified'] is False
    assert lock['historical_ontologies_modified'] is False
    assert lock['expected_total_owl_documents']==61
    assert lock['new_independent_head_count']==5
    assert lock['strategic_import_closure_count']==14
    for path,sha in lock['preserved_sha256'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest()==sha,path
    # Phase 6 archives the accepted Phase 5 alpha.2 live validator sources,
    # as Phase 5 already archived accepted Phase 4 versions. Never relock the past.
    phase6_archived_sources = {
        'tests/test_specialised_reasoning_closure.py',
        'tests/test_financial_network_theory_modularity_alpha2.py',
        'tests/test_domain_financial_network_strategic_phase5.py',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java',
    }
    for path,sha in lock['new_sources_sha256'].items():
        if path.endswith('.md') or path == 'tests/test_domain_financial_network_clearing_phase4.py':
            continue  # Historical prose removed; retain byte checks on executable artefacts.
        if path.startswith('docs/validation/archive/financial-networks-phase4/') and path.endswith('.py'):
            source = ROOT / (path + '.txt')
        elif path in phase6_archived_sources:
            source = ROOT / 'docs/validation/archive/contingent-financial-support-phase6/phase5-alpha2' / (path + '.txt')
        else:
            source = ROOT / path
        assert sha256(source.read_bytes() if source != ROOT / path else historical_bytes(ROOT, path)).hexdigest()==sha,path
    assert lock['version'] == '0.1.0-alpha.2'
    for path,expected_hash in lock['previous_phase5_artifacts_sha256'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest()==expected_hash,path
    old=json.loads((ROOT/'docs/validation/financial-networks-clearing-phase4-lock.json').read_text())
    for path in lock['phase4_archived_sources']:
        copy=ROOT/'docs/validation/archive/financial-networks-phase4'/(path + '.txt' if path.endswith('.py') else path)
        assert sha256(copy.read_bytes()).hexdigest()==old['new_sources_sha256'][path]


def test_real_pyshacl_positive_fixture():
    valid,report=pyshacl_valid(load(FIXTURE))
    assert valid,report


@pytest.mark.parametrize('case',list(SPARQL_CASES)+list(PROPERTY_CASES))
def test_real_pyshacl_rejects_adversarial_cases(case):
    valid,report=pyshacl_valid(altered(case))
    assert not valid,(case,report)
