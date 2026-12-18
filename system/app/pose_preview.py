"""Optional local pose preview for uploads until the team predictor is available."""

from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import sys

import cv2
import numpy as np

MODEL = Path(sys.prefix) / "share" / "pose_landmarker_lite.task"
URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
CHECKSUM = "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a"


@contextmanager
def local_pose(fps):
    """Generate image-space landmarks on demand, without storing video frames."""
    if not MODEL.is_file():
        raise ValueError("本地姿态模型尚未安装，请按系统运行说明安装，或载入内置示例。")
    data = MODEL.read_bytes()
    if sha256(data).hexdigest() != CHECKSUM:
        raise ValueError("本地姿态模型校验失败，请重新安装模型。")

    import mediapipe as mp

    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=data),
        running_mode=vision.RunningMode.VIDEO,
        num_poses=1,
    )
    with vision.PoseLandmarker.create_from_options(options) as detector:
        def detect(frame, index):
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = detector.detect_for_video(image, round(index * 1000 / fps))
            if not result.pose_landmarks:
                return None
            return np.array([(p.x, p.y, p.z, p.visibility) for p in result.pose_landmarks[0]],
                            dtype=np.float32)

        yield detect


if __name__ == "__main__":
    # Explicit setup only. The web app never contacts the model host.
    from urllib.request import urlopen

    if sys.prefix == sys.base_prefix:
        raise SystemExit("请在项目虚拟环境中安装姿态预览模型。")
    with urlopen(URL, timeout=60) as response:
        data = response.read()
    if sha256(data).hexdigest() != CHECKSUM:
        raise SystemExit("下载内容校验失败，未写入模型。")
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_bytes(data)
    print(f"本地姿态模型已就绪：{MODEL}")
