"""Frame alignment, missing data, playback state and optional local pose smoke test."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cv2
import numpy as np
from streamlit.testing.v1 import AppTest

from system.app.mock_predict import predict_video
from system.app.pose_preview import MODEL, local_pose
from system.app.skeleton import draw_pose, render_overlay
from system.app.video_io import prepare_preview, video_path


SYSTEM = Path(__file__).resolve().parents[1]
SAMPLE = SYSTEM / "demo" / "walk.mp4"


class DrawingTests(unittest.TestCase):
    def setUp(self):
        self.frame = np.zeros((101, 201, 3), np.uint8)
        self.pose = np.full((33, 4), np.nan, np.float32)
        self.pose[11] = (.25, .5, 0, 1)
        self.pose[13] = (.75, .5, 0, 1)

    def test_normalized_coordinates(self):
        self.assertTrue(draw_pose(self.frame, self.pose))
        self.assertTrue(self.frame[50, 100].any())
        self.assertFalse(self.frame[25, 100].any())

    def test_missing_or_invisible_joint(self):
        for row in [(np.nan, .5, 0, 1), (.75, .5, 0, .1), (1.2, .5, 0, 1)]:
            self.pose[13] = row
            self.assertFalse(draw_pose(self.frame, self.pose))
            self.assertFalse(self.frame.any())
        self.assertFalse(draw_pose(self.frame, None))

    def test_no_bridge_across_missing_elbow(self):
        self.pose[15] = self.pose[13]
        self.pose[13] = np.nan
        self.assertFalse(draw_pose(self.frame, self.pose))


class OverlayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = SAMPLE.read_bytes()
        cls.info = prepare_preview(SAMPLE.name, cls.data)
        cls.poses = predict_video(str(SAMPLE))["keypoints"]

    def test_shape_validation(self):
        with self.assertRaises(ValueError):
            render_overlay(SAMPLE, self.info, self.poses[:, :, :3])

    def test_sample_timing_and_motion(self):
        self.assertGreater(self.poses[-1, 11, 0] - self.poses[0, 11, 0], .5)
        with video_path(SAMPLE.name, self.data) as path:
            video = render_overlay(path, self.info, self.poses)
        self.assertFalse(video.mismatch)
        self.assertEqual((video.frames, video.drawn), (90, 90))
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "test.webm"
            out.write_bytes(video.webm)
            capture = cv2.VideoCapture(str(out))
            try:
                self.assertAlmostEqual(capture.get(cv2.CAP_PROP_FPS), 30, delta=.1)
                for i in range(90):
                    ok, frame = capture.read()
                    self.assertTrue(ok)
                    # The gold right knee should follow the corresponding animation frame.
                    x, y = np.rint(self.poses[i, 26, :2] * (959, 539)).astype(int)
                    b, g, r = cv2.split(frame[y-6:y+7, x-6:x+7])
                    self.assertTrue(((r > 165) & (g > 120) & (b < 155)).any(), i)
                self.assertFalse(capture.read()[0])
            finally:
                capture.release()

    def test_no_repeating_or_truncating(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "short.avi"
            writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 12, (160, 120))
            for _ in range(5):
                writer.write(np.zeros((120, 160, 3), np.uint8))
            writer.release()
            info = prepare_preview(path.name, path.read_bytes())
            for length, drawn in [(3, 2), (8, 4), (5, 4)]:
                poses = self.poses[:length].copy()
                poses[1] = np.nan
                overlay = render_overlay(path, info, poses)
                self.assertEqual((overlay.frames, overlay.drawn), (5, drawn))
                self.assertEqual(overlay.mismatch, length != 5)

    def test_missing_model(self):
        with patch("system.app.pose_preview.MODEL", Path("missing-model.task")):
            with self.assertRaisesRegex(ValueError, "尚未安装"):
                with local_pose(30):
                    self.fail("Missing model should not fall back to fake coordinates")

    @unittest.skipUnless(MODEL.exists(), "optional local pose model not installed")
    def test_blank_frame(self):
        with local_pose(30) as detect:
            self.assertIsNone(detect(np.zeros((180, 320, 3), np.uint8), 0))

    def test_toggle_and_clear(self):
        app = AppTest.from_file(str(SYSTEM / "app" / "app.py"), default_timeout=20).run()
        next(b for b in app.button if b.label == "载入示例视频").click().run()
        self.assertFalse(app.exception)
        with patch("algorithm.src.predict.predict_video", side_effect=predict_video):
            next(b for b in app.button if b.label == "开始检测").click().run()
        self.assertTrue(app.toggle[0].value)
        self.assertEqual(app.session_state["overlay"].drawn, 90)
        app.toggle[0].set_value(False).run()
        self.assertFalse(app.get("download_button"))
        with patch("system.app.skeleton.render_overlay", side_effect=AssertionError("recomputed")):
            app.toggle[0].set_value(True).run()
        self.assertTrue(app.get("download_button"))
        next(b for b in app.button if b.label == "更换视频").click().run()
        self.assertNotIn("overlay", app.session_state)
        self.assertFalse(app.exception)
