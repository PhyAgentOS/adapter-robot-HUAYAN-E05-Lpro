"""Deterministic fake HUAYAN driver for CI / dry-run (no hardware, no SDK)."""

from __future__ import annotations

import math
import time
from typing import Any

from .config import RobotConfig
from .constants import JOINT_NAMES


class FakeDriver:
    """Same interface as HuayanDriver, purely in-memory."""

    def __init__(self, config: RobotConfig) -> None:
        self.config = config
        self.joints_deg = [float(v) for v in config.home_deg]
        self.tcp_mm_deg = [300.0, 0.0, 400.0, 180.0, 0.0, 0.0]
        self.enabled = True
        self._connected = False

    @property
    def connected(self) -> bool:
        return self._connected

    def connect(self) -> None:
        self._connected = True

    def disconnect(self) -> None:
        self._connected = False

    def read_state(self) -> dict[str, Any]:
        return {
            "ok": True,
            "joints_deg": list(self.joints_deg),
            "joints_rad": [math.radians(v) for v in self.joints_deg],
            "tcp_mm_deg": list(self.tcp_mm_deg),
            "ft": [0.0] * 6,
            "enabled": self.enabled,
            "robot_state": ["0", "1" if self.enabled else "0", "0", "0", "0", "0", "0",
                            "0", "0", "1", "1", "1", "1"],
            "override": 1.0,
            "timestamp": time.time(),
        }

    def read_override(self) -> float:
        return 1.0

    def is_enabled(self) -> bool:
        return self.enabled

    def require_ready(self) -> None:
        if not self.enabled:
            raise RuntimeError("fake robot is not enabled")

    def enable(self, timeout_s: float = 20.0) -> dict[str, Any]:
        self.enabled = True
        return {"ok": True, "ret": 0, "enabled": True}

    def stop(self) -> None:
        return None

    def move_joints_rad(
        self,
        joints_rad: list[float],
        speed_deg_s: float | None = None,
        acc_deg_s2: float | None = None,
        timeout_s: float | None = None,
    ) -> dict[str, Any]:
        if len(joints_rad) != len(JOINT_NAMES):
            raise ValueError(f"expected {len(JOINT_NAMES)} joint values")
        joints_deg = [math.degrees(float(v)) for v in joints_rad]
        for index, (value, (low, high)) in enumerate(
            zip(joints_deg, self.config.limits_deg), start=1
        ):
            if not low <= value <= high:
                raise ValueError(f"J{index}={value:.3f} outside limit [{low}, {high}]")
        self.require_ready()
        self.joints_deg = joints_deg
        return {"ok": True, "target_deg": joints_deg}

    def move_joints_deg(self, joints_deg: list[float], **kwargs: Any) -> dict[str, Any]:
        return self.move_joints_rad([math.radians(v) for v in joints_deg], **kwargs)

    def move_linear_mm_deg(
        self,
        target_mm_deg: list[float],
        speed_mm_s: float = 10.0,
        acc_mm_s2: float = 30.0,
        timeout_s: float | None = None,
        max_step_mm: float = 100.0,
    ) -> dict[str, Any]:
        if len(target_mm_deg) != 6:
            raise ValueError("target must be [x, y, z, rx, ry, rz]")
        step = math.dist(self.tcp_mm_deg[:3], target_mm_deg[:3])
        if step > max_step_mm:
            raise ValueError(f"step {step:.1f} mm exceeds {max_step_mm}")
        self.require_ready()
        self.tcp_mm_deg = [float(v) for v in target_mm_deg]
        return {"ok": True, "target_mm_deg": self.tcp_mm_deg}
