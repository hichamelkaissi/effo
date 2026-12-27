"""Replay published cases against the immutable historical implementation."""
from pathlib import Path
import json
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(scope="module")
def replay(tmp_path_factory):
    output = tmp_path_factory.mktemp("frozen-ipm") / "report.json"
    subprocess.run([sys.executable, str(ROOT / "replication/standalone-paper/run_frozen_ipm.py"),
                    "--output", str(output)], cwd=ROOT, check=True)
    return json.loads(output.read_text())

@pytest.mark.parametrize("case_id", ["mexico_city", "oregon_medicaid", "us_tariffs"])
def test_unseen_economic_cases(replay, case_id):
    assert replay["inputs_verified"] and case_id in replay["unseen"]

def test_demand_review_correction(replay):
    assert set(replay["demand"]["stages"]) == {"original", "erroneous", "corrected"}
