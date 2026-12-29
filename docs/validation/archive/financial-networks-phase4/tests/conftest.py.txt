"""Archived Phase 4 Python source snapshots are evidence, not executable tests.

These paths deliberately retain exact reviewed bytes, but must never be collected
alongside the live tests bearing the same module names. Exclusion is confined to
these two files; no live test or historical acceptance test is skipped.
"""
collect_ignore = [
    "test_domain_financial_network_clearing_phase4.py",
    "test_specialised_reasoning_closure.py",
]
