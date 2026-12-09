"""Pytest plugin recording selected and deselected cases for strict validation."""
import json
import pytest
from pathlib import Path


def pytest_addoption(parser):
    parser.addoption('--effo-collection-report', action='store', default=None)


def pytest_deselected(items):
    if items and items[0].config.getoption('--effo-collection-report'):
        raise pytest.UsageError('Strict validation does not permit deselected tests')


def pytest_collection_finish(session):
    destination = session.config.getoption('--effo-collection-report')
    if destination:
        ids = [item.nodeid for item in session.items]
        Path(destination).write_text(json.dumps({'nodeids': ids}, indent=2)+'\n', encoding='utf-8')
