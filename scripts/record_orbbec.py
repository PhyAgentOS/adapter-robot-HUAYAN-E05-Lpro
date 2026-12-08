#!/usr/bin/env python3
"""Record a single Orbbec color stream to MP4 (top view). Stops on duration or SIGINT."""

from __future__ import annotations

import argparse
import signal
import time
from pathlib import Path

import cv2
import numpy as np
import pyorbbecsdk as obs
from pyorbbecsdk import OBFormat, OBSensorType

STOP = False


def _handle_signal(signum, frame):  # noqa: ANN001
    global STOP
    STOP = True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--seconds", type=float, default=90.0)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    pipeline = obs.Pipeline()
    config = obs.Config()
    profiles = pipeline.get_stream_profile_list(OBSensorType.COLOR_SENSOR)
    profile = None
    for fmt in (OBFormat.RGB, OBFormat.MJPG):
        try:
            profile = profiles.get_video_stream_profile(args.width, args.height, fmt, args.fps)
            break
        except Exception:
            continue
    if profile is None:
        profile = profiles.get_default_video_stream_profile()
    config.enable_stream(profile)
    pipeline.start(config)
    time.sleep(1.0)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), args.fps,
                             (args.width, args.height))
    if not writer.isOpened():
        print(f"ERROR: cannot open VideoWriter for {out}")
        return 2

    deadline = time.monotonic() + args.seconds
    frames = 0
    try:
        while not STOP and time.monotonic() < deadline:
            frame_set = pipeline.wait_for_frames(1000)
            if not frame_set:
                continue
            color = frame_set.get_color_frame()
            if not color:
                continue
            fmt = color.get_format()
            width, height = color.get_width(), color.get_height()
            data = np.frombuffer(color.get_data(), dtype=np.uint8)
            if fmt == OBFormat.MJPG:
                image = cv2.imdecode(data, cv2.IMREAD_COLOR)
            else:
                image = data.reshape((height, width, 3))
                if fmt == OBFormat.RGB:
                    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            if image is not None and image.shape[1] == args.width and image.shape[0] == args.height:
                writer.write(image)
                frames += 1
    finally:
        writer.release()
        pipeline.stop()
    print(f"recorded {frames} frames to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
