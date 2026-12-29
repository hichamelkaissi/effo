"""Executable review policy for independently curated EFFO snapshots."""
from datetime import date
from graphlib import CycleError, TopologicalSorter
from decimal import Decimal, InvalidOperation
from itertools import combinations, product

from rdflib import Literal, Namespace, RDF, URIRef

from scripts.assessment_records import metadata
from scripts.faithfulness import assess
from scripts.meaning_review import G, cross_source_check, documentary_comparison
from scripts.scoped_conditional_reasoning import E, _single_iri

A = Namespace("urn:effo:guardian-accountability:phase6:")
I = Namespace("urn:effo:guardian-identification:phase8:")
P = Namespace("urn:effo:guardian-review-policy:phase5:")
ADOPT = Namespace("urn:effo:empirical-adoption:")
USES = ("attribution", "model", "observation", "association", "prediction",
        "hypothesis", "empirical-cause", "corroboration", "transfer", "agreement", "contradiction")


def strings(terms):
    return sorted(map(str, terms))


class Review:
    def __init__(self, graph, *, strict_fidelity=False):
        self.graph = graph
        self.strict_fidelity = strict_fidelity

    def terms(self, subject, pred):
        return set(self.graph.objects(subject, pred)) if subject is not None else set()

    def one(self, subject, pred):
        return _single_iri(self.graph, subject, pred) if subject is not None else None

    def literal(self, subject, pred):
        terms = self.terms(subject, pred)
        if len(terms) == 1:
            value = terms.pop()
            if isinstance(value, Literal) and str(value).strip():
                return str(value)
        return None

    def typed(self, subject, cls):
        return subject is not None and (subject, RDF.type, cls) in self.graph

    def sources(self, items):
        sources = {}
        for item in items:
            source = self.one(item, E.evidenceSource)
            if self.typed(item, E.EvidenceItem) and self.typed(source, E.SourceVersion):
                sources[item] = source
        return sources

    def sourced(self, items):
        return bool(items) and len(self.sources(items)) == len(items)

    def diagnostic(self, node, premises, scope):
        target = self.one(node, E.assessmentTarget)
        scale = self.one(node, E.assessmentScale)
        threat = self.literal(node, G.threat)
        material = self.literal(node, G.materialError)
        detectable = self.literal(node, G.detectableError)
        outcome = self.literal(node, G.outcome)
        try:
            sizes = [Decimal(value or "NaN") for value in (detectable, material)]
            sensitive = all(n.is_finite() and n > 0 for n in sizes) and sizes[0] <= sizes[1]
        except InvalidOperation:
            sensitive = False
        passed = (self.typed(node, E.SensitivityAssessment) and target in premises
                  and self.one(node, E.epistemicContext) == scope and scale and threat
                  and self.one(node, E.assessmentMethod) and self.sourced(self.terms(node, E.hasEvidence))
                  and sensitive and outcome == "excluded-at-material-size")
        return dict(review=str(node), premise=str(target) if target else None, threat=threat,
                    scale=str(scale) if scale else None, material=material, detectable=detectable,
                    outcome=outcome, adequate=bool(passed), limitations=strings(self.terms(node, E.assessmentCaveat)))

    def revision(self, record, warrant, *, accepted=True):
        """Return a dated, accountable edge between two dispositions in one scope."""
        prior = self.one(record, A.priorReview)
        later = self.one(record, A.resultingReview)
        old = self.one(record, A.previousDisposition)
        new = self.one(record, A.revisedDisposition)
        edge = self.one(record, A.revisionRecord)
        try:
            dates = [date.fromisoformat(self.literal(r, pred) or "") for r, pred in
                     ((prior, P.asOf), (later, P.asOf), (record, A.reviewedAt))]
        except ValueError:
            return None
        if (not self.typed(record, A.ReassessmentRecord) or prior == later or old == new
                or not all(self.typed(r, P.EvidenceReview) and self.one(r, P.reviewWarrant) == warrant
                           for r in (prior, later))
                or not dates[0] <= dates[1] <= dates[2]
                or self.literal(later, P.reviewOutcome) != ("accepted" if accepted else "ready-for-human-review")
                or not self.typed(self.one(record, A.reviewer), E.EconomicAgent)
                or not self.typed(self.one(record, A.reviewMethod), E.AssessmentMethod)
                or not self.literal(record, A.reassessmentRationale)
                or self.literal(record, A.accountabilityStatus) != (
                    "accepted" if accepted else "documented-for-human-review")
                or not self.typed(edge, E.GuardianBeliefRevision)
                or self.one(edge, E.guardianRevisionEarlier) != old or self.one(edge, E.guardianRevisionLater) != new):
            return None
        for node in (old, new):
            if (not self.typed(node, E.GuardianEpistemicDisposition)
                    or self.one(node, E.guardianDispositionProposition) != self.one(warrant, E.guardianWarrantConclusion)
                    or self.one(node, E.guardianDispositionContext) != self.one(warrant, E.guardianWarrantContext)
                    or not self.literal(node, E.guardianDispositionStatus)):
                return None
        if self.literal(old, E.guardianDispositionStatus) != self.literal(new, E.guardianDispositionStatus):
            return old, new
        return None

    def resolved(self, objection, warrant, proposition):
        prior_status = self.literal(objection, A.objectionStatus)
        if (prior_status not in {"addressed", "withdrawn"}
                or not self.typed(objection, A.ObjectionRecord)
                or self.one(objection, A.objectionProposition) != proposition
                or not self.typed(self.one(objection, A.responseSource), E.SourceVersion)
                or not self.literal(objection, A.responseRationale)
                or not self.sourced(self.terms(objection, A.responseEvidence))):
            return None
        revisions = set(self.graph.subjects(A.reviewedObjection, objection))
        if len(revisions) > 1:
            current = self.one(objection, G.currentReassessment)
            revisions = {current} if current in revisions else set()
        for record in revisions:
            if self.revision(record, warrant):
                return str(record)
        return None

    def faithfulness(self, sources, scope):
        return {str(item): assess(self.graph, item, source, scope) for item, source in sources.items()}

    def eligible(self, checks):
        allowed = {"faithful"} if self.strict_fidelity else {"faithful", "unassessed"}
        return all(check["status"] in allowed for check in checks.values())

    def observed_ground(self, proposition, scope):
        for role in sorted(self.graph.subjects(E.roleContent, proposition), key=str):
            evidence = self.terms(role, E.hasEvidence)
            if (self.typed(role, E.ScientificRoleAssignment) and self.one(role, E.scientificRole) == E.ObservationRole
                    and self.one(role, E.roleContext) == scope and self.sourced(evidence)):
                sources = self.sources(evidence)
                if self.eligible(self.faithfulness(sources, scope)):
                    return sources
        return None

    def grounded(self, premises, scope, conclusion, given):
        """Return evidence from grounded derivations, or None for unsupported premises."""
        grounded = {premise: {} for premise in given - {conclusion}}
        unresolved = {}
        visited = {conclusion, *grounded}
        pending = set(premises) - visited
        while pending:
            prop = min(pending, key=str)
            pending.remove(prop)
            visited.add(prop)
            candidates = [w for w in sorted(self.graph.subjects(E.guardianWarrantConclusion, prop), key=str)
                          if self.one(w, E.guardianWarrantContext) == scope
                          and self.typed(w, E.GuardianInferenceWarrant)]
            observed = self.observed_ground(prop, scope)
            if observed is not None:
                grounded[prop] = observed
                continue
            if not candidates:
                if not self.strict_fidelity or assess(self.graph, prop, scope, scope)["status"] == "faithful":
                    grounded[prop] = {}
                continue
            alternatives = []
            for candidate in candidates:
                route = self.warrant(candidate, prop, scope, causal=False, check_dependencies=False)
                if not route["issues"]:
                    requirements = set(map(URIRef, route["premises"]))
                    sources = {URIRef(k): URIRef(v) for k, v in
                               (route["evidence"] | route["supporting_evidence"]).items()}
                    alternatives.append((requirements, sources))
                    pending.update(requirements - visited)
            unresolved[prop] = alternatives
        while unresolved:
            resolved = {}
            for prop, routes in unresolved.items():
                for requirements, sources in routes:
                    if requirements <= grounded.keys():
                        resolved[prop] = {**{item: source for requirement in requirements
                                            for item, source in grounded[requirement].items()}, **sources}
                        break
            if not resolved:
                break
            grounded.update(resolved)
            for prop in resolved:
                del unresolved[prop]
        if not premises <= grounded.keys():
            return None
        return {item: source for premise in premises for item, source in grounded[premise].items()}

    def warrant(self, warrant, prop, scope, *, causal, check_dependencies=True, given=frozenset()):
        issues = []
        premises = self.terms(warrant, E.guardianWarrantPremise)
        items = self.terms(warrant, E.guardianWarrantEvidence)
        sources = self.sources(items)
        limits = self.terms(warrant, E.guardianWarrantLimitation)
        if (not self.typed(warrant, E.GuardianInferenceWarrant)
                or (causal and not self.typed(warrant, E.CausalIdentificationArgument))
                or self.one(warrant, E.guardianWarrantContext) != scope
                or self.one(warrant, E.guardianWarrantConclusion) != prop
                or self.literal(warrant, E.guardianWarrantDisposition) != "supported"
                or not premises or prop in premises or not all(isinstance(p, URIRef) for p in premises)):
            issues.append("Missing applicable, supported warrant with non-circular premises.")
        if not items or len(sources) != len(items):
            issues.append("Warrant evidence lacks identifiable source-version provenance.")
        derived = {}
        if check_dependencies:
            derived = self.grounded(premises, scope, prop, given)
            if derived is None:
                issues.append("An epistemic premise has circular or unsupported derived justification.")
                derived = {}
        diagnostic_nodes = self.terms(warrant, G.diagnostic)
        supporting = {item for node in diagnostic_nodes for item in self.terms(node, E.hasEvidence)}
        diagnostics = [self.diagnostic(d, premises, scope) for d in sorted(diagnostic_nodes, key=str)]
        required_tests = self.terms(warrant, G.requiresDiagnostic)
        reviewed_targets = {d["premise"] for d in diagnostics}
        for premise in sorted(required_tests, key=str):
            if str(premise) not in reviewed_targets:
                issues.append(f"Missing diagnostic review for the material premise {premise}.")
        for d in diagnostics:
            limits.update(d["limitations"])
            if not d["adequate"]:
                issues.append(f"Diagnostic {d['review']} did not exclude the material error: {d['threat']}.")
        conditions = set()
        for review in sorted(self.terms(warrant, G.identificationReview), key=str):
            limits.update(self.terms(review, I.limitations))
            assumptions = self.terms(review, I.assumption)
            conditions.update(assumptions)
            confounders = self.terms(review, I.confounderReview)
            alternatives = self.terms(review, I.alternativeReview)
            supporting.update(self.terms(review, I.assumptionEvidence))
            supporting.update(e for c in confounders for e in self.terms(c, I.confounderEvidence))
            supporting.update(e for a in alternatives for e in self.terms(a, I.alternativeEvidence))
            if (not self.typed(review, I.CausalIdentificationReview)
                    or self.literal(review, I.identificationStatus) != "conditionally-identified"
                    or self.literal(review, I.identificationStrategy) not in {"backdoor", "frontdoor", "instrumental-variable", "randomised-design"}
                    or not self.literal(review, I.limitations)
                    or not self.typed(self.one(review, I.reviewSource), E.SourceVersion)
                    or not assumptions or not assumptions <= premises
                    or not self.sourced(self.terms(review, I.assumptionEvidence))
                    or not confounders or any(
                        not self.typed(c, I.ConfounderReview) or not self.literal(c, I.confounderRationale)
                        or self.literal(c, I.confounderStatus) not in {"addressed", "not-applicable"}
                        or (self.literal(c, I.confounderStatus) == "addressed" and not self.sourced(self.terms(c, I.confounderEvidence)))
                        for c in confounders)
                    or any(self.literal(a, I.alternativeStatus) != "examined" or not self.literal(a, I.alternativeRationale)
                           or not self.sourced(self.terms(a, I.alternativeEvidence))
                           for a in self.terms(review, I.alternativeReview))):
                issues.append(f"Identification review {review} leaves the strategy, assumptions or alternatives unresolved.")
        objections = []
        for obj in sorted(self.graph.subjects(E.guardianChallengeWarrant, warrant), key=str):
            defeater = self.one(obj, E.guardianChallengeDefeater) or obj
            kind = self.literal(defeater, E.candidateDefeaterChallengeKind) or "unspecified"
            target = self.one(defeater, E.candidateDefeaterTargetProposition)
            affected = self.one(obj, G.affectedGround)
            malformed = (len(self.terms(obj, E.guardianChallengeDefeater)) > 1
                         or len(self.terms(defeater, E.candidateDefeaterChallengeKind)) > 1
                         or len(self.terms(defeater, E.candidateDefeaterTargetProposition)) > 1
                         or len(self.terms(obj, G.affectedGround)) > 1)
            resolution = None if malformed else self.resolved(obj, warrant, target or prop)
            objections.append(dict(record=str(obj), kind=kind, ambiguous=malformed, target=str(target or prop),
                                   ground=str(affected) if affected else None, threat=self.literal(obj, G.threat), resolution=resolution))
            if not resolution:
                issues.append(f"Open {kind} challenge {obj}.")
            else:
                supporting.update(self.terms(obj, A.responseEvidence))
        supporting_sources = self.sources(supporting) | derived
        fidelity = self.faithfulness(sources | supporting_sources, scope)
        if not self.eligible(fidelity):
            issues.append("A material evidence dependency of this warrant has unresolved encoding faithfulness.")
        warrant_fidelity = assess(self.graph, warrant, scope, scope)
        if not self.eligible({"warrant": warrant_fidelity}):
            issues.append("The warrant itself lacks an eligible encoding review.")
        return dict(warrant=str(warrant), premises=strings(premises), limitations=strings(limits),
                    evidence={str(k): str(v) for k, v in sorted(sources.items())},
                    supporting_evidence={str(k): str(v) for k, v in sorted(supporting_sources.items())},
                    evidence_faithfulness=fidelity, warrant_faithfulness=warrant_fidelity,
                    conditions=strings(conditions), diagnostics=diagnostics, objections=objections, issues=issues)

    def independence(self, left, right, prop, scope, threats):
        """Positive pairwise review is required. Known common origins override it."""
        if left == right or self.one(left, E.evidenceSource) == self.one(right, E.evidenceSource):
            return "shared evidence or source version"
        for pred in (G.dataset, G.measurementProcedure, G.identifyingAssumption):
            if self.terms(left, pred) & self.terms(right, pred):
                return f"shared {str(pred).split(':')[-1]}"
        records = set(self.graph.subjects(E.evidenceDependenceMember, left)) & set(
            self.graph.subjects(E.evidenceDependenceMember, right))
        covered_threats = set()
        verified = False
        for record in sorted(records, key=str):
            if self.terms(record, E.dependenceBasis):
                return "documented shared origin"
            investigations = set(self.graph.subjects(A.investigatedDependence, record))
            if not self.typed(record, E.EvidenceDependenceRecord) or not investigations:
                return "unresolved evidence dependence"
            for review in investigations:
                if self.one(review, E.epistemicContext) != scope or self.one(review, E.assessmentTarget) != prop:
                    continue
                if (not self.typed(review, A.DependencyInvestigation)
                        or self.literal(review, A.investigationStatus) != "examined"
                        or self.literal(review, G.dependenceOutcome) != "independent-for-this-threat"
                        or not self.literal(review, A.investigationFinding)
                        or not self.typed(self.one(review, A.investigationSource), E.SourceVersion)
                        or not self.typed(self.one(review, A.investigationMethod), E.AssessmentMethod)
                        or not self.sourced(self.terms(review, A.investigationEvidence))
                        or not self.eligible(self.faithfulness(
                            self.sources(self.terms(review, A.investigationEvidence)), scope))):
                    return "unresolved or dependent evidence"
                covered_threats.update(strings(self.terms(review, G.threat)))
                verified = True
        if verified and threats <= covered_threats:
            return "reviewed independent"
        return "independence unassessed for this claim, setting or threat"

    def causal(self, record, prop, scope, use, out):
        if (not self.typed(record, E.GuardianEpistemicDisposition)
                or self.one(record, E.guardianDispositionProposition) != prop
                or self.one(record, E.guardianDispositionContext) != scope):
            return "No matching causal disposition for the proposition and context."
        records = {r for r in self.graph.subjects(E.guardianDispositionProposition, prop)
                   if scope in self.terms(r, E.guardianDispositionContext)}
        history = {}
        pending = set()
        for old in sorted(records, key=str):
            for revision in self.graph.subjects(A.previousDisposition, old):
                later = self.one(revision, A.resultingReview)
                revised_warrant = self.one(later, P.reviewWarrant)
                edge = self.revision(revision, revised_warrant) if revised_warrant else None
                if edge and edge[1] in records and revised_warrant in self.terms(edge[1], E.guardianDispositionWarrant):
                    history.setdefault(old, set()).add(edge[1])
                elif revised_warrant:
                    proposed = self.revision(revision, revised_warrant, accepted=False)
                    if proposed and proposed[1] in records:
                        pending.add(proposed[1])
        try:
            tuple(TopologicalSorter(history).static_order())
        except CycleError:
            return "The disposition revision history contains a cycle."
        if any(len(successors) != 1 for successors in history.values()):
            return "Conflicting successor dispositions need a current review."
        out["superseded"] = {str(old): strings(new) for old, new in history.items()}
        confirmed = set().union(*history.values())
        out["proposed_revisions"] = strings(pending - confirmed)
        records -= history.keys() | (pending - confirmed)
        if record in pending - confirmed:
            return "The nominated disposition is a proposed revision awaiting acceptance."
        if record not in records:
            return "The nominated disposition has been superseded."
        if any(self.literal(r, E.guardianDispositionStatus) != "supported"
               or self.one(r, E.guardianDispositionProposition) != prop
               or self.one(r, E.guardianDispositionContext) != scope for r in records):
            return "Competing or incomplete reviews of this conclusion remain open."
        warrants = {w for r in records for w in self.terms(r, E.guardianDispositionWarrant)}
        routes = [self.warrant(w, prop, scope, causal=True) for w in sorted(warrants, key=str)]
        out["routes"] = routes
        out["grounds"].extend(strings(warrants | records))
        challenged = []
        global_objection = False
        affected = set()
        for route in routes:
            for obj in route["objections"]:
                out["challenges"].append(obj["record"])
                if obj["resolution"]:
                    continue
                if obj["ambiguous"] or (obj["kind"] == "rebutting" and obj["target"] == str(prop)):
                    global_objection = True
                affected.add(obj["ground"] or obj["target"])
                if route not in challenged:
                    challenged.append(route)
        if global_objection:
            return "An unresolved rebuttal targets the conclusion itself."
        pairs = {}
        for a, b in combinations(routes, 2):
            evidence_pairs = product(a["evidence"], b["evidence"])
            threats = {o["threat"] for r in (a, b) for o in r["objections"] if o["threat"] and not o["resolution"]}
            findings = {self.independence(URIRef(x), URIRef(y), prop, scope, threats) for x, y in evidence_pairs}
            a_material = a["evidence"] | a["supporting_evidence"]
            b_material = b["evidence"] | b["supporting_evidence"]
            if a_material.keys() & b_material.keys() or set(a_material.values()) & set(b_material.values()):
                findings.add("shared material supporting evidence or source version")
            key = tuple(sorted([a["warrant"], b["warrant"]]))
            pairs[key] = findings == {"reviewed independent"}
            out["dependence"].append(dict(warrants=list(key), findings=sorted(findings) or ["insufficient evidence"]))
        eligible = []
        for r in routes:
            if r["issues"]:
                continue
            material = r["evidence"] | r["supporting_evidence"]
            lineage = {str(origin) for item in material
                       for pred in (G.dataset, G.measurementProcedure, G.identifyingAssumption)
                       for origin in self.terms(URIRef(item), pred)}
            if affected.intersection(set(r["premises"]) | material.keys() | set(material.values()) | lineage):
                r["issues"].append("An open objection targets a ground shared by this warrant.")
            elif any(not pairs.get(tuple(sorted([r["warrant"], c["warrant"]]))) for c in challenged):
                r["issues"].append("Independence from the challenged argument needs a documented review.")
            else:
                eligible.append(r)
        if not eligible:
            issues = [issue for route in routes for issue in route["issues"]]
            return " ".join(dict.fromkeys(issues)) or "No reviewed warrant."
        for r in eligible:
            out["warrants"][r["warrant"]] = r["premises"]
            out["evidence"].update(r["evidence"])
            out["supporting_evidence"].update(r["supporting_evidence"])
            out["grounds"].extend([*r["premises"], *r["evidence"], *r["evidence"].values()])
            out["limitations"].extend(r["limitations"])
            for condition in r["conditions"]:
                out["qualifications"]["premise:" + condition] = condition
        if use == "corroboration" and len(eligible) >= 2:
            error = cross_source_check(self, record, prop, scope, use, out)
            if error:
                return error
        if use == "corroboration" and not any(pairs[tuple(sorted([a["warrant"], b["warrant"]]))]
                                              for a, b in combinations(eligible, 2)):
            return "Independent corroboration requires two eligible arguments with reviewed independent evidence."
        return None

    def limited_use(self, record, prop, scope, use, out):
        if use in {"hypothesis", "observation"}:
            role = E.HypothesisRole if use == "hypothesis" else E.ObservationRole
            valid = (self.typed(record, E.ScientificRoleAssignment) and self.one(record, E.scientificRole) == role
                     and self.one(record, E.roleContext) == scope and self.one(record, E.roleContent) == prop)
            if use == "hypothesis":
                return None if valid else "Missing scoped nomination of this proposition as a hypothesis."
            items = self.terms(record, E.hasEvidence)
        elif use == "association":
            valid = (self.typed(record, E.AssociationMechanismRecord) and self.one(record, E.mechanismClaim) == prop
                     and self.one(record, E.mechanismContext) == scope)
            items = self.terms(record, E.mechanismEvidence)
        else:
            period = self.one(record, E.expectationPeriod)
            issued = self.one(record, E.expectationIssued)
            source = self.one(record, E.forecastInputSource)
            valid = (self.typed(record, E.EconomicForecastRecord) and self.one(record, E.referencesProposition) == prop
                     and self.one(record, E.expectationContext) == scope and self.typed(period, E.TemporalContext)
                     and self.typed(issued, E.TemporalContext) and self.typed(source, E.SourceVersion))
            if valid:
                out["grounds"].extend(map(str, [period, issued, source]))
                out["qualifications"]["horizon"] = str(period)
                if self.strict_fidelity:
                    out["qualifications"].update(issued=str(issued), forecast_source=str(source))
            return None if valid else "Missing forecast, issue time, horizon or input provenance."
        if not valid or not self.sourced(items):
            return f"Missing scoped {use} or traceable evidence for it."
        out["evidence"].update({str(k): str(v) for k, v in self.sources(items).items()})
        out["grounds"].extend([*out["evidence"], *out["evidence"].values()])
        return None

    def transfer(self, record, prop, scope, out, decide):
        origin = self.one(record, E.transferSourceContext)
        source_use = self.literal(record, G.sourceUse)
        source_record = self.one(record, G.sourceRecord)
        source_prop = self.one(record, E.empiricalTransferPremise)
        warrant = self.one(record, E.empiricalTransferWarrant)
        bridges = self.terms(record, E.transferBridgePremise)
        difference = self.literal(record, G.materialDifferences)
        if (not self.typed(record, E.ContextTransferAssessment) or not origin or origin == scope
                or self.one(record, E.transferTargetContext) != scope
                or self.one(record, E.epistemicContext) != scope or self.one(record, ADOPT.targetProposition) != prop
                or self.literal(record, E.empiricalTransferStatus) != "supported" or not source_record
                or source_use not in {"model", "association", "observation", "empirical-cause"}
                or not source_prop or not warrant or not bridges or not difference):
            return "Missing supported source-to-target assessment, material differences or bridging conditions."
        for other in self.graph.subjects(ADOPT.targetProposition, prop):
            if (origin in self.terms(other, E.transferSourceContext) and scope in self.terms(other, E.transferTargetContext)
                    and self.literal(other, E.empiricalTransferStatus) != "supported"):
                return "A competing transfer assessment remains unresolved."
        source = decide(self.graph, source_use, source_prop, origin, source_record, explain=True)
        out["transfer"] = dict(origin=str(origin), target=str(scope), source=source, differences=difference,
                               bridges=strings(bridges))
        if not source["decision"].startswith("allow-"):
            return "The proposed source result is itself unresolved."
        route = self.warrant(warrant, prop, scope, causal=False, given=bridges | {source_prop})
        out["routes"] = [route]
        items = self.terms(record, E.hasEvidence)
        if (route["issues"] or prop == source_prop or not items or not self.sourced(items)
                or not set(strings(items)) <= route["evidence"].keys()
                or not set(strings(bridges | {source_prop})) <= set(route["premises"])):
            return " ".join(route["issues"]) or "Transfer warrant lacks the matching source result, bridge or evidence."
        for bridge in bridges:
            reviews = {r for r in self.terms(record, G.bridgeAssessment)
                       if self.one(r, E.assessmentTarget) == bridge and self.one(r, E.epistemicContext) == scope}
            if not reviews or not all(self.typed(r, E.EvidenceAssessment) and self.one(r, E.assessmentConclusion) == E.Supports
                                      and self.sourced(self.terms(r, E.hasEvidence))
                                      and (not self.strict_fidelity or metadata(self.graph, r) is not None)
                                      for r in reviews):
                return f"Bridge premise {bridge} lacks consistent, sourced support in the target setting."
            out["grounds"].extend(strings(reviews))
            out["material_records"].extend(strings(reviews))
            for review in reviews:
                out["bridge_evidence"].update({str(k): str(v) for k, v in self.sources(self.terms(review, E.hasEvidence)).items()})
        out["grounds"].extend([str(warrant), *source["grounds"], *route["evidence"], *route["evidence"].values(),
                               *out["bridge_evidence"], *out["bridge_evidence"].values()])
        out["warrants"][str(warrant)] = route["premises"]
        out["evidence"].update({item: version for item, version in route["evidence"].items() if URIRef(item) in items})
        out["supporting_evidence"].update({item: version for item, version in route["evidence"].items()
                                           if URIRef(item) not in items and item not in out["bridge_evidence"]})
        out["supporting_evidence"].update(route["supporting_evidence"])
        out["limitations"].extend(source["limitations"] + route["limitations"])
        out["qualifications"]["origin"] = str(origin)
        out["qualifications"]["differences"] = difference
        for key, value in source.get("qualifications", {}).items():
            if key.startswith("premise:"):
                out["qualifications"][key] = value
        for condition in [*strings(bridges), *source["premises"], *route["conditions"]]:
            out["qualifications"]["premise:" + condition] = condition
        return None


