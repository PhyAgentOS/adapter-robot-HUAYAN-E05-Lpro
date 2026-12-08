"""Shared helpers for the SDK minimal tests (no Dora dependency)."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.driver import HuayanDriver  # noqa: E402
from robots_huayan_e05_lpro.fake import FakeDriver  # noqa: E402

VALIDATION_DIR = Path(__file__).resolve().parent / "validation_output"


def load_config() -> RobotConfig:
    config_path = REPO_ROOT / "config" / "robot.example.yaml"
    return RobotConfig.from_yaml(config_path).with_env()


def make_driver(fake: bool = False):
    config = load_config()
    if fake:
        return FakeDriver(config), config
    return HuayanDriver(config, log_path=VALIDATION_DIR / "driver.jsonl"), config
