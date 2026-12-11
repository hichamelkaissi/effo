#!/usr/bin/env python3
"""Local, fail-closed EFFO CI repair. Not a repository artifact."""
from pathlib import Path
import argparse
import difflib
import hashlib
import sys
from zipfile import ZipFile, ZIP_DEFLATED

JAVA = 'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java'
PYTEST = 'tests/test_specialised_reasoning_closure.py'
C4 = 'tests/test_corporate_finance_c4.py'
BASE_BLOBS = {
    JAVA: '8fd5f7824edad3cde88759f48a46169440b41195',
    PYTEST: 'f769c51e81879734ca9efdb7c66fbe71758993af',
    C4: 'db673b8d8336344a280c0794dc39b9807b7b99f0',
}

def blob_sha(text):
    raw=text.encode('utf-8')
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def one(s, old, new, tag):
    n = s.count(old)
    if n != 1:
        raise ValueError(f'{tag}: expected one original anchor, found {n}')
    return s.replace(old, new, 1)


def repair_java(s):
    s = one(s,
        'private static final Pattern IMPORT_DECL = Pattern.compile("owl:imports\\\\s+<([^>]+)>");',
        'private static final Pattern IMPORT_DECL = Pattern.compile("owl:imports\\\\s+((?:<[^>]+>\\\\s*,?\\\\s*)+)");\n'
        '    private static final Pattern IMPORT_TARGET = Pattern.compile("<([^>]+)>");',
        'Java: multi-value imports')
    s = one(s,
        '                Matcher imports = IMPORT_DECL.matcher(data);\n'
        '                while (imports.find()) imported.add(IRI.create(imports.group(1)));',
        '                Matcher imports = IMPORT_DECL.matcher(data);\n'
        '                while (imports.find()) {\n'
        '                    Matcher target = IMPORT_TARGET.matcher(imports.group(1));\n'
        '                    while (target.find()) imported.add(IRI.create(target.group(1)));\n'
        '                }',
        'Java: scan all imported ontology IRIs')
    s = one(s,
        '        require(documents.containsKey(payoffIRI) && heads.remove(payoffIRI), "AP2: independent payoff ontology head");',
        '        require(documents.containsKey(payoffIRI), "AP2: independent payoff ontology head");\n'
        '        heads.remove(payoffIRI); // A later domain may legitimately import this standalone module.',
        'Java: payoff importability is independent of graph head status')
    s = one(s,
        '        // S0 continues to describe the *historical specialised chain*;',
        '        Set<IRI> legacyHeads = Set.of(historicalIRI, accountingIRI, networkIRI, clearingIRI, strategicIRI, supportIRI);\n'
        '        Set<IRI> supplementalHeads = new HashSet<>(heads);\n'
        '        supplementalHeads.removeAll(legacyHeads);\n'
        '        if (!supplementalHeads.stream().allMatch(id -> {\n'
        '            String rel = directory.relativize(Path.of(documents.get(id).toURI()))\n'
        '                .toString().replace(\'\\\\\', \'/\');\n'
        '            return rel.startsWith("domains/") || rel.startsWith("extensions/") || rel.startsWith("profiles/");\n'
        '        })) throw new IllegalStateException("Optional ontology root outside recognised modular paths");\n'
        '        // S0 continues to describe the *historical specialised chain*;',
        'Java: supplementary heads')
    s = one(s,
        '        historicalHeads.remove(supportIRI);\n'
        '        require(documents.containsKey(accountingIRI)',
        '        historicalHeads.remove(supportIRI);\n'
        '        historicalHeads.removeAll(supplementalHeads);\n'
        '        require(documents.containsKey(accountingIRI)',
        'Java: distinguish historical head from new opt-in heads')
    s = one(s,
        '                heads.equals(Set.of(historicalIRI, accountingIRI, networkIRI, clearingIRI, strategicIRI, supportIRI)) &&',
        '                heads.containsAll(legacyHeads) &&',
        'Java: scoped historical S0')
    s = one(s,
        '        Set<IRI> historicClosure = importClosure(ontology);\n'
        '        Set<IRI> historicalDocuments = new HashSet<>(documents.keySet());',
        '        Set<IRI> historicClosure = importClosure(ontology);\n'
        '        Set<IRI> supplementalOnly = new HashSet<>();\n'
        '        for (IRI rootIRI : supplementalHeads) {\n'
        '            OWLOntology optional = m.loadOntologyFromOntologyDocument(\n'
        '                Path.of(documents.get(rootIRI).toURI()).toFile());\n'
        '            Set<IRI> optionalClosure = importClosure(optional);\n'
        '            if (optionalClosure.contains(historicalIRI))\n'
        '                throw new IllegalStateException("Independent module imports locked historical profile: " + rootIRI);\n'
        '            OWLOntology optionalCombined = m.createOntology();\n'
        '            for (OWLOntology member : optional.getImportsClosure())\n'
        '                m.addAxioms(optionalCombined, member.getAxioms());\n'
        '            if (!new OWL2DLProfile().checkOntology(optionalCombined).isInProfile())\n'
        '                throw new IllegalStateException("Optional imported closure is not OWL 2 DL: " + rootIRI);\n'
        '            OWLReasoner optionalReasoner = new ReasonerFactory().createReasoner(optional);\n'
        '            try {\n'
        '                if (!(optionalReasoner.isConsistent() &&\n'
        '                    optionalReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty()))\n'
        '                    throw new IllegalStateException("Optional ontology inconsistent or unsatisfiable: " + rootIRI);\n'
        '            } finally { optionalReasoner.dispose(); }\n'
        '            supplementalOnly.addAll(optionalClosure);\n'
        '        }\n'
        '        supplementalOnly.removeAll(historicClosure);\n'
        '        Set<IRI> historicalDocuments = new HashSet<>(documents.keySet());\n'
        '        historicalDocuments.removeAll(supplementalOnly);',
        'Java: optional ontology contracts and S1 independent closure')
    s = one(s, 'require(documents.size() == 71 && historicClosure.size() == 55 &&',
        'require(documents.size() >= 71 && historicClosure.size() == 55 &&',
        'Java: historical 55-document lock without global max count')
    return s


