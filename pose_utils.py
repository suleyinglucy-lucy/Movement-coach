"""Pose and geometry helpers for the movement-coach prototype."""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np


def calculate_angle(a: Iterable[float], b: Iterable[float], c: Iterable[float]) -> float:
    """Return the angle ABC in degrees."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    c = np.asarray(c, dtype=float)
    ba = a - b
    bc = c - b
    denominator = np.linalg.norm(ba) * np.linalg.norm(bc)
    if denominator == 0:
        return float("nan")
    cosine = np.dot(ba, bc) / denominator
    return math.degrees(math.acos(float(np.clip(cosine, -1.0, 1.0))))


def midpoint(a: Iterable[float], b: Iterable[float]) -> np.ndarray:
    return (np.asarray(a, dtype=float) + np.asarray(b, dtype=float)) / 2.0


def normalized_midpoint_y(landmarks, first: int, second: int) -> float:
    """Return the normalized image y-coordinate of two landmarks' midpoint."""
    return float((landmarks[first].y + landmarks[second].y) / 2.0)


def landmark_xy(landmark, width: int, height: int) -> tuple[int, int]:
    return int(landmark.x * width), int(landmark.y * height)


def average_visibility(landmarks, indices: Iterable[int]) -> float:
    values = [float(landmarks[i].visibility) for i in indices]
    return sum(values) / len(values)