def evaluate(graph, use, prop, scope, record, explain, decide, *, strict_fidelity=False):
    review = Review(graph, strict_fidelity=strict_fidelity)
    out = dict(use=use, proposition=str(prop), scope=str(scope), record=str(record), grounds=[str(record)],
               model=None, premises={}, evidence={}, warrants={}, challenges=[], limitations=[],
               qualifications={}, dependence=[], routes=[], bridge_evidence={}, supporting_evidence={},
               material_records=[])
    if use in {"empirical-cause", "corroboration"}:
        error = review.causal(record, prop, scope, use, out)
    elif use in {"agreement", "contradiction"}:
        error = documentary_comparison(review, record, prop, scope, use, out)
    elif use == "transfer":
        error = review.transfer(record, prop, scope, out, decide)
    else:
        error = review.limited_use(record, prop, scope, use, out)
    if error is None and use == "transfer":
        error = cross_source_check(review, record, prop, scope, use, out)
    verdicts = {
        "agreement": ("allow-as-agreement", "Report the reviewed agreement between the sourced claims."),
        "contradiction": ("allow-as-contradiction", "Report the reviewed contradiction between the sourced claims."),
        "empirical-cause": ("allow-as-reviewed", "Report the causal assessment within its reviewed scope."),
        "corroboration": ("allow-as-corroborated", "The reviewed arguments provide independent corroboration."),
        "hypothesis": ("allow-as-hypothesis", "Present the proposed explanation as a hypothesis."),
        "observation": ("allow-as-observed", "Report the sourced observation in this setting."),
        "association": ("allow-as-association", "Report the association within the reviewed setting."),
        "prediction": ("allow-as-prediction", "Report the issued forecast within its horizon."),
        "transfer": ("allow-as-transferred", "Report the reviewed transfer subject to its bridging conditions."),
    }
    if use in {"association", "hypothesis", "prediction", "corroboration", "transfer", "agreement", "contradiction"}:
        out["qualifications"]["use"] = use
    out["decision"], out["reason"] = ("unresolved", error) if error else verdicts[use]
    out["limitations"].extend(strings(review.terms(record, E.assessmentCaveat)))
    for key in ("grounds", "challenges", "limitations", "material_records"):
        out[key] = sorted(set(out[key]))
    if explain:
        return out
    return {k: out[k] for k in ("decision", "reason", "use", "proposition", "scope", "grounds", "limitations")}