def repair_python(s):
    s = one(s, '    assert len(modules) == EXPECTED[phase] + 16',
        '    assert len(modules) >= EXPECTED[phase] + 16', 'Python: extendible inventory')
    old = '''    assert heads == {root, ACCOUNTING, NETWORK, CLEARING, STRATEGIC, SUPPORT, ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION, PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}, ('Unexpected roots', heads)
    historic = closure(root, edges)
    assert len(historic) == EXPECTED[phase]
    assert historic == set(modules) - {ACCOUNTING, NETWORK, NETWORK_DOMAIN, TOPOLOGY, CLEARING, STRATEGIC, SUPPORT, DATA, ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION, PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}'''
    new = '''    expected_old_roots = {root, ACCOUNTING, NETWORK, CLEARING, STRATEGIC, SUPPORT,
                          ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION,
                          PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}
    # An importable standalone module need not remain a graph head when a later
    # independent domain deliberately imports it (e.g. C4 imports AP2).
    assert PAYOFF in modules
    assert (expected_old_roots - {PAYOFF}) <= heads
    supplemental_heads = heads - expected_old_roots
    assert all(modules[h].relative_to(ROOT).as_posix().startswith(
        ('ontology/domains/', 'ontology/extensions/', 'ontology/profiles/'))
        for h in supplemental_heads)
    supplemental_closure = set().union(*(closure(h, edges) for h in supplemental_heads)) if supplemental_heads else set()
    historic = closure(root, edges)
    assert len(historic) == EXPECTED[phase]
    nonhistoric_legacy = {ACCOUNTING, NETWORK, NETWORK_DOMAIN, TOPOLOGY, CLEARING,
        STRATEGIC, SUPPORT, DATA, ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION,
        PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}
    additional = set(modules) - historic - nonhistoric_legacy
    assert additional <= supplemental_closure
    assert all(modules[iri].relative_to(ROOT).as_posix().startswith(
        ('ontology/domains/', 'ontology/extensions/', 'ontology/profiles/'))
        for iri in additional)'''
    s = one(s,old,new,'Python: independent roots and historical closure')
    s = one(s,
        '    assert historic | accounting | network | topology | clearing | strategic | support | estimation | inference | identification | evaluation | payoff | portfolio | pricing | intertemporal == set(modules)',
        '    assert historic | accounting | network | topology | clearing | strategic | support | estimation | inference | identification | evaluation | payoff | portfolio | pricing | intertemporal | supplemental_closure == set(modules)',
        'Python: full inventory coverage')
    s = one(s,
        '    assert historical == set(modules) - {ACCOUNTING, NETWORK, NETWORK_DOMAIN, TOPOLOGY, CLEARING, STRATEGIC, SUPPORT, DATA, ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION, PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}',
        '''    assert len(historical) == EXPECTED[phase]
    assert historical <= set(modules)
    assert not any(modules[iri].relative_to(ROOT).as_posix().startswith(
        'ontology/domains/corporate-finance/') for iri in historical)''',
        'Python: historical scope independent of later domains')
    return s


def repair_c4(s):
    return one(s,
        "    assert set(IMPORTS) <= {row['iri'] for row in closure}",
        "    assert {str(iri) for iri in IMPORTS} <= {row['iri'] for row in closure}",
        'C4: compare matching string IRIs rather than URIRef objects')

def main():
    parser=argparse.ArgumentParser(description='Prepare a fail-closed three-file CI repair ZIP from an EFFO checkout')
    parser.add_argument('root',type=Path)
    parser.add_argument('--apply',action='store_true',help='Write modified files into local checkout instead of preparing a ZIP')
    parser.add_argument('--output',type=Path,default=Path('EFFO_CI_surgical_hotfix_upload.zip'),help='Output upload ZIP (default)')
    parser.add_argument('--diff',action='store_true',help='Print unified diff to console')
    args=parser.parse_args()
    root=args.root.resolve()
    changed={}
    for rel, fix in ((JAVA,repair_java),(PYTEST,repair_python),(C4,repair_c4)):
        p=root/rel
        original=p.read_text(encoding='utf8')
        actual=blob_sha(original)
        if actual != BASE_BLOBS[rel]:
            raise ValueError(f'Unexpected base revision for {rel}: {actual}; do not apply to an unverified repository version')
        updated=fix(original)
        if not updated.endswith('\n'): raise ValueError(f'Unexpected missing newline: {rel}')
        changed[rel]=(original,updated)
    if args.diff:
        for rel,(old,new) in changed.items():
            print(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),
                fromfile='a/'+rel,tofile='b/'+rel)),end='')
    if args.apply:
        for rel,(old,new) in changed.items():
            (root/rel).write_text(new,encoding='utf8')
        print('\nUpdated only:',', '.join(changed),file=sys.stderr)
    else:
        with ZipFile(args.output,'w',compression=ZIP_DEFLATED) as archive:
            for rel,(_,new) in sorted(changed.items()):
                archive.writestr(rel,new.encode('utf8'))
        with ZipFile(args.output) as archive:
            assert archive.testzip() is None
            assert set(archive.namelist()) == set(changed)
        print(f'Prepared ready-to-upload ZIP: {args.output} (3 source files; no instructions)',file=sys.stderr)

if __name__=='__main__':main()
