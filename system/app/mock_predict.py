"""前端并行开发用替身推理接口（负责人：杨宇江使用，接口契约与 algorithm/src/predict.py 一致）。

用途：在陈昊宇交付真实模型（12/21）之前，杨宇江直接调用本模块的 `predict_video()`
完成界面布局、骨架绘制、报警横幅和概率曲线绘制；联调时仅需将导入路径改为：
    from algorithm.src.predict import predict_video
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import numpy as np

MOCK_THRESHOLD = 0.50


def predict_video(video_path: str) -> dict[str, Any]:
    """返回符合 `doc/api/predict-interface.md` 契约的模拟推理结果。

    Args:
        video_path: 视频文件路径（替身实现仅用于接口联调，不实际读取文件内容）。

    Returns:
        dict[str, Any]: 包含 times, probs, is_fall, fall_time, keypoints 5 个字段。
    """
    return _sample([0.06, 0.08, 0.11, 0.15, 0.24, 0.62, 0.89, 0.93, 0.91, 0.85, 0.72, 0.40, 0.18])


def normal_demo(video_path: str) -> dict[str, Any]:
    """低于模拟阈值的对照序列，仅用于测试未报警界面。"""
    return _sample([0.05, 0.09, 0.08, 0.12, 0.17, 0.22, 0.18, 0.13, 0.16, 0.11, 0.08, 0.09, 0.06])


def _sample(probs: list[float]) -> dict[str, Any]:
    # 窗口中心时刻，30 帧窗口、步长 5 帧、30 fps。
    times = [round((i * 5 + 15) / 30, 2) for i in range(len(probs))]

    # 与 walk.mp4 同源的逐帧投影，只用于内置样例。概率仍是固定的接口测试数据。
    fixture = Path(__file__).resolve().parents[1] / "demo" / "walk_pose.npz"
    with np.load(fixture, allow_pickle=False) as archive:
        keypoints = archive["keypoints"]

    fall_time = next((t for t, p in zip(times, probs) if p >= MOCK_THRESHOLD), None)

    return {
        "times": times,
        "probs": probs,
        "is_fall": fall_time is not None,
        "fall_time": fall_time,
        "keypoints": keypoints,
    }
