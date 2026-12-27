"""Run the locked economic fixtures against current native engines."""
from pathlib import Path
from runpy import run_path
import pytest

REPLAY = Path(__file__).resolve().parents[1] / "replication/standalone-paper/ipm_replay.py"

@pytest.fixture(scope="module")
def replay():
    return run_path(str(REPLAY))

@pytest.mark.parametrize("case_id", ["mexico_city", "oregon_medicaid", "us_tariffs"])
def test_active_unseen(replay, case_id):
    replay["run_unseen"](case_id, active=True)

def test_active_demand(replay):
    replay["run_demand"](active=True)
