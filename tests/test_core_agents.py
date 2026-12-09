"""Phase 2.2a scoped agent competency, explicit validation and lock tests."""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, Literal
from rdflib.collection import Collection
from rdflib.compare import isomorphic
from scripts.validate_core_agents import (E, ROOT, MODULE, agents_closure, schema_graph,
    validate, role_at, applicable_rules)
from scripts.validate_expressions import parse, validate as expressions
from scripts.validate_science import validate as science, contextual_roles
from scripts.validate_provenance import validate as provenance
from scripts.validate_temporal import DATE
from scripts.dependency_lock import verify
F=Namespace(str(E)+'fixture/core/agents/')


def data(): return parse(ROOT/'tests/fixtures/core_agents_positive.ttl')


def test_agents_separate_locked_closure():
    base=verify(ROOT); core=agents_closure()
    assert len(base['modules'])==5 and len(core['modules'])==6
    assert set(core['modules'])-set(base['modules'])=={str(E['ontology/core/agents'])}
    assert {k:core['modules'][k] for k in base['modules']}==base['modules']


def test_agents_lock_rejects_byte_drift(tmp_path):
    import shutil
    for entry in agents_closure()['modules'].values():
        p=tmp_path/entry['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/entry['path'],p)
    from scripts.validate_core_agents import LOCK
    from scripts.dependency_lock import LOCK as FOUNDATION_LOCK
    for path in (LOCK,FOUNDATION_LOCK):
        p=tmp_path/path;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,p)
    agents_closure(tmp_path)
    with (tmp_path/MODULE).open('a') as f: f.write('\n# changed bytes\n')
    with pytest.raises(ValueError,match='Core agents lock mismatch'): agents_closure(tmp_path)


def test_agents_registry_no_collisions():
    g=parse(ROOT/MODULE); registry=json.loads((ROOT/'registry/core/agents-terms.json').read_text())['terms']
    ids={URIRef(row['iri']) for row in registry}
    assert len(ids)==len(registry)==36
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.NamedIndividual) for s in g.subjects(RDF.type,k)}
    base=Graph()
    for x in verify(ROOT)['modules'].values():base+=parse(ROOT/x['path'])
    assert not ids & set(base.subjects())
    for row in registry:
        term=URIRef(row['iri']);assert str(g.value(term,RDFS.label))==row['label']
        assert str(g.value(term,RDFS.comment))==row['definition']
    assert isomorphic(g,Graph().parse(data=g.serialize(format='turtle'),format='turtle'))


def test_ecq001_actual_and_model():
    g=data(); validate(g)
    rows=g.query('''PREFIX e: <https://w3id.org/effo/> SELECT ?actual ?representative ?spec WHERE { ?actual a e:Household . ?representative a e:RepresentativeHousehold ; e:representedInSpecification ?spec . }''')
    assert set(map(tuple,rows))=={(F.household,F.representative,F.specification)}
    assert F.household!=F.representative


def test_ecq003_choice_and_assumption():
    g=data();before=set(g);validate(g)
    expressions(parse(ROOT/'tests/fixtures/core_agents_registry.ttl'),g,schema_graph());science(g);provenance(g)
    assert g.value(F.choicePattern,E.choicePatternAgent)==F.person
    assert g.value(F.choicePattern,E.choicePatternProposition)==F.cycleProp
    atoms=list(Collection(g,g.value(F.cycle,E.operands)))
    assert atoms==[F.ab,F.bc,F.ca]
    assert [(g.value(n,E.subjectResource),g.value(n,E.objectResource)) for n in atoms]==[(F.alternativeA,F.alternativeB),(F.alternativeB,F.alternativeC),(F.alternativeC,F.alternativeA)]
    assert contextual_roles(g,F.specification,E.AssumptionRole)=={(F.assumption,F.rationalityProp)}
    assert g.value(F.rationalityAtom,E.subjectResource)==F.representative
    assert g.value(F.rationalityAtom,E.objectResource)==F.completeTransitivePreferences
    assert set(g)==before and not list(g.triples((None,F.assumedBehaviour,None)))


