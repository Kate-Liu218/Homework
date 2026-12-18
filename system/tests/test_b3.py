"""B3 alarm behavior, predictor contract checks and Streamlit state."""

from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from system.app.mock_predict import MOCK_THRESHOLD, _sample, normal_demo, predict_video
from system.app.probability import probability_chart, validate_result


class ProbabilityTests(unittest.TestCase):
    def test_first_window_not_peak(self):
        result = predict_video("demo.mp4")
        validate_result(result)
        self.assertTrue(result["is_fall"])
        self.assertEqual(result["fall_time"], 1.33)
        self.assertEqual(max(result["probs"]), .93)
        self.assertEqual(result["times"][result["probs"].index(.93)], 1.67)

    def test_equal_threshold_and_repeated_crossings(self):
        result = _sample([.2, MOCK_THRESHOLD, .1, .98])
        self.assertEqual(result["fall_time"], result["times"][1])

    def test_normal_without_marker(self):
        result = normal_demo("demo.mp4")
        validate_result(result)
        self.assertFalse(result["is_fall"])
        self.assertIsNone(result["fall_time"])
        spec = probability_chart(result, MOCK_THRESHOLD).to_dict()
        rules = [layer for layer in spec["layer"] if layer["mark"]["type"] == "rule"]
        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0]["data"]["values"], [{"prob": MOCK_THRESHOLD}])

    def test_single_window_zero_second(self):
        result = dict(times=[0.0], probs=[1.0], is_fall=True, fall_time=0.0)
        validate_result(result)
        spec = probability_chart(result, MOCK_THRESHOLD).to_dict()
        markers = [layer["mark"].get("text") for layer in spec["layer"]]
        self.assertIn("首次 0.00s", markers)

    def test_invalid_windows(self):
        valid = predict_video("demo.mp4")
        for times, probs in [([], []), ([0, 1], [.5]), ([1, 1], [.1, .2]),
                             ([1, 0], [.1, .2]), ([-1], [.5]), ([float("inf")], [.5]),
                             ([1], [float("nan")]), ([1], [1.1]), ([1], [-.01]),
                             ([1], [True]), ([1], ["0.6"])]:
            with self.subTest(times=times, probs=probs), self.assertRaises(ValueError):
                validate_result(dict(valid, times=times, probs=probs))

    def test_invalid_decisions(self):
        valid = predict_video("demo.mp4")
        for decision, first in [(True, None), (False, 0), (True, -1),
                                (True, float("nan")), ("False", None)]:
            with self.subTest(decision=decision, first=first), self.assertRaises(ValueError):
                validate_result(dict(valid, is_fall=decision, fall_time=first))
        with self.assertRaises(ValueError):
            validate_result({})


class AlarmUITests(unittest.TestCase):
    def setUp(self):
        system = Path(__file__).resolve().parents[1]
        self.app = AppTest.from_file(str(system / "app" / "app.py"), default_timeout=20).run()
        self.app.file_uploader[0].set_value(
            ("walk.mp4", (system / "demo" / "walk.mp4").read_bytes(), "video/mp4")
        ).run()
        predictor = patch("algorithm.src.predict.predict_video", side_effect=predict_video)
        self.predictor = predictor.start()
        self.addCleanup(predictor.stop)
        self.click("开始检测")

    def click(self, name):
        next(b for b in self.app.button if b.label == name).click().run()
        self.assertFalse(self.app.exception)

    def markup(self):
        return "".join(element.proto.body for element in self.app.get("html"))

    def test_switch_and_clear(self):
        self.assertIn('role="alert"', self.markup())
        self.assertIn("1.33 秒", self.markup())
        self.predictor.side_effect = normal_demo
        self.click("重新检测")
        self.assertIn("未检测到跌倒", self.markup())
        self.assertIn("22%", self.markup())
        self.assertNotIn("1.33 秒", self.markup())
        self.assertNotIn('role="alert"', self.markup())
        self.predictor.side_effect = predict_video
        self.click("重新检测")
        self.assertIn("跌倒报警", self.markup())
        self.click("更换视频")
        self.assertNotIn("result", self.app.session_state)
        self.assertNotIn('role="alert"', self.markup())

    def test_bad_response_clears_stale_alert_then_recovers(self):
        with patch("algorithm.src.predict.predict_video", return_value={}):
            self.click("重新检测")
        self.assertTrue(self.app.error)
        self.assertNotIn("result", self.app.session_state)
        self.assertNotIn('role="alert"', self.markup())
        self.click("开始检测")
        self.assertFalse(self.app.error)
        self.assertIn("跌倒报警", self.markup())
