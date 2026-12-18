"""算法推理接口（负责人：陈昊宇）。

本模块为 `algorithm/` 向 `system/` 暴露的冻结接口契约实现文件。
接口规范详见：`doc/api/predict-interface.md`。
"""

from __future__ import annotations

from typing import Any
import numpy as np

from . import features


def extract_keypoints(video_path: str) -> tuple[np.ndarray, float]:
    """逐帧提取视频中的 MediaPipe 33 个姿态关键点。

    Args:
        video_path: 输入视频文件路径（.mp4 / .avi）。

    Returns:
        tuple[np.ndarray, float]:
            - keypoints: shape 为 (N, 33, 4) 的 float32 数组，最后一维为 (x, y, z, visibility)；
              未检测到人体的帧应填充 np.nan。
            - fps: 视频帧率（float）。
    """
    raise NotImplementedError("请由陈昊宇在 12/19–12/21 期间实现 extract_keypoints()")


def compute_features(keypoints: np.ndarray, fps: float) -> np.ndarray:
    """对关键点序列做预处理、归一化及滑动窗口特征提取。

    Args:
        keypoints: shape 为 (N, 33, 4) 的关键点数组。
        fps: 视频帧率。

    Returns:
        np.ndarray: shape 为 (W, F) 的 float32 特征矩阵（W 为窗口数量，F 为特征维数）。
    """
    return features.compute_features(keypoints, fps)


def predict_video(video_path: str) -> dict[str, Any]:
    """对单段视频执行完整跌倒检测推理。

    Args:
        video_path: 输入视频文件路径。

    Returns:
        dict[str, Any]: 必须包含以下 5 个键：
            - "times" (list[float]): 每个窗口对应的时间（秒）
            - "probs" (list[float]): 每个窗口的跌倒概率，范围 [0.0, 1.0]
            - "is_fall" (bool): 是否检测到跌倒
            - "fall_time" (float | None): 首次跌倒时刻（秒），未跌倒为 None
            - "keypoints" (np.ndarray): shape 为 (N, 33, 4)，供界面绘制骨架叠加
    """
    raise NotImplementedError("请由陈昊宇于 12/21（M2 里程碑）前交付 predict_video()")
