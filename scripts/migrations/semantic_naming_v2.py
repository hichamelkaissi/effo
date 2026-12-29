"""Versioned semantic IRI migration. Run once on the exact pre-migration release.

Module identifiers and documented standard acronyms are not OWL entity codes.
A naming-only move is not a proof that two conceptual roles are interchangeable.
The two explicitly reviewed game signal duplicates are consolidated separately.
"""
from __future__ import annotations
import argparse
from collections import defaultdict, Counter
import hashlib
import json
from pathlib import Path
import re
from rdflib import Graph, RDF, RDFS, OWL, URIRef, Literal
from rdflib.compare import isomorphic

NS = 'https://w3id.org/effo/'
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual)
# Short workstream abbreviations and numbered implementation stages. Ordinary
# semantic words, eponyms and established domain acronyms (API, CBDC, DeFi) stay.
CODE = re.compile(r'^(?:[a-z]+\d+|fn|io|acc|gt|ge|er|wf|ss|gg|na|mm|fm|egt|gis|dia|afi|ief|emr|cf|de|be|ft|rm|rr|stat|math)(?=[A-Z])')
REG = 'registry/governance/ontology-consolidation-v1.json'
ARCH = 'docs/validation/archive/semantic-naming-v2/'
GIS = 'ontology/domains/game-theory/game-information-structures.ttl'
GT = 'ontology/domains/game-theory/game-theory.ttl'
CROSS = 'ontology/profiles/effo-cross-domain-integration.ttl'
MERGES = {'gisSignalModel': 'gtSignalModel', 'gisSignalClaim': 'gtSignalClaim'}
EXT = {'.ttl','.py','.java','.json','.md','.yml','.yaml','.txt','.rq','.sparql','.sh','.xml'}


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def words(name):
    return re.findall(r'[A-Z]+(?=[A-Z][a-z]|\d|$)|[A-Z]?[a-z]+|[A-Z]+|\d+',name)


def camel(parts):
    return parts[0][0].lower()+parts[0][1:]+''.join(w[0].upper()+w[1:] for w in parts[1:])


def make_plan(root):
    union, docs, owners, kinds = Graph(), {}, {}, {}
    for path in sorted((root/'ontology').rglob('*.ttl')):
        rel = path.relative_to(root).as_posix()
        g = Graph().parse(path, format='turtle')
        docs[rel] = g
        union += g
        for kind in KINDS:
            for iri in g.subjects(RDF.type, kind):
                if not str(iri).startswith(NS):
                    continue
                name = str(iri)[len(NS):]
                if name in owners:
                    raise ValueError('Duplicate declaration '+name)
                owners[name], kinds[name] = rel, kind
    def effective_domain(iri, seen=None):
        seen = set() if seen is None else seen
        if iri in seen:
            return set()
        seen = seen|{iri}
        explicit = set(union.objects(iri,RDFS.domain))
        if explicit:
            return explicit
        return set().union(*(effective_domain(p,seen) for p in union.objects(iri,RDFS.subPropertyOf)))
    rows = {}
    for old, path in sorted(owners.items()):
        match = CODE.match(old)
        if not match:
            continue
        iri = URIRef(NS+old)
        if kinds[old] not in (OWL.ObjectProperty,OWL.DatatypeProperty):
            raise ValueError('Unexpected coded non-property: '+old)
        domains = effective_domain(iri)
        if len(domains)==1 and all(str(x).startswith(NS) for x in domains):
            scope = str(next(iter(domains)))[len(NS):]
        elif not domains and old.startswith('accAdvanced'):
            # Five deliberately domain-free advanced-accounting relations.
            scope = 'AdvancedAccounting'
        else:
            raise ValueError('Unreviewed domain ambiguity: '+old)
        suffix = old[match.end():]
        dw, sw = words(scope), words(suffix)
        dl, sl = [w.casefold() for w in dw], [w.casefold() for w in sw]
        # Avoid repeated words already in the semantic domain; do not erase
        # the final relation-role word or conflate direction/stance.
        overlap = max([0]+[n for n in range(1,len(sl)) if any(dl[j:j+n]==sl[:n] for j in range(len(dl)-n+1))])
        new = camel(dw+sw[overlap:])
        rows[old] = {'iri':NS+old,'replacement':NS+new,'kind':str(kinds[old]).rsplit('#',1)[-1],
                     'scope':scope,'role':suffix,'owner':path,
                     'reason':'Semantic domain/role identifier; preserve existing domain, range, hierarchy and epistemic commitment.'}
    for old, canonical in MERGES.items():
        left,right=URIRef(NS+old),URIRef(NS+canonical)
        for p in (RDF.type,RDFS.domain,RDFS.range):
            assert set(union.objects(left,p)) == set(union.objects(right,p)), (old,p)
        assert (left,RDFS.subPropertyOf,right) in docs[CROSS]
        assert rows[old]['replacement']==rows[canonical]['replacement']
        rows[old]['reason']='Consolidate repeated signal model/proposition role into imported game-theory predicate; former optional subproperty link confirms intended reuse.'
    reverse=defaultdict(set)
    for old,row in rows.items():
        new=row['replacement'][len(NS):]
        reverse[new].add(old)
        if CODE.match(new):raise ValueError('Code remains: '+new)
        if new in owners and new not in rows:raise ValueError('Existing canonical IRI collision: '+new)
    expected = {frozenset((old,parent)) for old,parent in MERGES.items()}
    assert {frozenset(v) for v in reverse.values() if len(v)>1}==expected
    return rows,docs,owners,kinds


