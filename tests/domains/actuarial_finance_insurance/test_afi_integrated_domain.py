"""AFI1-AFI10 integration: reproducible source signatures and local import closure.

Full repository EFFO imports, independent OWL DL profile and HermiT still require
GitHub Actions or an EFFO checkout; this isolated package has only AFI modules.
"""
from pathlib import Path
from collections import defaultdict
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/actuarial-finance-insurance'
E=Namespace('https://w3id.org/effo/')
PREFIX='https://w3id.org/effo/ontology/domains/actuarial-finance-insurance'
PROFILE=URIRef(PREFIX)
STEMS={
'AFI1':'foundations', 'AFI2':'loss-models','AFI3':'life-contingencies',
'AFI4':'nonlife-pricing','AFI5':'claims-reserving','AFI6':'reinsurance-risk-sharing',
'AFI7':'pensions-longevity','AFI8':'enterprise-risk-capital',
'AFI9':'valuation-hedging','AFI10':'epistemic-generalisation'}
FILES={URIRef(PREFIX+'-'+stem):D/('actuarial-finance-insurance-'+stem+'.ttl') for stem in STEMS.values()}

@pytest.fixture(scope='module')
def profile():return Graph().parse(D/'actuarial-finance-insurance.ttl',format='turtle')
@pytest.fixture(scope='module')
def modules():return {iri:Graph().parse(path,format='turtle') for iri,path in FILES.items()}
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/'docs/domains/actuarial-finance-insurance/afi-vocabulary-register.json').read_text(encoding='utf-8'))

def test_profile_is_explicit_import_only(profile):
 assert set(profile.subjects(RDF.type,OWL.Ontology))=={PROFILE}
 assert (PROFILE,OWL.versionIRI,URIRef(PREFIX+'/0.1.0-alpha.1')) in profile
 assert set(profile.objects(PROFILE,OWL.imports))==set(FILES)
 assert not any(list(profile.subjects(RDF.type,x)) for x in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual))
 for p in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.disjointWith,OWL.allValuesFrom,OWL.hasValue):
  assert not list(profile.triples((None,p,None)))

def test_all_ten_files_wellformed_and_unique_ontology_iris(modules):
 assert len(modules)==10
 for iri,g in modules.items():
  assert set(g.subjects(RDF.type,OWL.Ontology))=={iri}
  assert len(list(g.objects(iri,OWL.versionIRI)))==1


def test_registry_owns_every_signature_exactly_once(modules,register):
 registry_owners=defaultdict(list)
 real_owners=defaultdict(list)
 assert set(register['phase_history'])==set(STEMS)
 assert set(register['ontology_iris'])==set(STEMS)
 for phase,stem in STEMS.items():
  iri=URIRef(PREFIX+'-'+stem)
  assert register['ontology_iris'][phase]==str(iri)
  g=modules[iri]
  for kind,key in [(OWL.Class,'classes'),(OWL.ObjectProperty,'object_properties'),(OWL.DatatypeProperty,'datatype_properties')]:
   observed=sorted(str(x)[len(str(E)):] for x in g.subjects(RDF.type,kind) if str(x).startswith(str(E)))
   assert observed==register['phase_history'][phase][key],phase+':'+key
   for term in observed:
    registry_owners[(kind,term)].append(phase)
    real_owners[(kind,term)].append(phase)
 assert registry_owners==real_owners
 assert all(len(owners)==1 for owners in real_owners.values())
 for attr,kind in [('new_classes',OWL.Class),('new_object_properties',OWL.ObjectProperty),('new_datatype_properties',OWL.DatatypeProperty)]:
  assert set(register[attr])=={term for (k,term) in registry_owners if k==kind}
 # Exact registry/OWL equality above, rather than an obsolete minting quota.
 assert 'insuranceExperienceAccountContext' in register['new_object_properties']
 assert 'afi3ExperienceContext' not in register['new_object_properties']
 assert not register['new_datatype_properties']
 assert not ({term for (kind,term) in real_owners if kind==OWL.Class}&{term for (kind,term) in real_owners if kind==OWL.ObjectProperty})


def test_local_imports_resolve_and_are_acyclic(modules,profile):
 remaining=set(FILES)
 visited=set();active=set()
 def dfs(iri):
  if iri in visited:return
  assert iri not in active,('cyclic AFI imports',iri)
  assert iri in modules
  active.add(iri)
  for target in modules[iri].objects(iri,OWL.imports):
   if str(target).startswith(PREFIX+'-'):
    assert target in modules,('internal AFI import missing',target)
    dfs(target)
  active.remove(iri);visited.add(iri)
 for iri in profile.objects(PROFILE,OWL.imports):dfs(iri)
 assert visited==remaining


def test_external_imports_reference_canonical_effo_names(modules):
 external={str(iri) for root,g in modules.items() for iri in g.objects(root,OWL.imports) if iri not in FILES}
 assert external=={
   'https://w3id.org/effo/ontology/core/decisions',
   'https://w3id.org/effo/ontology/core/financial-instruments',
   'https://w3id.org/effo/ontology/extensions/epistemology/guarded-cross-domain-generalisation',
   'https://w3id.org/effo/ontology/extensions/scoped-conditional-inference',
   'https://w3id.org/effo/ontology/epistemic-evaluation',
 }


def test_shared_vocabulary_crossphase_range_domain_exist_locally_or_intended_external(modules):
 merged=Graph()
 for g in modules.values():merged+=g
 declared=set(merged.subjects(RDF.type,OWL.Class))
 props=set(merged.subjects(RDF.type,OWL.ObjectProperty))
 refs={x for pred in (RDFS.domain,RDFS.range,RDFS.subClassOf) for _,_,x in merged.triples((None,pred,None)) if isinstance(x,URIRef)}
 assert all(str(x).startswith(str(E)) for x in refs)
 assert not refs&props
 for x in refs:
  if x not in declared:
   assert not str(x).split('/')[-1].startswith('afi10')


def test_no_ontology_level_truth_or_legal_promotion(modules):
 for iri,g in modules.items():
  assert not list(g.triples((None,OWL.sameAs,None)))
  assert not list(g.triples((None,OWL.equivalentClass,None)))
  assert not list(g.triples((None,OWL.oneOf,None)))
  assert not list(g.triples((None,OWL.hasKey,None)))
  # AFI10 has precisely three information-indexing property chains; no other AFI chains.
  n=len(list(g.triples((None,OWL.propertyChainAxiom,None))))
  assert n==(3 if str(iri).endswith('epistemic-generalisation') else 0)


def test_shacl_files_parse_and_only_advisory():
 sh=Namespace('http://www.w3.org/ns/shacl#')
 for file in (ROOT/'constraints/domains/actuarial-finance-insurance').glob('*.shacl.ttl'):
  g=Graph().parse(file,format='turtle')
  assert list(g.subjects(RDF.type,sh.NodeShape)),file
  for s in g.subjects(RDF.type,sh.NodeShape):
   assert all(g.value(q,sh.severity) in (sh.Info,sh.Warning) for q in g.objects(s,sh.property)),file
