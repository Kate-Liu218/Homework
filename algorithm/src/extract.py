"""Extract MediaPipe Pose landmarks and export one CSV per video."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import cv2
import mediapipe as mp
import numpy as np


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
POSE_MODEL_PATH = Path(sys.prefix) / "share" / "pose_landmarker_full.task"
POSE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_full/float16/1/pose_landmarker_full.task"
)
POSE_MODEL_SHA256 = "5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1"
VIDEO_SUFFIXES = {".mp4", ".avi"}
LANDMARK_COUNT = 33
CSV_HEADER = ",".join(
    ["frame_idx"]
    + [f"{name}{point}" for point in range(LANDMARK_COUNT) for name in ("x", "y", "z", "vis")]
)


def _install_pose_model() -> None:
    from urllib.request import urlopen

    if POSE_MODEL_PATH.is_file() and sha256(POSE_MODEL_PATH.read_bytes()).hexdigest() == POSE_MODEL_SHA256:
        print(f"Pose Landmarker Full already verified: {POSE_MODEL_PATH}")
        return
    with urlopen(POSE_MODEL_URL, timeout=60) as response:
        data = response.read()
    if sha256(data).hexdigest() != POSE_MODEL_SHA256:
        raise ValueError("姿态模型下载校验失败。")
    POSE_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=POSE_MODEL_PATH.parent) as directory:
        candidate = Path(directory) / POSE_MODEL_PATH.name
        candidate.write_bytes(data)
        candidate.replace(POSE_MODEL_PATH)
    print(f"Installed Pose Landmarker Full: {POSE_MODEL_PATH}")


def _pose_options() -> mp.tasks.vision.PoseLandmarkerOptions:
    if not POSE_MODEL_PATH.is_file():
        raise FileNotFoundError("请先运行 python -m algorithm.src.extract --install-model 安装姿态模型。")
    data = POSE_MODEL_PATH.read_bytes()
    if sha256(data).hexdigest() != POSE_MODEL_SHA256:
        raise ValueError("姿态模型校验失败，请重新运行 python -m algorithm.src.extract --install-model。")
    return mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=data),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_poses=1,
    )


def extract_keypoints(
    video_path: str | Path, *, crop_urfd_rgb: bool = False
) -> tuple[np.ndarray, float]:
    """Return one (33, 4) float32 landmark array per decoded frame and the FPS.

    Pass crop_urfd_rgb for the official URFD videos with depth on the left and
    RGB on the right. A frame with no detected pose contains only NaN values.
    """
    capture = cv2.VideoCapture(str(video_path))
    frames = []
    missing_pose = np.full((LANDMARK_COUNT, 4), np.nan, dtype=np.float32)
    try:
        if not capture.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            fps = 30.0
        source_frame_count = capture.get(cv2.CAP_PROP_FRAME_COUNT)
        timestamp_ms = -1
        with mp.tasks.vision.PoseLandmarker.create_from_options(_pose_options()) as pose:
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                if crop_urfd_rgb:
                    if frame.shape[:2] != (240, 640):
                        raise ValueError(f"Expected a 640x240 URFD video: {video_path}")
                    frame = frame[:, 320:]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                timestamp_ms = max(timestamp_ms + 1, round(len(frames) * 1000 / fps))
                result = pose.detect_for_video(image, timestamp_ms)
                if not result.pose_landmarks:
                    frames.append(missing_pose)
                    continue
                frames.append(np.asarray(
                    [(p.x, p.y, p.z, p.visibility) for p in result.pose_landmarks[0]],
                    dtype=np.float32,
                ))
    finally:
        capture.release()

    if not frames:
        raise ValueError(f"No decodable frames: {video_path}")
    if crop_urfd_rgb and len(frames) != source_frame_count:
        raise ValueError(f"Decoded {len(frames)} of {source_frame_count:g} frames: {video_path}")
    return np.stack(frames), fps


def extract_batch(videos: list[Path], output_dir: Path, *, crop_urfd_rgb: bool) -> None:
    """Write keypoint CSVs and a frame-weighted detection summary."""
    output_dir.mkdir(parents=True, exist_ok=True)
    video_stats = []
    with TemporaryDirectory(prefix=".extract-", dir=output_dir) as staging_dir:
        staging = Path(staging_dir)
        for index, video in enumerate(videos, start=1):
            keypoints, fps = extract_keypoints(video, crop_urfd_rgb=crop_urfd_rgb)
            count = len(keypoints)
            missing = int(np.isnan(keypoints).all(axis=(1, 2)).sum())
            rows = np.column_stack((np.arange(count), keypoints.reshape(count, -1)))
            np.savetxt(
                staging / f"{video.stem}.csv", rows, delimiter=",", header=CSV_HEADER,
                comments="", fmt=["%d"] + ["%.9g"] * (LANDMARK_COUNT * 4),
            )
            video_stats.append({
                "video": video.name,
                "fps": fps,
                "total_frames": count,
                "failed_frames": missing,
                "failure_rate": missing / count,
            })
            print(f"[{index}/{len(videos)}] {video.name}: {missing}/{count} missed", flush=True)

        total_frames = sum(video["total_frames"] for video in video_stats)
        failed_frames = sum(video["failed_frames"] for video in video_stats)
        summary = {
            "pose_landmarker": {
                "mediapipe_version": mp.__version__,
                "model": POSE_MODEL_PATH.name,
                "sha256": POSE_MODEL_SHA256,
            },
            "video_count": len(videos),
            "total_frames": total_frames,
            "failed_frames": failed_frames,
            "failure_rate": failed_frames / total_frames,
            "videos": video_stats,
        }
        summary_name = "detection_summary.json"
        (staging / summary_name).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        for video in videos:
            filename = f"{video.stem}.csv"
            (staging / filename).replace(output_dir / filename)
        (staging / summary_name).replace(output_dir / summary_name)
    print(f"Overall: {failed_frames}/{total_frames} missed ({failed_frames / total_frames:.2%})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("videos", type=Path, nargs="*", help="Video files. Default: all URFD files in raw/.")
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR / "keypoints")
    parser.add_argument("--urfd-rgb", action="store_true", help="Crop the RGB half of explicit URFD inputs.")
    parser.add_argument("--install-model", action="store_true", help="Install and verify the local pose model.")
    args = parser.parse_args()

    if args.install_model:
        _install_pose_model()
        return

    crop_urfd_rgb = args.urfd_rgb or not args.videos
    videos = args.videos or sorted(
        path for path in (DATA_DIR / "raw").iterdir() if path.is_file() and path.suffix.lower() in VIDEO_SUFFIXES
    )
    if not videos:
        parser.error("no MP4 or AVI videos were found")
    if len({video.stem.casefold() for video in videos}) != len(videos):
        parser.error("video basenames must be unique to avoid overwriting CSV files")
    for video in videos:
        if not video.is_file() or video.suffix.lower() not in VIDEO_SUFFIXES:
            parser.error(f"expected an existing MP4 or AVI video: {video}")
    extract_batch(videos, args.output_dir, crop_urfd_rgb=crop_urfd_rgb)


if __name__ == "__main__":
    main()
