"""Exact-arithmetic, non-generative checker for synthetic EN ontology competencies.

This checks asserted *model-local* numerical inputs; it is neither an ontology
reasoner, a payment execution engine, an empirical verification, nor an
independent proof that input liabilities or sources are true.
"""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext
from rdflib import Literal, Namespace
from rdflib.namespace import RDF, XSD

E = Namespace('https://w3id.org/effo/')
ZERO = Decimal(0)


class ENModelInputError(ValueError):
    """Input violates a declared mathematical prerequisite."""


def decimal_value(graph, subject, predicate):
    """Require a unique xsd:decimal, refusing float or implicit coercion."""
    values = list(graph.objects(subject, predicate))
    if len(values) != 1 or not isinstance(values[0], Literal) or values[0].datatype != XSD.decimal:
        raise ENModelInputError(f'Expected one xsd:decimal: {subject} {predicate}')
    value = Decimal(str(values[0]))
    if not value.is_finite():
        raise ENModelInputError('Nonfinite numerical input')
    return value


def single(graph, subject, predicate):
    values = list(graph.objects(subject, predicate))
    if len(values) != 1:
        raise ENModelInputError(f'Expected exactly one object: {subject} {predicate}')
    return values[0]


@dataclass(frozen=True)
class ENAudit:
    valid: bool
    discrepancies: tuple
    computed_incoming: dict
    computed_outgoing: dict
    computed_operator: dict


def en_operator(liabilities, outside_cash, payment):
    """Phi_i(p) = min(pbar_i, e_i + sum_j (L_ji/pbar_j)*p_j).

    L_ij has debtor i -> creditor j orientation. A zero-obligation row has
    zero relative liabilities. No negative external cash in *classical* EN.
    """
    with localcontext() as ctx:
        ctx.prec = 60
        members = set(outside_cash)
        bar = {i: ZERO for i in members}
        for (debtor, creditor), amount in liabilities.items():
            if debtor not in members or creditor not in members or debtor == creditor:
                raise ENModelInputError('Unlisted bank or self-obligation')
            if amount <= 0:
                raise ENModelInputError('Only strictly positive contractual entries are included')
            bar[debtor] += amount
        if set(payment) != members:
            raise ENModelInputError('Candidate must include every member including pure creditors')
        for i in members:
            if outside_cash[i] < 0:
                raise ENModelInputError('Negative outside resources require a distinct EN-type operator')
            if not ZERO <= payment[i] <= bar[i]:
                raise ENModelInputError('Candidate violates limited liability')
        incoming = {i: ZERO for i in members}
        for (debtor, creditor), amount in liabilities.items():
            incoming[creditor] += payment[debtor] * amount / bar[debtor]
        phi = {i: min(bar[i], outside_cash[i] + incoming[i]) for i in members}
        return bar, incoming, phi


