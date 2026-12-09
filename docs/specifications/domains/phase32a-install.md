# Phase 3.2a package installation and verification

Base: user-provided `effo-main (6).zip` (commit 095f5c2d774235ef4e5c45b462fda41eb302578c). Apply this overlay at repository root. Phase 3.1 documentation is included because that baseline predates the standalone Phase 3.1 ZIP. Existing version locks, core ontology, workflows and tests are unchanged.

New files:
- `ontology/domains/microeconomics/microeconomics.ttl`
- `constraints/domains/microeconomics/microeconomics.ttl`
- `tests/fixtures/domains/microeconomics_positive.ttl`
- `tests/test_domain_microeconomics.py`
- `docs/specifications/domains/microeconomics-phase32a.md`
- the Phase 3.1 specifications and this install note.

Validation: `python -m pytest tests/test_domain_microeconomics.py -q` (10 passed on 2026-12-09). Full pre-existing suite began running but did not finish in the available execution window; its run cannot be claimed as successful. The pySHACL package was unavailable in the execution environment and its Advanced SHACL tests have **not** been executed. To evaluate with pySHACL, install dependencies from `requirements-dev.txt` and run:

```
python - <<'PY'
from rdflib import Graph
from pyshacl import validate
from pathlib import Path
r=Path('.')
data=Graph().parse(r/'tests/fixtures/domains/microeconomics_positive.ttl')
shapes=Graph().parse(r/'constraints/domains/microeconomics/microeconomics.ttl')
ont=Graph()
for path in [r/'ontology/domains/microeconomics/microeconomics.ttl', *sorted((r/'ontology/core').glob('*.ttl')), *sorted((r/'ontology/foundations').glob('*.ttl'))]:
    ont += Graph().parse(path)
conforms, report, _ = validate(data, shacl_graph=shapes, ont_graph=ont, inference='rdfs', advanced=True)
print('conforms:',conforms)
if not conforms: print(report)
assert conforms
PY
```

The standalone specialist module is **opt-in** and is intentionally absent from `ontology/effo.ttl` imports. Any acceptance as part of a release requires a new approved versioned dependency lock, independent reasoner evaluation and GitHub workflow gates. No stable-release claim is made.
