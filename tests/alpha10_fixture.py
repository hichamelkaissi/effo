"""Reconstruct the exact historical Alpha 10 input for candidate-delta tests."""
from pathlib import Path
from zipfile import ZipFile
from scripts.dependency_lock import verify, HISTORICAL_LOCK


def historical_root(root, destination):
    with ZipFile(root / 'tests/fixtures/alpha10-baseline.zip') as archive:
        for name in archive.namelist():
            path = Path(name)
            if path.is_absolute() or '..' in path.parts:
                raise ValueError('Invalid historical fixture path')
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
    verify(destination, lock_path=HISTORICAL_LOCK)
    return destination