def audit_candidate(g, candidate):
    """Check one complete candidate, independently recomputing all EN amounts."""
    model = single(g, candidate, E.financialNetworkENCandidateModel)
    snapshot = single(g, model, E.financialNetworkENModelSnapshot)
    members = set(g.objects(snapshot, E.financialNetworkSnapshotMember))
    if not members:
        raise ENModelInputError('Empty snapshot')
    if set(g.objects(candidate, E.financialNetworkENCandidatePosition)) == set():
        raise ENModelInputError('Candidate has no node positions')
    positions = {}
    for pos in g.objects(candidate, E.financialNetworkENCandidatePosition):
        if single(g, pos, E.financialNetworkENNodePaymentPositionCandidate) != candidate:
            raise ENModelInputError('Position belongs to another candidate')
        bank = single(g, pos, E.financialNetworkENNodePaymentPositionAgent)
        if bank in positions:
            raise ENModelInputError('Duplicate position for a bank')
        positions[bank] = pos
    if set(positions) != members:
        raise ENModelInputError('Missing or extraneous bank positions')
    entries = tuple(g.objects(snapshot, E.financialNetworkSnapshotEntry))
    if not entries:
        raise ENModelInputError('No contractual entries')
    liabilities = defaultdict(lambda: ZERO)
    link_by_entry = {}
    unit = str(single(g, model, E.financialNetworkENModelUnit))
    for entry in entries:
        debtor = single(g, entry, E.financialNetworkLiabilityEntryDebtor)
        creditor = single(g, entry, E.financialNetworkLiabilityEntryCreditor)
        if str(single(g, entry, E.financialNetworkLiabilityEntryCurrency)) != unit:
            raise ENModelInputError('Undeclared cross-currency liability')
        if single(g, entry, E.financialNetworkLiabilityEntryWindow) != single(g, model, E.financialNetworkENModelWindow):
            raise ENModelInputError('Mixed settlement windows')
        amount = decimal_value(g, entry, E.financialNetworkLiabilityEntryNominalAmount)
        if amount <= 0:
            raise ENModelInputError('Nonpositive bilateral liability')
        liabilities[debtor, creditor] += amount
        link_by_entry[entry] = (debtor, creditor, amount)
    outside = {bank: decimal_value(g, pos, E.financialNetworkENNodePaymentPositionOutsideCash) for bank, pos in positions.items()}
    proposed = {bank: decimal_value(g, pos, E.financialNetworkENNodePaymentPositionProposedPayment) for bank, pos in positions.items()}
    bar, incoming, phi = en_operator(liabilities, outside, proposed)
    errors = []
    for bank, pos in positions.items():
        if decimal_value(g, pos, E.financialNetworkENNodePaymentPositionOutgoingTotal) != bar[bank]:
            errors.append(f'Outgoing total mismatch: {bank}')
        if decimal_value(g, pos, E.financialNetworkENNodePaymentPositionIncomingComputed) != incoming[bank]:
            errors.append(f'Incoming total mismatch: {bank}')
        if proposed[bank] != phi[bank]:
            errors.append(f'Fixed-point mismatch: {bank}')
    # Optional explicit relative-liability terms must agree with L_ij/pbar_i.
    with localcontext() as ctx:
        ctx.prec = 60
        for weight in g.subjects(RDF.type, E.FinancialNetworkENRelativeWeight):
            if g.value(weight, E.financialNetworkENRelativeWeightWeightModel) != model:
                continue
            entry = single(g, weight, E.financialNetworkENRelativeWeightWeightEntry)
            if entry not in link_by_entry:
                errors.append(f'Weight references foreign liability: {weight}')
                continue
            debtor, creditor, amount = link_by_entry[entry]
            if (single(g, weight, E.financialNetworkENRelativeWeightWeightDebtor) != debtor or
                    single(g, weight, E.financialNetworkENRelativeWeightWeightCreditor) != creditor):
                errors.append(f'Weight direction mismatch: {weight}')
            observed = decimal_value(g, weight, E.financialNetworkENRelativeWeightWeightValue)
            expected = amount / bar[debtor]
            if abs(observed - expected) > Decimal('1E-18'):
                errors.append(f'Relative weight mismatch: {weight}')
    return ENAudit(not errors, tuple(errors), incoming, bar, phi)


def extremal_fixed_points(liabilities, outside_cash, *, tolerance=Decimal('1E-20'), max_iter=10000):
    """Monotone lower/upper EN iterations, not a proof of global uniqueness.

    For nonnegative L and e, Phi is order-preserving on [0,pbar]. If both
    sequences converge, they approach least and greatest clearing fixed points.
    A finite tolerance gives an *approximate numerical assessment only*.
    """
    if tolerance <= 0 or max_iter < 1:
        raise ValueError('Positive tolerance and iteration budget required')
    members = set(outside_cash)
    bar = {i: ZERO for i in members}
    for (debtor, creditor), amount in liabilities.items():
        if debtor not in members or creditor not in members or debtor == creditor or amount <= 0:
            raise ENModelInputError('Invalid liability matrix')
        bar[debtor] += amount
    for value in outside_cash.values():
        if value < 0:
            raise ENModelInputError('Negative outside cash incompatible with classical EN')
    lo = {i: ZERO for i in members}
    hi = dict(bar)
    for iteration in range(1, max_iter + 1):
        _, _, next_lo = en_operator(liabilities, outside_cash, lo)
        _, _, next_hi = en_operator(liabilities, outside_cash, hi)
        if any(next_lo[i] < lo[i] or next_hi[i] > hi[i] or next_lo[i] > next_hi[i]
               for i in members):
            raise AssertionError('EN monotonicity violated')
        delta = max([abs(next_lo[i] - lo[i]) for i in members] +
                    [abs(next_hi[i] - hi[i]) for i in members], default=ZERO)
        lo, hi = next_lo, next_hi
        if delta <= tolerance:
            return {'least_approx': lo, 'greatest_approx': hi,
                    'iterations': iteration, 'tolerance': tolerance,
                    'numerically_indistinguishable': all(abs(hi[i]-lo[i])<=tolerance for i in members)}
    raise RuntimeError('EN monotone iteration not converged within the declared budget')