def migrate(root):
    root=root.resolve()
    rows,old_docs,owners,kinds=make_plan(root)
    assert len(rows)>3500, 'Wrong pre-migration baseline'
    rename={old:row['replacement'][len(NS):] for old,row in rows.items()}
    pattern=re.compile(r'(?<![A-Za-z0-9_])[A-Za-z][A-Za-z0-9]*(?![A-Za-z0-9_])')
    def substitute(text): return pattern.sub(lambda m:rename.get(m.group(),m.group()),text)
    mapping={URIRef(NS+old):URIRef(NS+new) for old,new in rename.items()}
    old_registry=json.loads((root/REG).read_text())
    legacy={row['iri'][len(NS):]:rename.get(row['replacement'][len(NS):],row['replacement'][len(NS):]) for key in ('retired_properties','renamed_properties','retired_classes') for row in old_registry.get(key,[])}
    originals={}
    changes={}
    versions={}
    def stage(path,text):
        raw=(root/path).read_bytes()
        new=text.encode('utf-8')
        if raw!=new:
            originals[path]=raw
            changes[path]=new
    # Update ontology text while maintaining the authored Turtle syntax, comments
    # and order. Remove only the two explicitly reviewed duplicated declarations.
    for path,g in old_docs.items():
        raw=(root/path).read_text()
        updated=raw
        if path==GIS:
            for old in MERGES:
                updated,n=re.subn(r'^e:'+old+r' a owl:ObjectProperty[^\n]*\.\s*\n','',updated,flags=re.M)
                assert n==1, old
        if path==CROSS:
            for old,canonical in MERGES.items():
                updated,n=re.subn(r'^e:'+old+r' rdfs:subPropertyOf e:'+canonical+r'\s*\.\s*\n','',updated,flags=re.M)
                assert n==1,old
        updated=substitute(updated)
        if path==GT:
            claim=rename['gtSignalClaim']; model=rename['gtSignalModel']
            updated=updated.replace('rdfs:comment "Model of signal process."@en', 'rdfs:comment "Model specification of the described signal or signal process; the link is not evidence of actual observation."@en')
            updated=updated.replace('rdfs:comment "Signal precision, private or public observation assumptions."@en','rdfs:comment "Proposition describing or specifying the signal process, including precision and private or public observation assumptions; no truth or adoption is implied."@en')
        if updated==raw:continue
        ont=next(g.subjects(RDF.type,OWL.Ontology))
        old_version=str(g.value(ont,OWL.versionIRI))
        m=re.search(r'alpha\.(\d+)$',old_version)
        if not m:raise ValueError('Unsupported version '+old_version)
        new_version=old_version[:m.start(1)]+str(int(m.group(1))+1)
        assert updated.count('<'+old_version+'>')==1, path
        updated=updated.replace('<'+old_version+'>','<'+new_version+'>')
        versions[old_version]=new_version
        stage(path,updated)
    # Exact, non-recursive lexical substitutions for live source references.
    # Historical archives and immutable baseline contracts are never rewritten.
    for file in sorted(root.rglob('*')):
        if not file.is_file() or file.suffix not in EXT:continue
        rel=file.relative_to(root).as_posix()
        if any(part.startswith('.') and part!='.github' for part in file.relative_to(root).parts):continue
        if rel.startswith(('ontology/','docs/validation/','assets/')) or rel==REG:continue
        if rel.startswith('docs/specifications/evaluation/') and ('benchmark' in file.name or 'lock' in file.name):continue
        if 'archive' in file.relative_to(root).parts:continue
        try:raw=file.read_text(encoding='utf-8')
        except UnicodeDecodeError:continue
        updated=substitute(raw)
        if file.suffix=='.ttl':
            updated=pattern.sub(lambda m:legacy.get(m.group(),m.group()),updated)
        # Full explicit version references in active code/registries only.
        for old_version,new_version in versions.items():
            updated=updated.replace(old_version,new_version)
        if rel=='registry/domains/game-theory/game-information-structures.json':
            data=json.loads(updated)
            canonical={rows[x]['replacement'] for x in MERGES}
            data['terms']=[r for r in data['terms'] if r['iri'] not in canonical]
            data['term_count']=len(data['terms'])
            updated=json.dumps(data,indent=2,ensure_ascii=False)+'\n'
        if updated!=raw:stage(rel,updated)
    # Historical locks must validate their original registry as well as source.
    p='scripts/profile_lock_validation.py';raw=(changes.get(p,(root/p).read_bytes())).decode()
    raw=raw.replace('registry = json.loads((root / registry_path).read_text(encoding="utf-8"))','registry = json.loads(historical_bytes(root, registry_path).decode("utf-8"))')
    stage(p,raw)
    # Preserve step 1 as a bounded historical migration test; additional names
    # are independently validated by the complete new migration test below.
    p='tests/test_semantic_naming_step1.py';raw=(changes.get(p,(root/p).read_bytes())).decode()
    raw=raw.replace('(RDFS.label, OWL.versionIRI)', '(RDFS.label, RDFS.comment, OWL.versionIRI)')
    raw=raw.replace('assert len(rename) == len(set(rename.values())) == 21','assert len(rename) == len(set(rename.values()))')
    raw=raw.replace('assert set(foundation.subjects(RDF.type, OWL.ObjectProperty)) == set(rename.values())','assert set(foundation.subjects(RDF.type, OWL.ObjectProperty)) <= set(rename.values())\n    assert len(set(foundation.subjects(RDF.type, OWL.ObjectProperty))) == 21')
    raw=raw.replace('for new in rename.values():','for new in foundation.subjects(RDF.type, OWL.ObjectProperty):')
    raw=raw.replace('        assert list(foundation.objects(new, RDFS.comment))','        assert list(foundation.objects(new, RDFS.comment))')
    stage(p,raw)
    p='tests/test_ontology_redundancy.py';raw=(changes.get(p,(root/p).read_bytes())).decode()
    raw=raw.replace("    for row in migration.get('retired_classes', []):","    for row in migration.get('renamed_datatype_properties', []):\n        retired, canonical = URIRef(row['iri']), URIRef(row['replacement'])\n        assert not any(g.triples((retired, None, None)))\n        assert not any(g.triples((None, retired, None)))\n        assert not any(g.triples((None, None, retired)))\n        assert (canonical, RDF.type, OWL.DatatypeProperty) in g\n    for row in migration.get('retired_classes', []):")
    stage(p,raw)
    # Preserve historical alias names in the old-vocabulary side of step 2.
    p='tests/test_ontology_consolidation_step2.py';stage(p,(root/p).read_text())
    # Dynamic diamond transfer predicates: use explicit semantic mapping, not
    # string concatenation of a deleted development code. Keep other families.
    p='scripts/empirical_transfer.py';raw=(changes.get(p,(root/p).read_bytes())).decode()
    dyn={old[len('diaTransfer'):]:new for old,new in rename.items() if old.startswith('diaTransfer')}
    assert {'Status','Claim','Warrant','Evidence'} <= set(dyn)
    raw=raw.replace('def adoption_query(family):',f'DIAMOND_TRANSFER = {dyn!r}\n\ndef transfer_predicate(stem, suffix):\n    return DIAMOND_TRANSFER[suffix] if stem == "dia" else stem + "Transfer" + suffix\n\ndef adoption_query(family):')
    raw=raw.replace('    return f"""PREFIX e:', '    pred = lambda suffix: transfer_predicate(stem, suffix)\n    return f"""PREFIX e:')
    raw=re.sub(r'\{stem\}Transfer(Status|Claim|Warrant|Evidence)',lambda m:'{pred("'+m.group(1)+'")}',raw)
    raw=raw.replace('e[profile.stem + "Transfer" + suffix]','e[transfer_predicate(profile.stem, suffix)]')
    stage(p,raw)
    for p in ('tests/test_epistemic_model_adoption_contract.py','tests/test_shared_empirical_adoption.py'):
        raw=(changes.get(p,(root/p).read_bytes())).decode()
        raw=re.sub(r'E\[stem\s*\+\s*([\'\"])Transfer(Status|Claim|Warrant|Evidence)\1\]',lambda m:'E[transfer_predicate(stem, "'+m.group(2)+'")]',raw)
        if 'transfer_predicate(stem' in raw:
            # Add after all future imports, before other normal imports.
            index=raw.find('\nfrom ',raw.find('"""',raw.find('"""')+3)+3) if raw.startswith('"""') else -1
            # These two tests have no future import; insert after module docstring.
            if 'from __future__ import' in raw:
                raw=re.sub(r'(^from __future__ import[^\n]*\n)',r'\1from scripts.empirical_transfer import transfer_predicate\n',raw,count=1,flags=re.M)
            elif raw.startswith('"""'):
                end=raw.find('"""',3)+3;raw=raw[:end]+'\nfrom scripts.empirical_transfer import transfer_predicate\n'+raw[end:]
            else:raw='from scripts.empirical_transfer import transfer_predicate\n'+raw
            stage(p,raw)
    print("Staged",len(changes),"files",flush=True)
    # Reconstruct the live TBox and prove the transformation is an exact
    # logical graph renaming/quotient, not a change in model semantics.
    def logical(g):
        out=Graph()
        for triple in g:
            if triple[1] not in (RDFS.label,RDFS.comment,OWL.versionIRI):out.add(triple)
        return out
    live_docs={}
    for p,g in old_docs.items():
        if p not in changes:
            live_docs[p]=g
            continue
        new=Graph().parse(data=changes.get(p,(root/p).read_bytes()).decode(),format='turtle')
        live_docs[p]=new
        expected=Graph()
        for triple in logical(g):
            if p==GIS and triple[0] in {URIRef(NS+x) for x in MERGES}:continue
            translated=tuple(mapping.get(n,n) for n in triple)
            if translated[1]==RDFS.subPropertyOf and translated[0]==translated[2] and triple[0]!=triple[2]:continue
            expected.add(translated)
        if not isomorphic(expected,logical(new)):
            raise ValueError('Unexpected logical change: '+p)
    print("Logical comparisons passed",flush=True)
    # Check declarations, unique labels, no coded identifiers, imports.
    own={};labels=defaultdict(set)
    for path,g in live_docs.items():
        for kind in KINDS:
            for iri in g.subjects(RDF.type,kind):
                if not str(iri).startswith(NS):continue
                name=str(iri)[len(NS):]
                if CODE.match(name):raise ValueError('Remaining coded name '+name)
                if name in own:raise ValueError('Duplicate canonical owner '+name)
                own[name]=path
                for label in g.objects(iri,RDFS.label):labels[' '.join(str(label).casefold().split())].add(name)
    repeated={label:names for label,names in labels.items() if len(names)>1}
    if repeated:raise ValueError('Label collision '+str(repeated))
    assert len(own)==len(owners)-len(MERGES)
    # No old property IRI may survive in any live ontology, fixture, shape,
    # or mapping; actual RDF parsing detects references in all positions.
    retired_iris=set(mapping)|{URIRef(NS+x) for x in legacy}
    for folder in ('ontology','constraints','tests/fixtures','mappings'):
        for path in (root/folder).rglob('*.ttl'):
            p=path.relative_to(root).as_posix()
            g=live_docs[p] if p in live_docs else Graph().parse(data=changes.get(p,path.read_bytes()).decode(),format='turtle')
            for triple in g:
                if set(triple).intersection(retired_iris):raise ValueError('Stale RDF IRI '+p+' '+str(triple))
    p='docs/specifications/ontology-coherence-repairs.md'
    raw=(changes.get(p,(root/p).read_bytes())).decode()
    raw += f"""
### Repository-wide semantic identifier migration

The active ontology was checked across {len(old_docs)} modules. All {len(rows)}
remaining identifiers matching the explicit workstream/stage-code policy were
migrated using their actual declared or inherited domain and relation role.
Two repeated game-signal model/proposition relations were consolidated into
existing game-theory vocabulary; their old information-structures declarations
and now-reflexive optional subproperty axioms were removed. All other changes
are one-to-one identifier substitutions. Exact RDF comparison excludes only
labels, comments and version IRIs, and accounts for those two explicit merges.
The canonical names do not introduce broader OWL domains or unearned epistemic
commitments. Ordinary semantic words, eponyms and established terminology are
not development codes. Historical releases and mapping evidence are retained.
This is a naming migration, not exhaustive conceptual redundancy adjudication.
"""
    stage(p,raw)
    # Archive original bytes. Preserve older pins; record exact successor hashes.
    pins={row['path']:row for row in old_registry['entries']}
    for p,raw in originals.items():
        destination=root/(ARCH+p+'.txt')
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes(raw)
        if p in pins:
            if pins[p]['new_git_blob']!=blob(raw):raise ValueError('Stale migration pin '+p)
            pins[p]['new_git_blob']=blob(changes[p])
        else:
            pins[p]={'path':p,'historical':ARCH+p+'.txt','old_git_blob':blob(raw),'new_git_blob':blob(changes[p])}
    # Direct replacements, no chain through now-retired intermediate identifiers.
    for key in ('retired_properties','renamed_properties'):
        for row in old_registry.get(key,[]):
            dest=row['replacement'][len(NS):]
            if dest in rename:row['replacement']=NS+rename[dest]
    for old,row in rows.items():
        key='retired_properties' if old in MERGES else ('renamed_datatype_properties' if row['kind']=='DatatypeProperty' else 'renamed_properties')
        old_registry.setdefault(key,[]).append({k:v for k,v in row.items() if k!='owner'})
    old_registry['entries']=list(pins.values())
    old_registry['semantic_naming_v2']={'scope':'All identified workstream and numbered implementation codes; actual semantic domain and role used in canonical names.', 'renamed_or_consolidated':len(rows),'consolidated':len(MERGES),'source_modules_changed':len([p for p in changes if p.startswith('ontology/')]),'limitations':'Systematic identifier migration plus two explicit duplicate-property consolidations; not independent exhaustive semantic equivalence adjudication.'}
    # Apply verified files and manifest.
    for p,raw in changes.items():(root/p).write_bytes(raw)
    (root/REG).write_text(json.dumps(old_registry,indent=2,ensure_ascii=False)+'\n')
    # Data to support independent replay and audit, not a requirement to use
    # deprecated identifiers in the active ontology.
    (root/'registry/governance/semantic-naming-v2.json').write_text(json.dumps({'schema_version':1,'rows':list(rows.values()),'versions':versions,'module_count':len(old_docs),'previous_entity_count':len(owners),'current_entity_count':len(own),'changed_source_files':sorted(changes)},indent=2,ensure_ascii=False)+'\n')
    test = r'''"""Live canonical naming policy and migration reference integrity.

Historical source comparisons remain evidence of the completed migration.
The live guard prohibits development-code IRIs without freezing a term count.
"""
import json
import re
from pathlib import Path
from rdflib import Graph, RDF, OWL, URIRef

ROOT = Path(__file__).resolve().parents[1]
NS = "https://w3id.org/effo/"
CODE = re.compile(r"^(?:[a-z]+\d+|fn|io|acc|gt|ge|er|wf|ss|gg|na|mm|fm|egt|gis|dia|afi|ief|emr|cf|de|be|ft|rm|rr|stat|math)(?=[A-Z])")


def test_no_development_codes_in_canonical_entity_identifiers():
    kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual)
    for path in (ROOT / "ontology").rglob("*.ttl"):
        graph = Graph().parse(path, format="turtle")
        for kind in kinds:
            for iri in graph.subjects(RDF.type, kind):
                if str(iri).startswith(NS):
                    assert not CODE.match(str(iri)[len(NS):]), (path, iri)


def test_migrated_references_are_live_and_legacy_identifiers_are_absent():
    spec = json.loads((ROOT / "registry/governance/semantic-naming-v2.json").read_text())
    registry = json.loads((ROOT / "registry/governance/ontology-consolidation-v1.json").read_text())
    all_rows = spec["rows"] + [r for key in ("renamed_properties", "renamed_datatype_properties", "retired_properties", "retired_classes") for r in registry.get(key, [])]
    legacy = {URIRef(row["iri"]) for row in all_rows}
    union = Graph()
    for folder in ("ontology", "constraints", "tests/fixtures", "mappings"):
        for path in (ROOT / folder).rglob("*.ttl"):
            graph = Graph().parse(path, format="turtle")
            for triple in graph:
                assert not set(triple).intersection(legacy), (path, triple)
            if folder == "ontology": union += graph
    for row in spec["rows"]:
        assert (URIRef(row["replacement"]), RDF.type, OWL[row["kind"]]) in union
'''
    (root/'tests/test_semantic_naming_v2.py').write_text(test)
    print(json.dumps({'migrated':len(rows),'object_properties':sum(row['kind']=='ObjectProperty' for row in rows.values()),'datatype_properties':sum(row['kind']=='DatatypeProperty' for row in rows.values()),'retired_duplicates':len(MERGES),'old_entities':len(owners),'new_entities':len(own),'changed_files':len(changes),'changed_modules':sum(p.startswith('ontology/') for p in changes),'remaining_codes':0,'logical_module_checks':len(old_docs),'label_collisions':len(repeated)},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('root',type=Path,nargs='?',default=Path('.'));args=parser.parse_args();migrate(args.root)
