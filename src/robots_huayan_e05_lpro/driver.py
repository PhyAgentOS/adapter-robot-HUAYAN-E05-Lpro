"""Real HUAYAN E05-Lpro driver over the vendor CPS/HRIF Ethernet SDK.

Design notes
------------
* The vendor SDK's ``waitMoveDone()`` calls ``os._exit(0)`` on some error states, which
  would kill the process hosting the node. This driver therefore polls ``HRIF_ReadActPos``
  with an explicit timeout and calls ``HRIF_GrpStop`` on timeout.
* Every motion requires the robot to be enabled and the global override ratio to be sane
  (``ReadOverride`` returns 0.01..1.0; 0.010 means 1% and makes motion 100x slower).
* Limits and speed caps are enforced here, never left to the caller.
"""

from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

from .config import RobotConfig
from .constants import JOINT_NAMES


class DriverError(RuntimeError):
    """Raised for connection, validation or controller errors."""


def _load_cps_class(sdk_path: str = ""):
    candidates: list[Path] = []
    env_path = os.environ.get("HUAYAN_SDK_PATH")
    if env_path:
        candidates.append(Path(env_path))
    if sdk_path:
        candidates.append(Path(sdk_path))
    repo_root = Path(__file__).resolve().parents[2]
    candidates.extend([repo_root / "third_party" / "HuayanRobot", repo_root / "third_party"])
    for base in candidates:
        for relative in ("CPS.py", "utils/CPS.py"):
            path = base / relative
            if not path.is_file():
                continue
            spec = importlib.util.spec_from_file_location("huayan_vendor_cps", path)
            if spec is None or spec.loader is None:
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.CPSClient
    raise DriverError(
        "vendor CPS/HRIF SDK not found; set HUAYAN_SDK_PATH to the directory that contains "
        "CPS.py (e.g. the HuayanRobot SDK root or its utils/ directory), or place it under "
        "third_party/HuayanRobot/"
    )


