"""前端并行开发用替身推理接口（负责人：杨宇江使用，接口契约与 algorithm/src/predict.py 一致）。

用途：在陈昊宇交付真实模型（12/21）之前，杨宇江直接调用本模块的 `predict_video()`
完成界面布局、骨架绘制、报警横幅和概率曲线绘制；联调时仅需将导入路径改为：
    from algorithm.src.predict import predict_video
"""

from __future__ import annotations

from typing import Any
import numpy as np


def predict_video(video_path: str) -> dict[str, Any]:
    """返回符合 `doc/api/predict-interface.md` 契约的模拟推理结果。

    Args:
        video_path: 视频文件路径（替身实现仅用于接口联调，不实际读取文件内容）。

    Returns:
        dict[str, Any]: 包含 times, probs, is_fall, fall_time, keypoints 5 个字段。
    """
    num_frames = 90
    fps = 30.0

    # 构造 13 个模拟滑动窗口（对应 30 帧窗口、步长 5 帧）
    times = [round((i * 5 + 15) / fps, 2) for i in range(13)]
    probs = [0.06, 0.08, 0.11, 0.15, 0.24, 0.62, 0.89, 0.93, 0.91, 0.85, 0.72, 0.40, 0.18]

    # 生成一套简化的中心归一化人体关键点（0~1 图像坐标，visibility=0.95）
    keypoints = np.full((num_frames, 33, 4), 0.5, dtype=np.float32)
    keypoints[:, :, 3] = 0.95

    # 给常见骨架点（鼻0、左右肩11/12、左右髋23/24、左右膝25/26、左右踝27/28）设置合理相对位置
    pose_template = {
        0: (0.50, 0.22),
        11: (0.44, 0.34),
        12: (0.56, 0.34),
        13: (0.40, 0.46),
        14: (0.60, 0.46),
        15: (0.38, 0.56),
        16: (0.62, 0.56),
        23: (0.46, 0.54),
        24: (0.54, 0.54),
        25: (0.46, 0.72),
        26: (0.54, 0.72),
        27: (0.46, 0.88),
        28: (0.54, 0.88),
    }
    for f in range(num_frames):
        # 在第 35 帧之后模拟身体倒向右侧、重心下移
        tilt = max(0.0, min(1.0, (f - 35) / 20.0))
        for idx, (x0, y0) in pose_template.items():
            dx = (0.65 - y0) * 0.45 * tilt
            dy = 0.22 * tilt
            keypoints[f, idx, 0] = np.clip(x0 + dx, 0.05, 0.95)
            keypoints[f, idx, 1] = np.clip(y0 + dy, 0.05, 0.95)
            keypoints[f, idx, 2] = 0.0

    fall_indices = [i for i, p in enumerate(probs) if p >= 0.5]
    is_fall = len(fall_indices) > 0
    fall_time = times[fall_indices[0]] if is_fall else None

    return {
        "times": times,
        "probs": probs,
        "is_fall": is_fall,
        "fall_time": fall_time,
        "keypoints": keypoints,
    }
