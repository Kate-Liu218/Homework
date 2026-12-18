"""Compute fixed-window motion features from MediaPipe Pose landmarks."""

from __future__ import annotations

import math

import numpy as np


WINDOW_SIZE = 30
WINDOW_STRIDE = 5
MAX_GAP = 5
MIN_VALID_SAMPLES = 15
VISIBILITY_THRESHOLD = 0.5
EPSILON = 1e-6

NOSE = 0
SHOULDERS = (11, 12)
HIPS = (23, 24)
SIGNAL_NAMES = (
    "torso_tilt_deg",
    "hip_height",
    "hip_down_speed",
    "head_height",
    "head_down_speed",
    "body_aspect_ratio",
)
FEATURE_NAMES = tuple(
    f"{name}_{stat}" for name in SIGNAL_NAMES for stat in ("mean", "std", "min", "max")
)


def window_frame_bounds(frame_count: int) -> np.ndarray:
    """Return each full window's inclusive [start, end] source frame indices."""
    starts = np.arange(0, frame_count - WINDOW_SIZE + 1, WINDOW_STRIDE, dtype=np.int64)
    return np.column_stack((starts, starts + WINDOW_SIZE - 1))


def _interpolate_short_gaps(keypoints: np.ndarray) -> np.ndarray:
    """Fill bounded gaps of up to MAX_GAP frames independently for each landmark."""
    repaired = keypoints.copy()
    valid = np.isfinite(repaired).all(axis=2)
    repaired[~valid] = np.nan
    for index, observed in enumerate(valid.T):
        anchors = np.flatnonzero(observed)
        distances = np.diff(anchors)
        short_gaps = np.flatnonzero((distances > 1) & (distances <= MAX_GAP + 1))
        for gap in short_gaps:
            left, right = anchors[gap:gap + 2]
            weight = np.arange(1, right - left)[:, None] / (right - left)
            repaired[left + 1:right, index] = (
                (1 - weight) * repaired[left, index] + weight * repaired[right, index]
            )
    return repaired


def _frame_signals(keypoints: np.ndarray, fps: float) -> np.ndarray:
    xy = keypoints[:, :, :2]
    hips = xy[:, HIPS, :].mean(axis=1)
    shoulders = xy[:, SHOULDERS, :].mean(axis=1)
    torso = shoulders - hips
    torso_length = np.linalg.norm(torso, axis=1)
    valid_torso = np.isfinite(torso_length) & (torso_length > EPSILON)
    if not valid_torso.any():
        return np.full((len(xy), len(SIGNAL_NAMES)), np.nan)

    # Pose geometry uses a hip-centred coordinate system and a per-frame scale.
    normalized = np.full_like(xy, np.nan)
    np.divide(xy - hips[:, None, :], torso_length[:, None, None], out=normalized,
              where=valid_torso[:, None, None])
    normalized_torso = normalized[:, SHOULDERS, :].mean(axis=1)
    tilt = np.degrees(np.arctan2(np.abs(normalized_torso[:, 0]), np.abs(normalized_torso[:, 1])))

    # A fixed scale in image coordinates preserves translation and its derivative.
    scale = np.median(torso_length[valid_torso])
    image_y = np.column_stack((hips[:, 1], xy[:, NOSE, 1]))
    heights = (1 - image_y) / scale
    down_speeds = np.diff(image_y, axis=0, prepend=np.nan) * (fps / scale)

    visible = (keypoints[:, :, 3] >= VISIBILITY_THRESHOLD) & np.isfinite(normalized).all(axis=2)
    upper = np.where(visible[:, :, None], normalized, -np.inf).max(axis=1)
    lower = np.where(visible[:, :, None], normalized, np.inf).min(axis=1)
    box = upper - lower
    aspect_ratio = np.full(len(xy), np.nan)
    np.divide(box[:, 0], box[:, 1], out=aspect_ratio,
              where=(visible.sum(axis=1) >= 2) & (box[:, 1] > EPSILON))

    return np.column_stack((tilt, heights[:, 0], down_speeds[:, 0],
                            heights[:, 1], down_speeds[:, 1], aspect_ratio))


def compute_features(keypoints: np.ndarray, fps: float) -> np.ndarray:
    """Return float32 features in FEATURE_NAMES order, one row per full window.

    Rows with too few finite samples for any signal are entirely NaN. Their
    positions still match window_frame_bounds so callers can keep frame alignment.
    """
    poses = np.asarray(keypoints, dtype=np.float64)
    if poses.ndim != 3 or poses.shape[1:] != (33, 4):
        raise ValueError("keypoints must have shape (N, 33, 4)")
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be positive and finite")

    bounds = window_frame_bounds(len(poses))
    features = np.full((len(bounds), len(FEATURE_NAMES)), np.nan, dtype=np.float32)
    if not len(bounds):
        return features

    signals = _frame_signals(_interpolate_short_gaps(poses), fps)
    for row, (start, end) in enumerate(bounds):
        window = signals[start:end + 1]
        available = np.isfinite(window)
        if (available.sum(axis=0) < MIN_VALID_SAMPLES).any():
            continue
        statistics = []
        for signal, valid in zip(window.T, available.T):
            samples = signal[valid]
            statistics.extend((samples.mean(), samples.std(), samples.min(), samples.max()))
        features[row] = statistics
    return features
