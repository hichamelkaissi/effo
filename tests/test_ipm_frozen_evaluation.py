"""Replay the three published-study cases on EFFO's pinned validation stack."""

from pathlib import Path
from runpy import run_path

import pytest


REPLAY = Path(__file__).resolve().parents[1] / "replication/standalone-paper/ipm_replay.py"


@pytest.fixture(scope="module")
def replay():
    return run_path(str(REPLAY))


@pytest.mark.parametrize("case_id", ["mexico_city", "oregon_medicaid", "us_tariffs"])
def test_unseen_economic_cases(replay, case_id):
    replay["run_unseen"](case_id)


def test_demand_review_correction(replay):
    replay["run_demand"]()
