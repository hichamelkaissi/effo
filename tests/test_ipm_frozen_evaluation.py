"""Replay the three published-study cases on EFFO's pinned validation stack."""

import json

import pytest


from scripts.replay_frozen_ipm import run


@pytest.fixture(scope="module")
def replay():
    return json.loads(run())


@pytest.mark.parametrize("case_id", ["mexico_city", "oregon_medicaid", "us_tariffs"])
def test_unseen_economic_cases(replay, case_id):
    assert replay["unseen"][case_id]["gates"]


def test_demand_review_correction(replay):
    assert set(replay["demand"]["stages"]) == {"original", "erroneous", "corrected"}
