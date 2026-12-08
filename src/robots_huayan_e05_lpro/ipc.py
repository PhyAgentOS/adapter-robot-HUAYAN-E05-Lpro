"""Forge 2 message codecs for the E05-Lpro node.

The standard robot-node contract in the accepted adapters is:
  inputs : tick, command (forge_msgs.JointCommand Arrow)
  outputs: joint_state (forge_msgs.JointState Arrow)
"""

from __future__ import annotations

from typing import Any

from forge_msgs import JointCommand, JointState

from .constants import JOINT_NAMES


class CommandError(ValueError):
    """A JointCommand payload cannot be applied to this arm."""


def state_to_arrow(state: dict[str, Any]) -> Any:
    """Build a Forge ``JointState`` Arrow record from a driver state dict."""
    return JointState(
        name=list(JOINT_NAMES),
        position=[float(v) for v in state["joints_rad"]],
    ).to_arrow()


def command_targets_rad(command: JointCommand) -> list[float]:
    """Map a Forge ``JointCommand`` onto the arm's joint order (radians)."""
    names = list(command.name or [])
    positions = [float(v) for v in (command.position or [])]
    if not names or not positions:
        raise CommandError("JointCommand must carry name and position")
    if len(names) != len(positions):
        raise CommandError(f"name/position length mismatch: {len(names)} vs {len(positions)}")
    mapping = dict(zip(names, positions))
    missing = [name for name in JOINT_NAMES if name not in mapping]
    if missing:
        raise CommandError(f"JointCommand is missing joints: {missing}")
    return [mapping[name] for name in JOINT_NAMES]


def command_from_arrow(value: Any) -> JointCommand:
    try:
        return JointCommand.from_arrow(value)
    except Exception as exc:  # noqa: BLE001
        raise CommandError(f"invalid JointCommand Arrow payload: {exc}") from exc
