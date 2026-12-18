"""Bridge the frozen five-field predictor and the video preview."""

import re

import cv2
import joblib
import numpy as np

from system.app.probability import validate_result


def is_urfd(name, preview):
    """Match only the documented Camera 0 layout and original filenames."""
    return (preview.width, preview.height) == (640, 240) and re.fullmatch(
        r"(?:fall|adl)-[0-9]{2}-cam0\.mp4", name, re.IGNORECASE
    ) is not None


def _rgb_video(path, preview):
    # predict_video only recognizes URFD in algorithm/data/raw. Keep uploads
    # in the per-request temporary directory and preserve decoded RGB pixels.
    rgb_path = path.with_name("rgb.avi")
    writer = cv2.VideoWriter(str(rgb_path), cv2.VideoWriter_fourcc(*"FFV1"),
                             preview.fps, (320, 240))
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)
    try:
        if not writer.isOpened():
            raise ValueError("无法生成无损 URFD 彩色视频，请检查 FFV1 编码支持。")
        for _ in range(preview.frames):
            ok, frame = cap.read()
            if not ok or frame.shape[:2] != (240, 640):
                raise ValueError("无法完整读取 URFD 视频。")
            writer.write(frame[:, 320:])
    finally:
        cap.release()
        writer.release()
    return rgb_path


def detect(path, preview, name):
    # Lazy import keeps the uploader usable when the inference stack is missing.
    from algorithm.src.features import WINDOW_SIZE
    from algorithm.src.predict import MODEL_PATH, predict_video

    if preview.frames < WINDOW_SIZE:
        raise ValueError(f"视频不足 {WINDOW_SIZE} 帧，请上传更长的视频。")
    packed = is_urfd(name, preview)
    source = _rgb_video(path, preview) if packed else path
    result = predict_video(str(source))
    validate_result(result)
    points = result.get("keypoints")
    if (not isinstance(points, np.ndarray) or points.dtype.kind != "f"
            or points.shape != (preview.frames, 33, 4)):
        raise ValueError(f"骨架数据应为 ({preview.frames}, 33, 4) 浮点数组，请检查视频帧数。")
    if packed:
        points[:, :, 0] = 0.5 + 0.5 * points[:, :, 0]
        points[:, :, 2] *= 0.5
    duration = preview.frames / preview.fps
    if result["times"][-1] > duration or (result["fall_time"] or 0) > duration:
        raise ValueError("预测时刻超出了视频时长，请检查时间单位是否为秒。")

    # The contract omits the threshold. Read it from the same repository model
    # as predict_video, never from the upload or from a hard-coded UI default.
    threshold = float(joblib.load(MODEL_PATH)["threshold"])
    if not 0 < threshold <= 1:
        raise ValueError("模型的跌倒阈值无效。")
    return result, threshold
