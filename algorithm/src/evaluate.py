"""Reproduce the A7 test-set tables and figures from the saved A5 model."""

import csv

import joblib
import matplotlib
import numpy as np
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, precision_recall_fscore_support

from .features import FEATURE_NAMES
from .train import ALGORITHM_DIR, load_splits, rule_predictions

matplotlib.use("Agg")
from matplotlib import pyplot as plt


def main() -> None:
    bundle = joblib.load(ALGORITHM_DIR / "models" / "model.pkl")
    model = bundle["model"]
    if tuple(bundle["feature_names"]) != FEATURE_NAMES or list(model.classes_) != [0, 1]:
        raise ValueError("Model features or class labels do not match the evaluation pipeline")
    test_x, test_y = load_splits(ALGORITHM_DIR / "data")["test"]
    predictions = {
        "Rule baseline": rule_predictions(test_x, **bundle["rule_thresholds"]),
        "Random forest": model.predict_proba(test_x)[:, 1] >= bundle["threshold"],
    }
    results = ALGORITHM_DIR / "results"
    headings = ("accuracy", "precision", "recall", "f1")
    scores = []
    for decision in predictions.values():
        precision, recall, f1, _ = precision_recall_fscore_support(
            test_y, decision, average="binary", zero_division=0,
        )
        scores.append((accuracy_score(test_y, decision), precision, recall, f1))

    with (results / "metrics_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("model", *headings, "evaluated_windows", "fall_windows"))
        for name, row in zip(predictions, scores):
            writer.writerow((name, *(f"{value:.6f}" for value in row), len(test_y), int(test_y.sum())))

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4), layout="constrained")
    for ax, (name, decision) in zip(axes, predictions.items()):
        ConfusionMatrixDisplay.from_predictions(
            test_y, decision, labels=[0, 1], display_labels=["Normal", "Fall"],
            cmap="Blues", colorbar=False, ax=ax, im_kw={"vmin": 0, "vmax": len(test_y)},
        )
        ax.set_title(name)
    fig.suptitle(f"Confusion matrices · {len(test_y)} usable URFD test windows")
    fig.savefig(results / "confusion_matrix.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.6, 4.1), layout="constrained")
    x = np.arange(len(headings))
    for index, (name, row, color) in enumerate(zip(predictions, scores, ("#64748b", "#14786d"))):
        bars = ax.bar(x + (index - 0.5) * 0.34, row, 0.34, label=name, color=color)
        ax.bar_label(bars, labels=[f"{value:.1%}" for value in row], fontsize=9, padding=3)
    ax.set(xticks=x, xticklabels=("Accuracy", "Precision", "Recall", "F1"), ylim=(0, 1.15),
           title=f"Classifier comparison · {len(test_y)} usable URFD test windows", ylabel="Score")
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncols=2, frameon=False)
    fig.savefig(results / "model_comparison.png", dpi=180)
    plt.close(fig)

    importance = model.feature_importances_
    order = np.argsort(importance, kind="stable")
    fig, ax = plt.subplots(figsize=(8.4, 7.8), layout="constrained")
    ax.barh([FEATURE_NAMES[i].replace("_", " ") for i in order], importance[order], color="#14786d")
    ax.set(title="Random forest feature importance", xlabel="Mean decrease in impurity")
    fig.savefig(results / "feature_importance.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
