"""Functional pytest grouping without renaming historical competency test identities.

No test is skipped or deselected by default. Markers are only selectors for
local development and diagnostic workflows, never a substitute for the full
release gate or the authoritative strict collection inventory.
"""
from pathlib import Path

import pytest
from scripts.test_suite_inventory import group_for, GROUP_MARKERS

def pytest_configure(config):
    for marker in sorted(GROUP_MARKERS.values()):
        config.addinivalue_line("markers", f"{marker}: EFFO functional validation group")


def pytest_collection_modifyitems(items):
    for item in items:
        group = group_for(Path(str(item.path)))
        item.add_marker(getattr(pytest.mark, GROUP_MARKERS[group]))
