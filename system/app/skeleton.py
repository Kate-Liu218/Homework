"""Draw normalized image-space poses and encode a silent, frame-aligned preview."""

from contextlib import nullcontext
from dataclasses import dataclass

import cv2
import numpy as np

from system.app.pose_preview import local_pose
from system.app.video_io import encode_webm

# MediaPipe Pose indices, BGR colors. Only major joints are needed for playback.
LEFT = (11, 13, 15, 23, 25, 27, 31)
RIGHT = (12, 14, 16, 24, 26, 28, 32)
MINT, GOLD, WHITE, OUTLINE = (195, 255, 56), (55, 197, 255), (255, 255, 255), (66, 35, 12)


def draw_pose(frame, pose):
    """Modify a BGR frame in place. Missing joints never bridge a gap."""
    if pose is None:
        return False
    h, w = frame.shape[:2]
    good = (np.isfinite(pose).all(axis=1) & (pose[:, 3] >= 0.5)
            & (pose[:, :2] >= 0).all(axis=1) & (pose[:, :2] <= 1).all(axis=1))
    points = {i: tuple(np.rint(pose[i, :2] * (w - 1, h - 1)).astype(int))
              for i in (*LEFT, *RIGHT, 0) if good[i]}
    width = max(2, round(min(h, w) / 145))
    lines = []
    for joints, color in ((LEFT, MINT), (RIGHT, GOLD)):
        shoulder, elbow, wrist, hip, knee, ankle, toe = joints
        for a, b in ((shoulder, elbow), (elbow, wrist), (shoulder, hip),
                     (hip, knee), (knee, ankle), (ankle, toe)):
            if a in points and b in points:
                lines.append((points[a], points[b], color))
    for a, b in ((11, 12), (23, 24)):
        if a in points and b in points:
            lines.append((points[a], points[b], WHITE))
    if all(i in points for i in (0, 11, 12)):
        neck = tuple((a + b) // 2 for a, b in zip(points[11], points[12]))
        lines.append((neck, points[0], WHITE))
    if not lines:
        return False

    for a, b, _ in lines:
        cv2.line(frame, a, b, OUTLINE, width + 3, cv2.LINE_AA)
    for a, b, color in lines:
        cv2.line(frame, a, b, color, width, cv2.LINE_AA)
    for i, point in points.items():
        color = MINT if i in LEFT else GOLD if i in RIGHT else WHITE
        cv2.circle(frame, point, width + 3, OUTLINE, -1, cv2.LINE_AA)
        cv2.circle(frame, point, width + 1, color, -1, cv2.LINE_AA)
        cv2.circle(frame, point, max(1, width // 2), WHITE, -1, cv2.LINE_AA)
    return True


@dataclass(frozen=True)
class Overlay:
    webm: bytes
    frames: int
    drawn: int
    mismatch: bool


def render_overlay(path, preview, keypoints=None, progress=None):
    """Use supplied (N,33,4) coordinates, or explicitly request local pose preview."""
    if keypoints is not None:
        if (not isinstance(keypoints, np.ndarray) or keypoints.ndim != 3
                or keypoints.shape[1:] != (33, 4) or keypoints.dtype.kind != "f"):
            raise ValueError("骨架数据应为 (N, 33, 4) 浮点数组。")
        def lookup(frame, index):
            return keypoints[index] if index < len(keypoints) else None

        source = nullcontext(lookup)
    else:
        source = local_pose(preview.fps)

    frames = drawn = 0
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)
    try:
        ok, first = cap.read()
        if not ok:
            raise ValueError("无法解码骨架视频。")
        with source as detect:
            def draw(frame, index):
                nonlocal frames, drawn
                drawn += draw_pose(frame, detect(frame, index))
                frames += 1
                if progress and frames % max(1, preview.frames // 50) == 0:
                    progress(min(frames / preview.frames, 1.0))

            video = encode_webm(cap, first, preview.fps, path.with_suffix(".pose.webm"), draw)
    finally:
        cap.release()
    mismatch = keypoints is not None and len(keypoints) != frames
    return Overlay(video, frames, drawn, mismatch)
