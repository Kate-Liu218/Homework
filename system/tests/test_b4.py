"""B4 integration tests. The real smoke test uses the local Full model."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cv2
import joblib
import numpy as np
from streamlit.testing.v1 import AppTest

from algorithm.src.extract import POSE_MODEL_PATH
from algorithm.src.predict import MODEL_PATH
from system.app.detection import detect, is_urfd
from system.app.mock_predict import normal_demo
from system.app.video_io import Preview, prepare_preview, video_path

SYSTEM = Path(__file__).resolve().parents[1]
SAMPLE = SYSTEM / "demo" / "walk.mp4"


class DetectionTests(unittest.TestCase):
    def setUp(self):
        self.info = prepare_preview(SAMPLE.name, SAMPLE.read_bytes())

    def test_reject_missing_or_misaligned_keypoints(self):
        good = normal_demo("sample")
        for points in [None, np.zeros((89, 33, 4)), np.zeros((90, 33, 3)),
                       np.zeros((90, 33, 4), dtype=np.uint8)]:
            with self.subTest(shape=np.shape(points)), patch(
                "algorithm.src.predict.predict_video", return_value=dict(good, keypoints=points)
            ), self.assertRaisesRegex(ValueError, "骨架数据"):
                detect(SAMPLE, self.info, SAMPLE.name)

    def test_timestamps_must_fit_clip_in_seconds(self):
        good = normal_demo("sample")
        for response in [dict(good, times=[500], probs=[0.1]),
                         dict(good, is_fall=True, fall_time=500)]:
            with patch("algorithm.src.predict.predict_video", return_value=response):
                with self.assertRaisesRegex(ValueError, "视频时长"):
                    detect(SAMPLE, self.info, SAMPLE.name)

    def test_short_clip_is_not_a_negative_result(self):
        with patch("algorithm.src.predict.predict_video") as predict:
            with self.assertRaisesRegex(ValueError, "不足 30 帧"):
                detect(SAMPLE, Preview(960, 540, fps=30, frames=29), SAMPLE.name)
            predict.assert_not_called()

    def test_packed_video_preserves_frames_and_coordinates(self):
        info = Preview(640, 240, fps=30, frames=30)
        self.assertFalse(is_urfd("custom.mp4", info))
        self.assertFalse(is_urfd("fall-01-cam0.mp4", self.info))
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.avi"
            writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"FFV1"), 30, (640, 240))
            frame = np.zeros((240, 640, 3), np.uint8)
            for i in range(30):
                frame[:, 320:] = (255, i, 80)
                writer.write(frame)
            writer.release()

            def predict(file):
                capture = cv2.VideoCapture(file)
                try:
                    self.assertEqual(capture.get(cv2.CAP_PROP_FPS), 30)
                    for i in range(30):
                        ok, rgb = capture.read()
                        self.assertTrue(ok)
                        self.assertEqual(rgb.shape, (240, 320, 3))
                        self.assertEqual(tuple(rgb[0, 0]), (255, i, 80))
                finally:
                    capture.release()
                points = np.full((30, 33, 4), np.nan, np.float32)
                points[3, 11] = (.5, .4, -.2, 1)
                return dict(times=[.5], probs=[.1], is_fall=False, fall_time=None,
                            keypoints=points)

            with patch("algorithm.src.predict.predict_video", side_effect=predict):
                result, threshold = detect(path, info, "fall-01-cam0.mp4")
            self.assertEqual(threshold, joblib.load(MODEL_PATH)["threshold"])
            np.testing.assert_allclose(result["keypoints"][3, 11], [.75, .4, -.1, 1])
            self.assertTrue(np.isnan(result["keypoints"][0]).all())

    def test_model_failure_clears_old_results_and_overlay(self):
        app = AppTest.from_file(str(SYSTEM / "app" / "app.py"), default_timeout=30).run()
        next(b for b in app.button if b.label == "载入示例视频").click().run()
        with patch("algorithm.src.predict.predict_video", side_effect=normal_demo):
            next(b for b in app.button if b.label == "开始检测").click().run()
        self.assertIn("overlay", app.session_state)
        with patch("algorithm.src.predict.predict_video", side_effect=FileNotFoundError):
            next(b for b in app.button if b.label == "重新检测").click().run()
        self.assertFalse(app.exception)
        self.assertIn("模型", app.error[0].value)
        for key in ("overlay", "threshold", "result"):
            self.assertNotIn(key, app.session_state)
        self.assertFalse(app.get("download_button"))
        self.assertTrue(app.get("video"))

    @unittest.skipUnless(POSE_MODEL_PATH.is_file(), "install Pose Landmarker Full first")
    def test_real_model_on_walk(self):
        with video_path(SAMPLE.name, SAMPLE.read_bytes()) as path:
            result, threshold = detect(path, self.info, SAMPLE.name)
        self.assertFalse(path.exists())
        self.assertEqual(result["keypoints"].shape, (90, 33, 4))
        self.assertEqual(result["keypoints"].dtype, np.float32)
        self.assertTrue(np.isfinite(result["keypoints"]).any())
        np.testing.assert_allclose(result["times"], (15 + np.arange(13) * 5) / 30)
        self.assertEqual(threshold, joblib.load(MODEL_PATH)["threshold"])
        self.assertLess(max(result["probs"]), threshold)
        self.assertFalse(result["is_fall"])
        self.assertIsNone(result["fall_time"])