class HuayanDriver:
    """Thread-unsafe single-session driver; wrap calls in one worker thread."""

    def __init__(self, config: RobotConfig, log_path: str | Path | None = None) -> None:
        self.config = config
        self._cps: Any = None
        self._cmd_id = 1000
        self.log_path = Path(log_path) if log_path else Path(config.log_dir) / "driver.jsonl"

    # ---------------------------------------------------------------- lifecycle
    @property
    def connected(self) -> bool:
        return self._cps is not None

    def connect(self) -> None:
        if self._cps is not None:
            return
        cps_class = _load_cps_class(self.config.sdk_path)
        cps = cps_class()
        ret = cps.HRIF_Connect(self.config.box_id, self.config.ip, self.config.port)
        if ret != 0:
            raise DriverError(
                f"HRIF_Connect({self.config.ip}:{self.config.port}) failed with code {ret}"
            )
        self._cps = cps
        self._log({"event": "connect", "port": self.config.port})

    def disconnect(self) -> None:
        if self._cps is None:
            return
        try:
            self._cps.HRIF_DisConnect(self.config.box_id)
        finally:
            self._cps = None
            self._log({"event": "disconnect"})

    def _client(self) -> Any:
        if self._cps is None:
            self.connect()
        return self._cps

    # ------------------------------------------------------------------- state
    def read_state(self) -> dict[str, Any]:
        raw: list[Any] = []
        ret = self._client().HRIF_ReadActPos(self.config.box_id, self.config.rbt_id, raw)
        if ret != 0 or len(raw) < 12:
            raise DriverError(f"HRIF_ReadActPos failed (ret={ret}, len={len(raw)})")
        values = [float(v) for v in raw]
        joints_deg = values[:6]
        tcp_mm_deg = values[6:12]
        robot_state: list[str] = []
        try:
            self._client().HRIF_ReadRobotState(
                self.config.box_id, self.config.rbt_id, robot_state
            )
        except Exception:  # noqa: BLE001 - state is diagnostic, never fatal
            robot_state = []
        ft: list[float] = []
        try:
            raw_ft: list[Any] = []
            if self._client().HRIF_ReadFTCabData(
                self.config.box_id, self.config.rbt_id, raw_ft
            ) == 0:
                ft = [float(v) for v in raw_ft]
        except Exception:  # noqa: BLE001
            ft = []
        enabled = len(robot_state) > 1 and robot_state[1] == "1"
        payload = {
            "ok": True,
            "joints_deg": joints_deg,
            "joints_rad": [math.radians(v) for v in joints_deg],
            "tcp_mm_deg": tcp_mm_deg,
            "ft": ft,
            "enabled": enabled,
            "robot_state": robot_state,
            "override": self.read_override(),
            "timestamp": time.time(),
        }
        self._log({"event": "read_state", **{k: payload[k] for k in ("joints_deg", "tcp_mm_deg")}})
        return payload

    def read_override(self) -> float:
        raw: list[Any] = []
        try:
            ret = self._client().HRIF_ReadOverride(
                self.config.box_id, self.config.rbt_id, raw
            )
        except Exception:  # noqa: BLE001
            return 0.0
        if ret != 0 or not raw:
            return 0.0
        try:
            return float(raw[0])
        except (TypeError, ValueError):
            return 0.0

    def is_enabled(self) -> bool:
        raw: list[Any] = []
        ret = self._client().HRIF_ReadRobotState(self.config.box_id, self.config.rbt_id, raw)
        return ret == 0 and len(raw) > 1 and str(raw[1]) == "1"

    def require_ready(self) -> None:
        raw: list[Any] = []
        ret = self._client().HRIF_ReadRobotState(self.config.box_id, self.config.rbt_id, raw)
        state = [str(v) for v in raw]
        if ret != 0 or len(state) < 13:
            raise DriverError(f"HRIF_ReadRobotState failed (ret={ret}, len={len(state)})")
        if state[7] == "1":
            raise DriverError("emergency stop is active")
        if state[2] == "1":
            raise DriverError(f"controller error {state[3]} on axis {state[4]}")
        if state[1] != "1":
            raise DriverError("robot is not enabled; call enable() first")
        ratio = self.read_override()
        if ratio < 0.05:
            raise DriverError(
                f"global override is {ratio:.3f}; set HRIF_SetOverride to 1.0 before motion"
            )

    # ------------------------------------------------------------------ safety
    def enable(self, timeout_s: float = 20.0) -> dict[str, Any]:
        ret = self._client().HRIF_GrpEnable(self.config.box_id, self.config.rbt_id)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if self.is_enabled():
                self._log({"event": "enable", "ret": ret})
                return {"ok": True, "ret": ret, "enabled": True}
            time.sleep(0.2)
        raise DriverError(f"robot did not report enabled within {timeout_s:.0f}s (ret={ret})")

    def stop(self) -> None:
        cps = self._client()
        try:
            cps.HRIF_GrpStop(self.config.box_id, self.config.rbt_id)
        finally:
            try:
                cps.HRIF_SetForceControlState(self.config.box_id, self.config.rbt_id, 0)
            except Exception:  # noqa: BLE001
                pass
            self._log({"event": "stop"})

    # ------------------------------------------------------------------ motion
    def _next_cmd_id(self) -> int:
        self._cmd_id += 1
        return self._cmd_id

    def move_joints_rad(
        self,
        joints_rad: list[float],
        speed_deg_s: float | None = None,
        acc_deg_s2: float | None = None,
        timeout_s: float | None = None,
    ) -> dict[str, Any]:
        if len(joints_rad) != len(JOINT_NAMES):
            raise DriverError(f"expected {len(JOINT_NAMES)} joint values")
        joints_deg = [math.degrees(float(v)) for v in joints_rad]
        for index, (value, (low, high)) in enumerate(
            zip(joints_deg, self.config.limits_deg), start=1
        ):
            if not low <= value <= high:
                raise DriverError(f"J{index}={value:.3f} deg outside limit [{low}, {high}]")
        self.require_ready()
        speed = self._speed_for(joints_deg, speed_deg_s or self.config.speed_deg_s)
        acc = float(acc_deg_s2 or self.config.acc_deg_s2)
        ret = self._client().HRIF_MoveJ(
            self.config.box_id,
            self.config.rbt_id,
            [0.0] * 6,
            joints_deg,
            self.config.tcp_name,
            self.config.ucs_name,
            speed,
            acc,
            0.0,
            1,
            0,
            0,
            0,
            self._next_cmd_id(),
        )
        if ret != 0:
            raise DriverError(f"HRIF_MoveJ rejected (ret={ret})")
        self._wait_joints(joints_deg, timeout_s or self.config.timeout_s)
        self._log({"event": "move_joints", "target_deg": joints_deg, "speed": speed})
        return {"ok": True, "target_deg": joints_deg, "speed_deg_s": speed}

    def move_linear_mm_deg(
        self,
        target_mm_deg: list[float],
        speed_mm_s: float = 10.0,
        acc_mm_s2: float = 30.0,
        timeout_s: float | None = None,
        max_step_mm: float = 100.0,
    ) -> dict[str, Any]:
        if len(target_mm_deg) != 6:
            raise DriverError("target must be [x, y, z, rx, ry, rz] (mm/deg)")
        for value in target_mm_deg:
            if not math.isfinite(float(value)):
                raise DriverError("target contains a non-finite value")
        current = self.read_state()["tcp_mm_deg"]
        step = math.dist(current[:3], target_mm_deg[:3])
        if step > max_step_mm:
            raise DriverError(f"step {step:.1f} mm exceeds max_step_mm={max_step_mm}")
        self.require_ready()
        speed = max(0.5, min(float(speed_mm_s), 180.0))
        acc = max(1.0, min(float(acc_mm_s2), 500.0))
        ret = self._client().HRIF_MoveL(
            self.config.box_id,
            self.config.rbt_id,
            list(target_mm_deg),
            [0.0] * 6,
            self.config.tcp_name,
            self.config.ucs_name,
            speed,
            acc,
            0.0,
            0,
            0,
            0,
            str(self._next_cmd_id()),
        )
        if ret != 0:
            raise DriverError(f"HRIF_MoveL rejected (ret={ret})")
        self._wait_tcp(target_mm_deg, timeout_s or self.config.timeout_s)
        self._log({"event": "move_linear", "target_mm_deg": target_mm_deg, "speed": speed})
        return {"ok": True, "target_mm_deg": target_mm_deg, "speed_mm_s": speed}

    def move_joints_deg(self, joints_deg: list[float], **kwargs: Any) -> dict[str, Any]:
        return self.move_joints_rad([math.radians(v) for v in joints_deg], **kwargs)

    def _speed_for(self, target_deg: list[float], requested: float) -> float:
        current = self.read_state()["joints_deg"]
        limits = [
            max_speed
            for max_speed, start, target in zip(
                self.config.max_speed_deg_s, current, target_deg
            )
            if abs(target - start) > 0.2
        ]
        value = min([float(requested), *limits]) if limits else float(requested)
        return max(0.5, min(value, 180.0))

    def _wait_joints(self, target_deg: list[float], timeout_s: float) -> None:
        deadline = time.monotonic() + timeout_s
        stable = 0
        while time.monotonic() < deadline:
            joints = self.read_state()["joints_deg"]
            error = max(abs(a - b) for a, b in zip(joints, target_deg))
            stable = stable + 1 if error <= 0.35 else 0
            if stable >= 3:
                return
            time.sleep(0.05)
        self.stop()
        raise DriverError(f"MoveJ did not converge within {timeout_s:.0f}s; group stopped")

    def _wait_tcp(self, target_mm_deg: list[float], timeout_s: float) -> None:
        deadline = time.monotonic() + timeout_s
        stable = 0
        while time.monotonic() < deadline:
            tcp = self.read_state()["tcp_mm_deg"]
            position_error = max(abs(tcp[i] - target_mm_deg[i]) for i in range(3))
            rotation_error = max(abs(tcp[i] - target_mm_deg[i]) for i in range(3, 6))
            stable = stable + 1 if (position_error <= 0.5 and rotation_error <= 0.3) else 0
            if stable >= 3:
                return
            time.sleep(0.05)
        self.stop()
        raise DriverError(f"MoveL did not converge within {timeout_s:.0f}s; group stopped")

    # -------------------------------------------------------------------- logs
    def _log(self, event: dict[str, Any]) -> None:
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({"ts": time.time(), **event}, ensure_ascii=False) + "\n")
        except OSError:
            pass
