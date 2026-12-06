"""Simple state machines for the two prototype exercises."""

from __future__ import annotations

import time
from collections import deque


class KneeExtensionCounter:
    # Initial calibration from the current development recording. These are
    # prototype thresholds, not clinical limits, and should be frozen before
    # collecting the final test recording.
    def __init__(self, bend_threshold=135.0, extend_threshold=150.0, hold_seconds=2.0):
        self.bend_threshold = bend_threshold
        self.extend_threshold = extend_threshold
        self.hold_seconds = hold_seconds
        self.state = "unknown"
        self.repetitions = 0
        self.hold_started_at = None
        self.last_hold_seconds = 0.0
        self.angle_history = deque(maxlen=5)

    def update(self, angle: float | None, now: float | None = None) -> dict:
        now = time.monotonic() if now is None else now
        if angle is None:
            self.hold_started_at = None
            self.last_hold_seconds = 0.0
            return self.snapshot("Tracking unreliable")

        self.angle_history.append(angle)
        smooth_angle = sum(self.angle_history) / len(self.angle_history)
        message = "Keep moving"

        if smooth_angle < self.bend_threshold:
            if self.state == "extended":
                self.repetitions += 1
            self.state = "bent"
            self.hold_started_at = None
            self.last_hold_seconds = 0.0
            message = "Extend your knee"
        elif smooth_angle >= self.extend_threshold:
            if self.state in ("unknown", "bent") or self.hold_started_at is None:
                self.state = "extended"
                self.hold_started_at = now
            self.last_hold_seconds = now - self.hold_started_at
            message = "Good extension - hold" if self.last_hold_seconds < self.hold_seconds else "Hold completed"
        else:
            message = "Move a little further"

        return self.snapshot(message, smooth_angle)

    def snapshot(self, message, angle=None):
        return {"angle": angle, "repetitions": self.repetitions, "hold_seconds": self.last_hold_seconds, "message": message}


class SitToStandCounter:
    # Initial calibration across the two sit-to-stand development recordings.
    # The short smoothing/debounce prevents single-frame pose jitter from
    # changing state. These values are prototype thresholds, not clinical limits.
    def __init__(self, down_threshold=0.52, up_threshold=0.52, min_state_frames=3):
        self.down_threshold = down_threshold
        self.up_threshold = up_threshold
        self.min_state_frames = min_state_frames
        self.state = "unknown"
        self.repetitions = 0
        self.last_ratio = None
        self.last_state_change = None
        self.ratio_history = deque(maxlen=3)
        self.pending_state = None
        self.pending_frames = 0

    def update(self, ratio: float | None, now: float | None = None) -> dict:
        now = time.monotonic() if now is None else now
        if ratio is None:
            return self.snapshot("Tracking unreliable")
        self.last_ratio = ratio
        self.ratio_history.append(ratio)
        smooth_ratio = sum(self.ratio_history) / len(self.ratio_history)

        target_state = None
        if smooth_ratio >= self.down_threshold:
            target_state = "sitting"
            message = "Stand up"
        elif smooth_ratio <= self.up_threshold:
            target_state = "standing"
            message = "Good - sit down slowly"
        else:
            message = "Keep moving"

        if target_state is not None:
            if target_state == self.pending_state:
                self.pending_frames += 1
            else:
                self.pending_state = target_state
                self.pending_frames = 1
            if self.pending_frames >= self.min_state_frames and target_state != self.state:
                if target_state == "sitting" and self.state == "standing":
                    self.repetitions += 1
                self.state = target_state

        self.last_state_change = now
        return self.snapshot(message)

    def snapshot(self, message):
        return {"angle": None, "repetitions": self.repetitions, "hold_seconds": 0.0, "message": message, "body_ratio": self.last_ratio}


class ShoulderRaiseCounter:
    # Initial calibration from the current shoulder-raise development
    # recording. These are prototype thresholds, not clinical limits.
    def __init__(self, down_threshold=45.0, up_threshold=120.0):
        self.down_threshold = down_threshold
        self.up_threshold = up_threshold
        self.state = "unknown"
        self.repetitions = 0

    def update(self, angle: float | None, trunk_lean: float | None) -> dict:
        if angle is None:
            return self.snapshot("Tracking unreliable", trunk_lean)
        if angle < self.down_threshold:
            if self.state == "raised":
                self.repetitions += 1
            self.state = "lowered"
            message = "Raise your arm"
        elif angle >= self.up_threshold:
            self.state = "raised"
            message = "Keep your trunk upright" if (trunk_lean or 0.0) > 0.25 else "Good raise - lower slowly"
        else:
            message = "Raise a little higher"
        return self.snapshot(message, trunk_lean, angle)

    def snapshot(self, message, trunk_lean=None, angle=None):
        return {"angle": angle, "repetitions": self.repetitions, "hold_seconds": 0.0, "message": message, "trunk_lean": trunk_lean}
