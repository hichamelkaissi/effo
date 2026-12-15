"""FIR repair regressions: explicit links, scoped deduction and unseen settings.

All synthetic assertions remain in test graphs. Basel/FCA source documents
motivate the scenarios but are not asserted as universally applicable law.
"""
from __future__ import annotations

from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from scripts.plan_fir_competencies import LINKS, PHASES, PROFILE, FIR
from scripts.scoped_conditional_reasoning import derive_model_results

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]


def test_fir_manifest_links_span_all_six_modules():
    # Existing semantic terms only. Planning does not add new ontology vocabulary.
    assert len(PHASES) == 6
    assert PROFILE == FIR + 'fir-integration-profile'
    assert {x[1] for x in LINKS} >= {'functionSource', 'perimeterFunctionAccount',
        'supervisionPerimeterAccount', 'prudentialSupervisoryAccount',
        'exchangeSupervisoryAccount', 'exchangeOversightAccount'}
    assert all(x[6] != x[3] for x in LINKS)


@pytest.mark.parametrize('domain', ['insurance', 'payment-services', 'wildlife', 'new-scientific-paper'])
def test_fir_unseen_synthetic_connected_chain(domain):
    """This probes structural transfer only, NOT blind automatic understanding."""
    ns=Namespace('urn:effo:acceptance:'+domain+':')
    g=Graph()
    for instance, klass in ((ns.function,E.InstitutionalFunctionSpecification),
                            (ns.perimeter,E.RegulatoryPerimeterAssessment),
                            (ns.supervision,E.SupervisoryReviewSpecification),
                            (ns.prudential,E.PrudentialAssessmentSpecification),
                            (ns.exchange,E.InstitutionalInformationExchangeSpecification),
                            (ns.oversight,E.InstitutionalOversightSpecification)):
        g.add((instance,RDF.type,klass))
    links=((ns.function,E.functionSubject,ns.subject),
           (ns.function,E.functionContext,ns.context),
           (ns.perimeter,E.perimeterSubject,ns.subject),
           (ns.perimeter,E.perimeterContext,ns.context),
           (ns.perimeter,E.perimeterFunctionAccount,ns.function),
           (ns.perimeter,E.perimeterOversightAccount,ns.oversight),
           (ns.supervision,E.supervisionSubject,ns.subject),
           (ns.supervision,E.supervisionContext,ns.context),
           (ns.supervision,E.supervisionPerimeterAccount,ns.perimeter),
           (ns.supervision,E.supervisionOversightAccount,ns.oversight),
           (ns.prudential,E.prudentialSubject,ns.subject),
           (ns.prudential,E.prudentialContext,ns.context),
           (ns.prudential,E.prudentialSupervisoryAccount,ns.supervision),
           (ns.exchange,E.exchangeSender,ns.subject),
           (ns.exchange,E.exchangeContext,ns.context),
           (ns.exchange,E.exchangeSupervisoryAccount,ns.supervision),
           (ns.exchange,E.exchangeOversightAccount,ns.oversight),
           (ns.oversight,E.oversightSubject,ns.subject),
           (ns.oversight,E.oversightContext,ns.context))
    for triple in links:g.add(triple)
    from test_financial_institutions_regulation_fir7 import join
    assert len(join(g,ns.subject,ns.context))==1
    g.remove((ns.exchange,E.exchangeSupervisoryAccount,ns.supervision))
    assert not join(g,ns.subject,ns.context)
    g.add((ns.exchange,E.exchangeSupervisoryAccount,ns.supervision))
    g.remove((ns.exchange,E.exchangeOversightAccount,ns.oversight))
    assert not join(g,ns.subject,ns.context)


def _model_case(tag):
    n=Namespace('urn:effo:fir:conditional:'+tag+':')
    g=Graph()
    for triple in ((n.application,RDF.type,E.ModelApplication),
        (n.application,E.usesSpecification,n.model),
        (n.application,E.applicationContext,n.scope),
        (n.application,E.applicationRule,n.rule),
        (n.rule,RDF.type,E.ScopedInferenceRule),
        (n.rule,E.ruleSpecification,n.model),
        (n.rule,E.ruleContext,n.scope),
        (n.rule,E.rulePremise,n.rule_in_scope),
        (n.rule,E.rulePremise,n.assessed_evidence),
        (n.rule,E.ruleConclusion,n.conditional_conclusion)):
        g.add(triple)
    return g,n


@pytest.mark.parametrize('tag', ['financial-report', 'non-financial-governance'])
def test_fir_conditional_inference_does_not_promote_claims_to_truth(tag):
    g,n=_model_case(tag)
    # A source's publication, a reported claim and a rule do not adopt premises.
    g.add((n.report,RDF.type,E.SourceVersion))
    g.add((n.assertion,RDF.type,E.AssertionRecord))
    g.add((n.assertion,E.assertsContent,n.rule_in_scope))
    assert len(derive_model_results(g))==0
    g.add((n.application,E.applicationPremise,n.rule_in_scope))
    assert len(derive_model_results(g))==0
    g.add((n.application,E.applicationPremise,n.assessed_evidence))
    out=derive_model_results(g)
    assert n.conditional_conclusion in set(out.objects(None,E.resultContent))
    assert (n.conditional_conclusion,RDF.type,E.Proposition) not in out
    assert (n.conditional_conclusion,RDF.type,E.Proposition) not in g
    assert (n.subject,RDF.type,E.InstitutionalApplicability) not in out
    assert (n.subject,RDF.type,E.LegalRule) not in out
    # Change to a distinct legal or scientific setting: no transfer by default.
    g.remove((n.rule,E.ruleContext,n.scope))
    g.add((n.rule,E.ruleContext,n.other_scope))
    assert len(derive_model_results(g))==0


def test_fir_no_new_ontology_classes_in_acceptance_repair():
    module=ROOT/'ontology/domains/financial-institutions-regulation/fir-integration-profile.ttl'
    schema=Graph().parse(module,format='turtle')
    assert not list(schema.subjects(RDF.type,OWL.Class))
    assert not list(schema.subjects(RDF.type,OWL.ObjectProperty))
    assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
