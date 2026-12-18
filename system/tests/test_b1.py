"""B1 regression checks. Run from the repo root with python -m unittest system.tests.test_b1."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cv2
from streamlit.testing.v1 import AppTest

from system.app.mock_predict import predict_video
from system.app.video_io import prepare_preview, video_path


SYSTEM = Path(__file__).resolve().parents[1]
SAMPLE = SYSTEM / "demo" / "walk.mp4"


class PreviewTests(unittest.TestCase):
    def test_mp4_plays_without_reencoding(self):
        clip = prepare_preview("步行.MP4", SAMPLE.read_bytes())
        self.assertEqual((clip.width, clip.height, clip.frames), (960, 540, 90))
        self.assertAlmostEqual(clip.fps, 30)
        self.assertIsNone(clip.webm)

    def test_avi_transcodes_to_playable_webm(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.avi"
            src = cv2.VideoCapture(str(SAMPLE))
            writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 15, (320, 180))
            try:
                for _ in range(6):
                    ok, frame = src.read()
                    self.assertTrue(ok)
                    writer.write(cv2.resize(frame, (320, 180)))
            finally:
                src.release()
                writer.release()
            clip = prepare_preview(path.name, path.read_bytes())
            self.assertEqual(clip.frames, 6)
            converted = path.with_suffix(".webm")
            converted.write_bytes(clip.webm)
            capture = cv2.VideoCapture(str(converted))
            try:
                self.assertTrue(capture.read()[0])
            finally:
                capture.release()

    def test_reject_invalid_files(self):
        for name, data in [("empty.mp4", b""), ("bad.avi", b"bad"), ("other.txt", b"bad")]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                prepare_preview(name, data)

    def test_cleanup_after_error(self):
        with self.assertRaises(RuntimeError):
            with video_path("步行.mp4", SAMPLE.read_bytes()) as path:
                self.assertTrue(path.exists())
                raise RuntimeError("failed prediction")
        self.assertFalse(path.parent.exists())


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(SYSTEM / "app" / "app.py"), default_timeout=15).run()
        self.assertFalse(self.app.exception)

    def button(self, label):
        return next(b for b in self.app.button if b.label == label)

    def test_upload_predict_reset(self):
        self.assertTrue(self.button("开始检测").disabled)
        self.app.file_uploader[0].set_value(("自制样本.mp4", SAMPLE.read_bytes(), "video/mp4")).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.get("video")), 1)
        with patch("algorithm.src.predict.predict_video", side_effect=predict_video):
            self.button("开始检测").click().run()
        result = self.app.session_state["result"]
        self.assertEqual(result["fall_time"], 1.33)
        self.assertAlmostEqual(max(result["probs"]), .93)
        self.assertEqual(result["keypoints"].shape, (90, 33, 4))
        self.button("更换视频").click().run()
        self.assertNotIn("result", self.app.session_state)
        self.assertFalse(self.app.get("video"))
        self.assertTrue(self.button("开始检测").disabled)

    def test_bad_upload_then_demo(self):
        self.app.file_uploader[0].set_value(("bad.mp4", b"bad", "video/mp4")).run()
        self.assertTrue(self.app.error)
        self.assertTrue(self.button("开始检测").disabled)
        self.button("载入示例视频").click().run()
        self.assertFalse(self.app.error)
        self.assertFalse(self.button("开始检测").disabled)
