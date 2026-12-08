from pathlib import Path

from robots_huayan_e05_lpro.config import RobotConfig
from robots_huayan_e05_lpro.constants import HOME_DEG, JOINT_LIMITS_DEG

ROOT = Path(__file__).resolve().parents[1]


def test_example_config_loads_and_is_safe():
    config = RobotConfig.from_yaml(ROOT / "config" / "robot.example.yaml")
    assert config.robot_name == "huayan_e05_lpro"
    assert len(config.home_deg) == 6
    assert config.ip == "192.0.2.10"  # TEST-NET placeholder, never a real controller address
    assert config.safe_sweep_half_range_deg > 0
    for value, (low, high) in zip(config.home_deg, config.limits_deg):
        assert low <= value <= high


def test_home_pose_matches_constants():
    config = RobotConfig.from_yaml(ROOT / "config" / "robot.example.yaml")
    assert tuple(config.home_deg) == tuple(HOME_DEG)
    assert tuple(tuple(pair) for pair in config.limits_deg) == tuple(JOINT_LIMITS_DEG)


def test_required_paths_exist():
    for relative in (
        "README.md", "README_zh.md", "CHANGELOG.md", "LICENSE", "THIRD_PARTY_NOTICES.md",
        "pyproject.toml", "assets/README.md", "assets/SHA256SUMS",
        "config/robot.example.yaml", "config/vr.example.yaml", "config/cameras.example.yaml",
        "config/calibration/README.md", "docs/joint_table.md", "docs/mdh.md",
        "docs/validation.md", "docs/acceptance_report.md",
        "examples/01_sdk_tests/README.md", "examples/02_dora_tests/README.md",
        "examples/03_workflows/README.md", "scripts/README.md", "recordings/README.md",
    ):
        assert (ROOT / relative).exists(), relative


def test_no_real_controller_address_or_serial_in_examples():
    for path in (ROOT / "config").glob("*.example.yaml"):
        text = path.read_text(encoding="utf-8")
        assert "192.168.156.2" not in text
        assert "AY6966" not in text
