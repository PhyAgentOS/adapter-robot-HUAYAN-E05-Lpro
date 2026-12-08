import math

import pytest

from robots_huayan_e05_lpro.fake import FakeDriver
from robots_huayan_e05_lpro.config import RobotConfig
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def config():
    return RobotConfig.from_yaml(ROOT / "config" / "robot.example.yaml")


def test_fake_read_state_has_rad_and_deg(config):
    driver = FakeDriver(config)
    driver.connect()
    state = driver.read_state()
    assert state["ok"] is True
    assert len(state["joints_deg"]) == 6
    assert len(state["joints_rad"]) == 6
    assert math.isclose(state["joints_rad"][0], math.radians(state["joints_deg"][0]))


def test_fake_move_updates_joints(config):
    driver = FakeDriver(config)
    driver.connect()
    target = list(config.home_deg)
    target[0] += 1.0
    result = driver.move_joints_deg(target)
    assert result["ok"] is True
    assert math.isclose(driver.read_state()["joints_deg"][0], target[0], abs_tol=1e-9)


def test_fake_motion_rejects_out_of_limit(config):
    driver = FakeDriver(config)
    driver.connect()
    low, high = config.limits_deg[1]
    target = list(config.home_deg)
    target[1] = high + 1.0
    with pytest.raises(ValueError):
        driver.move_joints_deg(target)


def test_fake_stop_is_noop(config):
    driver = FakeDriver(config)
    driver.connect()
    assert driver.stop() is None
