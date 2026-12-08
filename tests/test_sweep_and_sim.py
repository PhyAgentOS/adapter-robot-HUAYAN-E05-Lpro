from pathlib import Path

from robots_huayan_e05_lpro.config import RobotConfig
from robots_huayan_e05_lpro.sim_check import check_model
from robots_huayan_e05_lpro.sweep import build_plan

ROOT = Path(__file__).resolve().parents[1]


def test_sweep_plan_stays_inside_limits_and_visits_home():
    config = RobotConfig.from_yaml(ROOT / "config" / "robot.example.yaml")
    plan = build_plan(config, half_range_deg=1.0)
    assert len(plan) == 6
    for entry in plan:
        index = entry["index"]
        low, high = config.limits_deg[index]
        assert entry["home_deg"] in entry["targets_deg"]
        for target in entry["targets_deg"]:
            assert low <= target <= high
            assert abs(target - entry["home_deg"]) <= 1.0 + 1e-9


def test_sim_check_reports_missing_model(tmp_path):
    result = check_model(tmp_path / "missing.xml")
    assert result["ok"] is False
    assert "missing model" in result["reason"]
