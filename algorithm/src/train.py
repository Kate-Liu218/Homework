"""Train and compare the rule baseline and random forest on the A2 video splits."""

from __future__ import annotations

import argparse
import csv
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from .extract import CSV_HEADER
from .features import FEATURE_NAMES, compute_features, window_frame_bounds


ALGORITHM_DIR = Path(__file__).resolve().parents[1]
SPLITS = ("train", "val", "test")
SEED = 42
TILT_COLUMN = FEATURE_NAMES.index("torso_tilt_deg_max")
DOWN_SPEED_COLUMN = FEATURE_NAMES.index("hip_down_speed_max")


def load_splits(data_dir: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Use A2's split and inclusive fall interval for every window of each video."""
    with (data_dir / "labels.csv").open(newline="", encoding="utf-8") as stream:
        labels = list(csv.DictReader(stream))
    keypoint_dir = data_dir / "keypoints"
    sources = json.loads((keypoint_dir / "detection_summary.json").read_text(encoding="utf-8"))["videos"]
    by_video = {source["video"]: source for source in sources}
    stems = [Path(row["video"]).stem.casefold() for row in labels]
    if len(stems) != len(set(stems)) or len(by_video) != len(sources):
        raise ValueError("Video names and CSV stems must be unique")
    if {row["video"] for row in labels} != set(by_video):
        raise ValueError("labels.csv and A3 detection_summary.json must list the same videos")

    groups = {split: [] for split in SPLITS}
    windows = dict.fromkeys(SPLITS, 0)
    for row in labels:
        video = row["video"]
        split = row["split"]
        if split not in groups:
            raise ValueError(f"Invalid split for {video}: {split}")
        source = by_video[video]
        frame_count = source["total_frames"]
        with (keypoint_dir / f"{Path(video).stem}.csv").open(encoding="utf-8") as stream:
            if stream.readline().strip() != CSV_HEADER:
                raise ValueError(f"Unexpected keypoint columns: {video}")
            rows = np.loadtxt(stream, delimiter=",", ndmin=2, dtype=np.float32)
        if rows.shape != (frame_count, 133) or not np.array_equal(rows[:, 0], np.arange(frame_count)):
            raise ValueError(f"Keypoint rows must match the original frame indices: {video}")

        first, last = int(row["fall_start"]), int(row["fall_end"])
        if (first, last) != (-1, -1) and not 0 <= first <= last < frame_count:
            raise ValueError(f"Invalid fall interval for {video}: {first}, {last}")
        bounds = window_frame_bounds(frame_count)
        target = (first >= 0) & (bounds[:, 0] <= last) & (bounds[:, 1] >= first)
        matrix = compute_features(rows[:, 1:].reshape(frame_count, 33, 4), source["fps"])
        usable = np.isfinite(matrix).all(axis=1)
        groups[split].append((matrix[usable], target[usable].astype(np.int8)))
        windows[split] += len(matrix)

    datasets = {}
    for split, clips in groups.items():
        if not clips:
            raise ValueError(f"No videos in the {split} split")
        matrices, targets = zip(*clips)
        matrix, target = np.concatenate(matrices), np.concatenate(targets)
        if len(np.unique(target)) != 2:
            raise ValueError(f"The {split} split needs usable windows from both classes")
        datasets[split] = matrix, target
        print(f"{split}: {len(clips)} videos, {len(target)}/{windows[split]} usable windows, "
              f"{int(target.sum())} fall windows")
    return datasets


def rule_predictions(matrix: np.ndarray, tilt_deg: float, down_speed: float) -> np.ndarray:
    """Flag windows whose maximum torso tilt and maximum hip descent reach both thresholds."""
    return (matrix[:, TILT_COLUMN] >= tilt_deg) & (matrix[:, DOWN_SPEED_COLUMN] >= down_speed)


def _validation_rank(expected: np.ndarray, predicted: np.ndarray) -> tuple[float, float]:
    _, recall, f1, _ = precision_recall_fscore_support(
        expected, predicted, average="binary", zero_division=0,
    )
    return f1, recall


def _print_metrics(method: str, expected: np.ndarray, predicted: np.ndarray) -> None:
    precision, recall, f1, _ = precision_recall_fscore_support(
        expected, predicted, average="binary", zero_division=0,
    )
    tn, fp, fn, tp = confusion_matrix(expected, predicted, labels=[0, 1]).ravel()
    accuracy = accuracy_score(expected, predicted)
    print(f"{method}: Accuracy={accuracy:.4f} Precision={precision:.4f} "
          f"Recall={recall:.4f} F1={f1:.4f} (TN={tn}, FP={fp}, FN={fn}, TP={tp})")


def _save_and_verify(destination: Path, bundle: dict, test_x: np.ndarray, expected: np.ndarray) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".train-", dir=destination.parent) as staging:
        candidate = Path(staging) / destination.name
        joblib.dump(bundle, candidate, compress=3)
        restored = joblib.load(candidate)
        for key in ("feature_names", "threshold", "rule_thresholds"):
            if restored[key] != bundle[key]:
                raise ValueError(f"Saved model metadata did not round-trip: {key}")
        np.testing.assert_array_equal(restored["model"].classes_, [0, 1])
        np.testing.assert_array_equal(restored["model"].predict_proba(test_x), expected)
        candidate.replace(destination)
    print(f"Saved and verified {destination}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-path", type=Path, default=ALGORITHM_DIR / "models" / "model.pkl")
    args = parser.parse_args()
    splits = load_splits(ALGORITHM_DIR / "data")
    train_x, train_y = splits["train"]
    val_x, val_y = splits["val"]

    # Choose thresholds using validation F1, with recall as the first tie-breaker.
    tilt_grid = range(20, 86, 5)
    speed_grid = [step / 2 for step in range(1, 17)]
    tilt, down_speed = max(
        product(tilt_grid, speed_grid),
        key=lambda pair: _validation_rank(val_y, rule_predictions(val_x, *pair)),
    )
    model = RandomForestClassifier(
        n_estimators=200, min_samples_leaf=3, class_weight="balanced_subsample", random_state=SEED,
    )
    model.fit(train_x, train_y)
    val_proba = model.predict_proba(val_x)[:, 1]
    threshold = max(
        (step / 100 for step in range(5, 100, 5)),
        key=lambda value: _validation_rank(val_y, val_proba >= value),
    )
    print(f"Validation thresholds: torso tilt >= {tilt} deg, hip descent >= {down_speed:g}, "
          f"forest fall probability >= {threshold:.2f}")
    print("Validation metrics:")
    _print_metrics("Rules", val_y, rule_predictions(val_x, tilt, down_speed))
    _print_metrics("Random forest", val_y, val_proba >= threshold)

    test_x, test_y = splits["test"]
    test_proba = model.predict_proba(test_x)
    print("Test metrics (same usable windows for both methods):")
    _print_metrics("Rules", test_y, rule_predictions(test_x, tilt, down_speed))
    _print_metrics("Random forest", test_y, test_proba[:, 1] >= threshold)
    _save_and_verify(args.model_path, {
        "model": model,
        "threshold": threshold,
        "feature_names": FEATURE_NAMES,
        "rule_thresholds": {"tilt_deg": tilt, "down_speed": down_speed},
    }, test_x, test_proba)


if __name__ == "__main__":
    main()