@pytest.mark.parametrize('context,day,expected',[(F.arrangementX,'2025-12-31',{(F.borrow,E.BorrowerRole,'DefiniteInside')}),(F.arrangementY,'2026-01-01',{(F.lend,E.LenderRole,'DefiniteInside')}),(F.arrangementX,'2026-01-01',set()),(F.arrangementY,'2025-12-31',set()),(F.arrangementX,'2027-01-01',set())])
def test_ecq005_006_role_context(context,day,expected):
    g=data();before=set(g);assert role_at(g,F.bank,context,day,DATE)==expected;assert set(g)==before


def test_ecq007_rule_change():
    g=data(); before=set(g)
    assert applicable_rules(g,F.bank,'2025-12-31',DATE)=={(F.applicationOld,F.ruleOld,'DefiniteInside'),(F.applicationConvention,F.convention,'Indeterminate')}
    assert applicable_rules(g,F.bank,'2026-01-01',DATE)=={(F.applicationNew,F.ruleNew,'DefiniteInside'),(F.applicationConvention,F.convention,'Indeterminate')}
    assert (F.bank,RDF.type,E.Organisation) in g and set(g)==before


def test_agents_unknown_validity_not_absence():
    g=data();g.set((F.borrow,E.economicRoleValidity,F.unknown))
    assert role_at(g,F.bank,F.arrangementX,'2026-01-01',DATE)=={(F.borrow,E.BorrowerRole,'Indeterminate')}


@pytest.mark.parametrize('node,predicate,replacement',[(F.representative,E.representedInSpecification,None),(F.representative,E.representedInSpecification,F.bank),(F.borrow,E.economicRoleValidity,None),(F.borrow,E.economicRoleValidity,F.atemporal),(F.borrow,E.roleType,F.unregistered),(F.borrow,E.roleBearer,F.representative),(F.applicationOld,E.applicableInstitutionalRule,F.bank),(F.applicationOld,E.institutionalValidity,F.atemporal),(F.choicePattern,E.choicePatternProposition,F.firm),(F.choicePattern,E.choicePatternAgent,F.population)])
def test_agents_reject_malformed(node,predicate,replacement):
    g=data();g.remove((node,predicate,None))
    if replacement is not None:g.add((node,predicate,replacement))
    with pytest.raises(ValueError):validate(g)


@pytest.mark.parametrize('node,kind',[(F.representative,E.Household),(F.bank,E.InstitutionalRule),(F.population,E.IndividualAgent),(F.person,E.CollectiveAgent)])
def test_agents_reject_category_collision(node,kind):
    g=data();g.add((node,RDF.type,kind))
    with pytest.raises(ValueError):validate(g)


def test_agents_untyped_role_rejected():
    g=data();g.remove((F.borrow,RDF.type,E.EconomicRoleAssignment));g.remove((F.borrow,E.economicRoleValidity,None))
    with pytest.raises(ValueError):validate(g)


def test_agents_instance_subclass_forgery_rejected():
    g=data();g.remove((F.bank,RDF.type,None));g.add((F.bank,RDF.type,F.fakeAgent));g.add((F.fakeAgent,RDFS.subClassOf,E.EconomicAgent))
    with pytest.raises(ValueError):validate(g)


@pytest.mark.parametrize('defect',[None,'role','institution','representation','choice'])
def test_agents_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=data()
    changes={'role':(F.borrow,E.economicRoleValidity),'institution':(F.applicationOld,E.applicableInstitutionalRule),'representation':(F.representative,E.representedInSpecification),'choice':(F.choicePattern,E.choicePatternProposition)}
    if defect:g.remove((*changes[defect],None))
    schema=schema_graph();shapes=parse(ROOT/'constraints/core/agents.ttl')
    conforms,_,_=pyshacl.validate(g+schema,shacl_graph=shapes,inference='none')
    assert conforms is (defect is None)


def test_agents_evidence_requires_actual_outcomes():
    from scripts.core_evidence import agents_evidence
    manifest=json.loads((ROOT/'docs/specifications/core/agents-evidence-contract.json').read_text())
    rows=manifest['contracts']
    missing=agents_evidence(ROOT,{})
    assert len(missing)==8 and all(x['status']=='partial_or_unavailable' for x in missing)
    cases={tuple(case.split('::',1)):'passed' for row in rows for case in row['python_cases']}
    controls=[control for row in rows for control in row['owl_controls']]
    assert any(x['status']=='partial_or_unavailable' for x in agents_evidence(ROOT,cases))
    result=agents_evidence(ROOT,cases,controls)
    assert all(x['status']=='bounded_controls_passed' and not x['release_certified'] for x in result)
