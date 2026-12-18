"""Phase 5 exact-decimal audit of constructed, model-scoped strategic repayment.

Not an ontology reasoner, a settlement engine, a calibration method, a legal
assessment, an empirical validation, or a proof of model uniqueness.

The illustrative shock law currently checked analytically here is a Lomax
survival function with shape=3, scale=2. Other reported shock laws require a
separate numerical implementation and cannot silently pass this auditor.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD

E = Namespace('https://w3id.org/effo/')
ZERO, ONE = Decimal(0), Decimal(1)


class StrategicInputError(ValueError):
    """Inconsistent or unsupported assumed inputs; not a claim of real-world fraud."""


def one(graph, subject, predicate):
    values = list(graph.objects(subject, predicate))
    if len(values) != 1:
        raise StrategicInputError(f'Require exactly one {predicate} for {subject}')
    return values[0]


def dec(graph, subject, predicate):
    literal = one(graph, subject, predicate)
    if not isinstance(literal, Literal) or literal.datatype != XSD.decimal:
        raise StrategicInputError(f'Explicit xsd:decimal required: {predicate} on {subject}')
    result = Decimal(str(literal))
    if not result.is_finite():
        raise StrategicInputError('NaN and infinity are not financial model amounts')
    return result


def literal_text(graph, subject, predicate):
    v = one(graph, subject, predicate)
    if not isinstance(v, Literal) or v.datatype != XSD.string or not str(v):
        raise StrategicInputError(f'Nonempty xsd:string required: {predicate}')
    return str(v)


def read_model(graph, model):
    """Read a *declared synthetic specification* with exact contractual direction.

    Link amounts are model inputs. This operation cannot establish that a
    represented obligation or its source is true, enforceable or observed.
    """
    if (model, RDF.type, E.FinancialNetworkStrategicRepaymentModel) not in graph:
        raise StrategicInputError('Unmarked strategic model')
    snapshot = one(graph, model, E.financialNetworkStrategicRepaymentModelSRModelSnapshot)
    window = one(graph, model, E.financialNetworkStrategicRepaymentModelSRModelWindow)
    unit = literal_text(graph, model, E.financialNetworkStrategicRepaymentModelSRModelUnit)
    if unit != str(one(graph, snapshot, E.financialNetworkSnapshotUnit)):
        raise StrategicInputError('Snapshot denomination differs from model')
    members = set(graph.objects(snapshot, E.financialNetworkSnapshotMember))
    if not members:
        raise StrategicInputError('Empty member set')
    liabilities = {}
    for entry in graph.objects(snapshot, E.financialNetworkSnapshotEntry):
        debtor = one(graph, entry, E.financialNetworkLiabilityEntryDebtor)
        creditor = one(graph, entry, E.financialNetworkLiabilityEntryCreditor)
        amount = dec(graph, entry, E.financialNetworkLiabilityEntryNominalAmount)
        if debtor not in members or creditor not in members or debtor == creditor or amount <= ZERO:
            raise StrategicInputError('Invalid directed contractual exposure entry')
        if str(one(graph, entry, E.financialNetworkLiabilityEntryCurrency)) != unit:
            raise StrategicInputError('Mixed liability denomination')
        if one(graph, entry, E.financialNetworkLiabilityEntryWindow) != window:
            raise StrategicInputError('Mixed settlement window')
        liabilities[debtor, creditor] = liabilities.get((debtor, creditor),ZERO) + amount
    if not liabilities:
        raise StrategicInputError('No active contractual links')
    outgoing = {i: ZERO for i in members}
    incoming_claim = {i: ZERO for i in members}
    for (debtor, creditor), amount in liabilities.items():
        outgoing[debtor] += amount
        incoming_claim[creditor] += amount
    active = {i for i in members if outgoing[i] > ZERO}
    records = list(graph.objects(model, E.financialNetworkStrategicRepaymentModelSRModelParameters))
    if len(records) != len(active):
        raise StrategicInputError('Each active debtor needs exactly one parameter record')
    params = {}
    required_kinds = {
        'complete-information', 'simultaneous-early-choice', 'scale-family-finite-mean',
        'proportional-liabilities', 'interim-reserve-before-final-settlement',
        'separately-pledged-late-interest', 'nonrecycling-terminal-principal',
    }
    supplied_kinds = {literal_text(graph, a, E.financialNetworkStrategicAssumptionSRAssumptionKind)
                     for a in graph.objects(model, E.financialNetworkStrategicRepaymentModelSRModelAssumption)}
    if supplied_kinds != required_kinds:
        raise StrategicInputError('The exact conditional model assumptions must be explicit')
    for record in records:
        agent = one(graph, record, E.financialNetworkStrategicBankParametersSRParamAgent)
        if agent not in active or agent in params:
            raise StrategicInputError('Duplicate/foreign bank parameter record')
        values = {
            'e': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamOutsideCash),
            'bar': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamOutgoingTotal),
            'zbar': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamIncomingClaims),
            'omega': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamOmega),
            'psi': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamPsi),
            'chi': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamChi),
            'delta': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamDelta),
            'c': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamCriticalQuantile),
            'h': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamBaselineReserve),
            'nu': dec(graph,record,E.financialNetworkStrategicBankParametersSRParamConfidenceResponse),
            'law': literal_text(graph,record,E.financialNetworkStrategicBankParametersSRParamShockLaw),
            'resource':record,
        }
        if (values['bar'] != outgoing[agent] or values['zbar'] != incoming_claim[agent]):
            raise StrategicInputError('Asserted outgoings or gross incoming claims do not match L')
        if (values['omega'] <= 0 or values['psi'] < 0 or values['chi'] <= 0 or
                values['delta'] <= 0 or values['c'] < 0):
            raise StrategicInputError('Invalid liquidity-risk primitives')
        if (values['h'] != values['omega']*values['c'] or
                values['nu'] != values['psi']*values['c']):
            raise StrategicInputError('Incorrect h=omega*c or nu=psi*c reduction')
        if values['delta'] >= values['chi']:
            if values['c'] != ZERO:
                raise StrategicInputError('No reserve premium: c must be zero')
        elif values['c'] <= ZERO:
            raise StrategicInputError('Positive quantile required when delta<chi')
        # Narrow, exact synthetic law check. Never pretend to validate an
        # unspecified distribution by treating an asserted c as proof.
        if values['law'] != 'lomax-shape3-scale2':
            raise StrategicInputError('Unknown shock law: need dedicated survival-function audit')
        survival = (ONE + values['c']/Decimal(2)) ** (-3)
        if values['delta'] < values['chi'] and survival != values['delta']/values['chi']:
            raise StrategicInputError('Critical retention quantile not supported by shock law')
        params[agent] = values
    return {
        'model':model, 'snapshot':snapshot, 'members':members, 'liabilities':liabilities,
        'outgoing':outgoing, 'incoming_claim':incoming_claim, 'active':active,
        'parameters':params,
    }


def best_response(parameters, incoming):
    """Optimal early payment under El Kaissi (2026) Assumption 2 and Eq. (20)."""
    h,nu = parameters['h'],parameters['nu']
    target = h + nu*(parameters['zbar']-incoming)
    return min(parameters['bar'],max(ZERO,parameters['e']+incoming-target))


def mechanical_payment(parameters, incoming):
    return min(parameters['bar'], max(ZERO,parameters['e']+incoming))


def receipts_from_profile(liabilities, members, fractions):
    incoming = {i:ZERO for i in members}
    for (debtor,creditor),amount in liabilities.items():
        if debtor not in fractions:
            raise StrategicInputError('Missing active debtor fraction')
        incoming[creditor] += amount*fractions[debtor]
    return incoming


@dataclass(frozen=True)
class StrategicAudit:
    valid: bool
    discrepancies: tuple
    fractions: dict
    payments: dict
    incoming: dict


def audit_candidate(graph, candidate):
    model = one(graph, candidate, E.financialNetworkStrategicCandidateSRCandidateModel)
    data = read_model(graph,model)
    positions = list(graph.objects(candidate,E.financialNetworkStrategicCandidateSRCandidateDecision))
    if len(positions) != len(data['active']):
        raise StrategicInputError('Candidate does not cover all active debtors')
    decisions={}
    for pos in positions:
        if one(graph,pos,E.financialNetworkStrategicNodeDecisionSRDecisionCandidate)!=candidate:
            raise StrategicInputError('Incorrect position back-reference')
        bank=one(graph,pos,E.financialNetworkStrategicNodeDecisionSRDecisionAgent)
        if bank in decisions or bank not in data['active']:
            raise StrategicInputError('Duplicate/foreign active-bank position')
        if one(graph,pos,E.financialNetworkStrategicNodeDecisionSRDecisionParameters)!=data['parameters'][bank]['resource']:
            raise StrategicInputError('Decision links another bank parameters')
        decisions[bank]=pos
    fractions={bank:dec(graph,pos,E.financialNetworkStrategicNodeDecisionSRDecisionFraction) for bank,pos in decisions.items()}
    if any(not ZERO<=f<=ONE for f in fractions.values()):
        raise StrategicInputError('Strategic repayment fraction outside [0,1]')
    incoming=receipts_from_profile(data['liabilities'],data['members'],fractions)
    errors=[]
    payments={}
    status=literal_text(graph,candidate,E.financialNetworkStrategicCandidateSRCandidateStatus)
    if status not in ('hypothetical-feasible','assessed-model-best-response'):
        raise StrategicInputError('Unsupported certification-promoting candidate status')
    for bank,pos in decisions.items():
        par=data['parameters'][bank]
        z=incoming[bank]
        available=max(ZERO,par['e']+z)
        feasible=min(par['bar'],available)
        target=par['h']+par['nu']*(par['zbar']-z)
        paid=dec(graph,pos,E.financialNetworkStrategicNodeDecisionSRDecisionEarlyPayment)
        fraction=fractions[bank]
        payments[bank]=paid
        expected={
            'financialNetworkStrategicNodeDecisionSRDecisionIncoming': z,
            'financialNetworkStrategicNodeDecisionSRDecisionAvailable': available,
            'financialNetworkStrategicNodeDecisionSRDecisionFeasibleMaximum': feasible,
            'financialNetworkStrategicNodeDecisionSRDecisionTargetReserve': target,
            'financialNetworkStrategicNodeDecisionSRDecisionRetainedCash': available-paid,
            'financialNetworkStrategicNodeDecisionSRDecisionWithholding': feasible-paid,
        }
        for predicate,value in expected.items():
            if dec(graph,pos,E[predicate])!=value:
                errors.append(f'{bank}: {predicate} differs from model arithmetic')
        if paid!=par['bar']*fraction or paid<ZERO or paid>feasible:
            errors.append(f'{bank}: early payment violates fraction/feasibility')
        if status=='assessed-model-best-response' and paid!=best_response(par,z):
            errors.append(f'{bank}: asserted model best response does not match operator')
    return StrategicAudit(not errors, tuple(errors), fractions, payments, incoming)


@dataclass(frozen=True)
class FragilityAudit:
    valid: bool
    discrepancies: tuple
    gamma_zero: Decimal
    full_conditions: bool
    zero_conditions: bool


def audit_fragility(graph, assessment):
    model=one(graph,assessment,E.financialNetworkLatentFragilityAssessmentSRFragilityModel)
    zero=one(graph,assessment,E.financialNetworkLatentFragilityAssessmentSRFragilityZeroCandidate)
    full=one(graph,assessment,E.financialNetworkLatentFragilityAssessmentSRFragilityFullCandidate)
    if zero==full or one(graph,zero,E.financialNetworkStrategicCandidateSRCandidateModel)!=model or one(graph,full,E.financialNetworkStrategicCandidateSRCandidateModel)!=model:
        raise StrategicInputError('Fragility comparison must have distinct candidates of one model')
    data=read_model(graph,model)
    zero_check=audit_candidate(graph,zero)
    full_check=audit_candidate(graph,full)
    g={i:(v['e']-v['h']-v['nu']*v['zbar'])/v['bar'] for i,v in data['parameters'].items()}
    gamma=max(g.values())
    full_conditions=all(v['e']+v['zbar']>=v['bar']+v['h'] for v in data['parameters'].values())
    zero_conditions=all(v['e']<=v['h']+v['nu']*v['zbar'] for v in data['parameters'].values())
    errors=[]
    if not zero_check.valid or any(x!=ZERO for x in zero_check.fractions.values()):
        errors.append('Zero candidate is not a checked zero best-response profile')
    if not full_check.valid or any(x!=ONE for x in full_check.fractions.values()):
        errors.append('Full candidate is not a checked full best-response profile')
    if dec(graph,assessment,E.financialNetworkLatentFragilityAssessmentSRFragilityGammaZero)!=gamma:
        errors.append('Gamma zero differs from max_i g_i')
    status=literal_text(graph,assessment,E.financialNetworkLatentFragilityAssessmentSRFragilityStatus)
    if status=='conditional-coexistence-claimed' and not (full_conditions and zero_conditions):
        errors.append('Coexistence conditions of Proposition 11 do not hold')
    return FragilityAudit(not errors,tuple(errors),gamma,full_conditions,zero_conditions)


def strategic_operator(data,fractions):
    if set(fractions)!=data['active']:
        raise StrategicInputError('A strategy must cover exactly active debtors')
    if any(not ZERO<=v<=ONE for v in fractions.values()):
        raise StrategicInputError('Fractions must lie in the unit cube')
    z=receipts_from_profile(data['liabilities'],data['members'],fractions)
    return {i:best_response(params,z[i])/params['bar'] for i,params in data['parameters'].items()}


def extremal_strategic_iterates(data,*,tolerance=Decimal('1E-20'),iterations=2000):
    """Tarski bottom/top monotone iteration; numerical coincidence is NOT a proof."""
    if tolerance<=ZERO or iterations<1:
        raise ValueError('Positive iteration budget/tolerance required')
    lo={i:ZERO for i in data['active']}
    hi={i:ONE for i in data['active']}
    for k in range(iterations):
        lo2=strategic_operator(data,lo)
        hi2=strategic_operator(data,hi)
        if any(lo2[i]<lo[i] or hi2[i]>hi[i] or lo2[i]>hi2[i] for i in lo):
            raise AssertionError('Strategic monotonicity violation')
        delta=max([abs(lo2[i]-lo[i]) for i in lo]+[abs(hi2[i]-hi[i]) for i in hi])
        lo,hi=lo2,hi2
        if delta<=tolerance:
            return {'least_approx':lo,'greatest_approx':hi,'iterations':k+1,
                    'tolerance':tolerance,
                    'numerically_indistinguishable':all(abs(hi[i]-lo[i])<=tolerance for i in lo)}
    raise RuntimeError('Best-response iterates have not reached the tolerance')


if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    graph=Graph().parse(root/'tests/fixtures/financial-networks/financial_network_strategic_repayment_phase5.ttl')
    N=Namespace('urn:effo:strategic-repayment:phase5:')
    for name in ('zero','full','partial'):
        a=audit_candidate(graph,N[name])
        print(name,a.valid,a.discrepancies)
    print('fragility',audit_fragility(graph,N.fragility))
