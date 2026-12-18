"""Read uploads using a temporary path and prepare a browser-friendly preview."""

from contextlib import contextmanager
from dataclasses import dataclass
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2


@dataclass(frozen=True)
class Preview:
    width: int
    height: int
    fps: float
    frames: int
    webm: bytes | None = None


@contextmanager
def video_path(name, data):
    suffix = Path(name).suffix.lower()
    if suffix not in (".mp4", ".avi") or not data:
        raise ValueError("请选择非空的 MP4 或 AVI 视频。")
    with TemporaryDirectory(prefix="poseguard-") as directory:
        path = Path(directory) / ("input" + suffix)
        path.write_bytes(data)
        yield path


def encode_webm(capture, frame, fps, path, draw=None):
    # Chromium cannot play AVI or MPEG-4 Part 2 natively. Use OpenCV's VP8 encoder.
    h, w = frame.shape[:2]
    scale = min(1, 960 / max(h, w))
    size = tuple(max(2, int(d * scale) // 2 * 2) for d in (w, h))
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"VP80"), fps, size)
    try:
        if not writer.isOpened():
            raise ValueError("本机无法生成 WebM 预览，请使用 H.264 编码的 MP4 文件。")
        index = 0
        while frame is not None:
            output = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
            if draw is not None:
                draw(output, index)
            writer.write(output)
            index += 1
            ok, frame = capture.read()
            if not ok:
                break
    finally:
        writer.release()
    data = path.read_bytes()
    if not data:
        raise ValueError("视频编码失败，请尝试其他视频。")
    return data


def prepare_preview(name, data):
    with video_path(name, data) as path:
        # Avoid passing unrelated files (e.g. renamed playlists) to the decoder.
        if path.suffix == ".avi":
            valid = data[:4] == b"RIFF" and data[8:12] == b"AVI "
        else:
            valid = data[4:8] in (b"ftyp", b"moov", b"mdat", b"free", b"wide")
        if not valid:
            raise ValueError("无法读取视频画面，请检查文件格式和扩展名。")
        # Explicit video decoder prevents treating an upload as an image sequence.
        cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)
        try:
            ok, first = cap.read()
            if not ok:
                raise ValueError("无法读取视频画面，请检查文件是否损坏或更换编码。")
            h, w = first.shape[:2]
            fps = cap.get(cv2.CAP_PROP_FPS)
            count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            if not math.isfinite(fps) or fps <= 0 or not math.isfinite(count) or count < 1:
                raise ValueError("无法获取帧率或时长，请重新导出视频。")
            codec = (int(cap.get(cv2.CAP_PROP_FOURCC)) & 0xffffffff).to_bytes(4, "little").lower()
            direct = path.suffix == ".mp4" and codec in (b"avc1", b"h264")
            webm = None if direct else encode_webm(cap, first, fps, path.with_suffix(".webm"))
            return Preview(w, h, fps, int(count), webm)
        finally:
            cap.release()
