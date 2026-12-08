import math

from forge_msgs import JointCommand, JointState

from robots_huayan_e05_lpro.constants import JOINT_NAMES
from robots_huayan_e05_lpro.ipc import command_targets_rad, state_to_arrow


def test_command_targets_follow_joint_order():
    command = JointCommand(name=list(reversed(JOINT_NAMES)), position=[0.6, 0.5, 0.4, 0.3, 0.2, 0.1])
    targets = command_targets_rad(command)
    assert targets == [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]


def test_command_rejects_missing_joint():
    command = JointCommand(name=["joint1"], position=[0.0])
    try:
        command_targets_rad(command)
    except ValueError:
        pass
    else:
        raise AssertionError("missing joints must be rejected")


def test_state_to_arrow_roundtrip():
    state = {"joints_rad": [math.radians(v) for v in (10, 20, 30, 40, 50, 60)]}
    arrow = state_to_arrow(state)
    restored = JointState.from_arrow(arrow)
    assert restored.name == list(JOINT_NAMES)
    assert len(restored.position) == 6
