"""Trace a recorded objection from its warrant to a scoped sentence."""
from pathlib import Path
import sys

from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "tests")]
from scripts.answer_xray import audit
from test_evidence_review import E, G, GateReviewTests, X

schema = Graph().parse(root / "effo-complete.ttl", format="turtle")
for kind in (E.GuardianAuthorityScope, E.GuardianInferenceChallenge, E.CandidateDefeaterRecord, E.GuardianRelianceRecord):
    assert (kind, RDF.type, OWL.Class) in schema

case = GateReviewTests()
case.setUp()
case.add("""
  x:authority a e:GuardianAuthorityScope ; e:guardianScopeSource x:version ;
      e:guardianScopeProposition x:payment ; e:guardianScopeDescription "Recorded subsidy payments." .
  x:payment a e:Proposition . x:claim a e:Proposition .
  x:reliance a e:GuardianRelianceRecord ; e:guardianReliantAgent x:agency ;
      e:guardianReliedProposition x:claim ; e:guardianRelianceDescription "Preparation of a budget." .
  x:agency a e:EconomicAgent .
""")
case.objection()
case.second_route()
case.add("x:o a e:GuardianInferenceChallenge . x:def a e:CandidateDefeaterRecord .")
sentence = "In the study population, the subsidy raised employment."
reading = dict(use="empirical-cause", record=str(X.r), scope=str(X.ctx), proposition=str(X.claim),
               clause="the subsidy raised employment.", qualifiers=[["scope", "in the study population,"]])

def outcome():
    decision = case.gate()
    wording = audit(case.graph, sentence, [reading])["decision"]
    assert str(X.o) in decision["challenges"]
    return decision["decision"], wording, decision["warrants"]

before = outcome()
case.independence()
reviewed = outcome()
assert before[:2] == ("unresolved", "hold")
assert reviewed == ("allow-as-reviewed", "release", {str(X.w2): [str(X.p2)]})
assert audit(case.graph, "The subsidy raised employment.", [reading])["decision"] == "hold"
case.graph.set((X.investigation, G.threat, Literal("attrition")))
other_threat = outcome()
assert other_threat[:2] == ("unresolved", "hold")
assert case.graph.value(X.reliance, E.guardianReliedProposition) == X.claim
print("Open miscoding objection, without an independence review:", before[:2])
print("Second warrant reviewed for miscoding:", reviewed[:2])
print("Independence review for attrition instead:", other_threat[:2])
