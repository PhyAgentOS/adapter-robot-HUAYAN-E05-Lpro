"""Joint names, limits, home pose and safety defaults for the HUAYAN E05-Lpro."""

from __future__ import annotations

import math

JOINT_NAMES = ("joint1", "joint2", "joint3", "joint4", "joint5", "joint6")
JOINT_COUNT = 6

# Vendor soft limits (deg).
JOINT_LIMITS_DEG = (
    (-360.0, 360.0),
    (-135.0, 135.0),
    (-153.0, 153.0),
    (-360.0, 360.0),
    (-180.0, 180.0),
    (-360.0, 360.0),
)
JOINT_LIMITS_RAD = tuple((math.radians(lo), math.radians(hi)) for lo, hi in JOINT_LIMITS_DEG)

# Vendor maximum joint speed (deg/s).
MAX_SPEED_DEG_S = (180.0, 180.0, 180.0, 180.0, 200.0, 200.0)

# Fixed poses measured on the real machine (deg).
HOME_DEG = (109.471, -42.646, 57.908, -116.481, -94.047, 143.372)
HOME_RAD = tuple(math.radians(v) for v in HOME_DEG)
CAMERA_POSE_DEG = (167.300, 1.927, 120.150, -70.170, -36.260, 118.750)

DEFAULT_SPEED_DEG_S = 10.0
DEFAULT_ACC_DEG_S2 = 30.0
DEFAULT_MOVE_TIMEOUT_S = 60.0

# Narrowed on-site sweep half range (deg). MUST be confirmed by the site lead.
SAFE_SWEEP_HALF_RANGE_DEG = 5.0

# This E05-Lpro unit has no gripper: massage tool + Kunwei 6-axis FT sensor.
HAS_GRIPPER = False
END_EFFECTOR = "massage_tool + kunwei_6axis_ft"
