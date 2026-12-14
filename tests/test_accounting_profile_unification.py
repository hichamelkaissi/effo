"""Compare consolidated accounting lock checks with the historical checker code.

This is a temporary migration gate: original historical checkers stay present
until all phases agree on actual locked ontology sources and competency links.
"""
from importlib import import_module

import pytest

from scripts.check_accounting_profiles import check_phase, EXPECTED_TERMS

@pytest.mark.parametrize("phase", sorted(EXPECTED_TERMS))
def test_historical_accounting_lock_equivalence(phase):
    previous = import_module(f"scripts.check_accounting_phase{phase}_profile")
    assert check_phase(phase) == previous.check()


@pytest.mark.parametrize("bad", (1, 10, 0, -3, True, "9", None))
def test_reject_unrecognised_phase(bad):
    with pytest.raises(ValueError):
        check_phase(bad)
