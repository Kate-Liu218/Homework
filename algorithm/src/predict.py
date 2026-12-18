"""算法推理接口（负责人：陈昊宇）。

冻结的输入和返回字段见 doc/api/predict-interface.md。
"""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any

import joblib
import numpy as np

from . import extract, features


MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "model.pkl"
URFD_RAW_DIR = (extract.DATA_DIR / "raw").resolve()


def _is_packed_urfd(video_path: str) -> bool:
    path = Path(video_path).resolve()
    return path.parent == URFD_RAW_DIR and re.fullmatch(
        r"(?:fall|adl)-[0-9]{2}-cam0\.mp4", path.name, flags=re.IGNORECASE,
    ) is not None


def extract_keypoints(video_path: str) -> tuple[np.ndarray, float]:
    """提取每帧的 33 个关键点及 FPS，未检测到人体的帧填 NaN。

    仓库 raw 目录中的 URFD 原片使用右半边 RGB 画面的坐标，供特征提取。
    """
    return extract.extract_keypoints(video_path, crop_urfd_rgb=_is_packed_urfd(video_path))


def compute_features(keypoints: np.ndarray, fps: float) -> np.ndarray:
    """从形状为 (N, 33, 4) 的关键点序列生成 (W, F) 的 float32 特征。"""
    return features.compute_features(keypoints, fps)


def predict_video(video_path: str) -> dict[str, Any]:
    """返回窗口中心时刻、跌倒概率、首次报警及用于原画面的骨架坐标。

    部分窗口无特征时用 0.0 占位且不参与报警。没有完整窗口时返回空曲线。
    视频有完整窗口但全部无法评分时抛出 ValueError。
    """
    keypoints, fps = extract_keypoints(video_path)
    matrix = compute_features(keypoints, fps)
    bounds = features.window_frame_bounds(len(keypoints))
    times = (bounds[:, 0] + features.WINDOW_SIZE / 2) / fps
    probs = np.zeros(len(times), dtype=np.float64)
    fall_time = None

    if len(times):
        usable = np.isfinite(matrix).all(axis=1)
        if not usable.any():
            raise ValueError("视频中没有可用于跌倒判断的姿态窗口。")

        bundle = joblib.load(MODEL_PATH)
        classifier = bundle["model"]
        threshold = float(bundle["threshold"])
        if (tuple(bundle["feature_names"]) != features.FEATURE_NAMES
                or classifier.n_features_in_ != matrix.shape[1]
                or not np.array_equal(classifier.classes_, [0, 1])):
            raise ValueError("模型与当前的姿态特征或类别定义不匹配。")
        if not 0 < threshold <= 1:
            raise ValueError("模型的跌倒阈值无效。")

        probs[usable] = classifier.predict_proba(matrix[usable])[:, 1]
        alarms = np.flatnonzero(usable & (probs >= threshold))
        if alarms.size:
            fall_time = float(times[alarms[0]])

    if _is_packed_urfd(video_path):
        # Return overlay coordinates on the original depth-plus-RGB frame.
        keypoints[:, :, 0] = 0.5 + 0.5 * keypoints[:, :, 0]
        keypoints[:, :, 2] *= 0.5

    return {
        "times": times.tolist(),
        "probs": probs.tolist(),
        "is_fall": fall_time is not None,
        "fall_time": fall_time,
        "keypoints": keypoints,
    }
