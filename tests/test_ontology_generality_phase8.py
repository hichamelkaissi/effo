from scripts.review_ontology_generality import review


def test_review_distinguishes_named_terms_and_anonymous_restrictions(tmp_path):
    d=tmp_path/'ontology'; d.mkdir()
    p=d/'a.ttl'
    p.write_text('''@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix e: <urn:test:> .
e:A a owl:Class ; rdfs:subClassOf [ a owl:Restriction ; owl:onProperty e:p ; owl:someValuesFrom e:B ] .
e:p a owl:ObjectProperty .''')
    before=p.read_bytes(); r=review(tmp_path)
    assert r['ontology_modules'][0]['named_terms']==2
    assert r['ontology_modules'][0]['axiom_counts']['someValuesFrom']==1
    assert p.read_bytes()==before


def test_review_flags_overlap_without_merging(tmp_path):
    d=tmp_path/'ontology'; d.mkdir()
    prefix='@prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> . '
    (d/'a.ttl').write_text(prefix+'<urn:A> a owl:Class ; rdfs:label "Risk"@en .')
    (d/'b.ttl').write_text(prefix+'<urn:A> a owl:Class . <urn:B> a owl:Class ; rdfs:label "risk"@en .')
    r=review(tmp_path)
    assert len(r['repeated_declarations']['urn:A'])==2
    assert r['shared_labels'][0]['terms']==['urn:A','urn:B']


def test_optional_constraints_are_reported_separately(tmp_path):
    d=tmp_path/'constraints'; d.mkdir()
    (d/'a.ttl').write_text('@prefix sh: <http://www.w3.org/ns/shacl#> . <urn:s> sh:minCount 1 ; sh:maxCount 2 .')
    r=review(tmp_path)
    assert not r['ontology_modules']
    assert r['constraint_profiles'][0]['counts']['minCount']==1
