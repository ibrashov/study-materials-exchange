"""Plot the measured comparison results and extraction latency."""

import csv
import json
from collections import defaultdict

import matplotlib.pyplot as plt

from ml_moderation.scripts.train_week14 import REPORT


def main():
    destination = REPORT / "figures"
    destination.mkdir(exist_ok=True)
    with (REPORT / "model_comparison.csv").open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    figure, axes = plt.subplots(1, 2, figsize=(12, 6), layout="constrained")
    for axis, task in zip(axes, ("course", "title"), strict=True):
        selected = [row for row in rows if row["task"] == task]
        axis.barh([f'{row["model"]} · {row["features"]}' for row in selected],
                  [float(row["dev_macro_f1"]) for row in selected])
        axis.set(xlim=(0, 1), xlabel="Development macro F1", title=task.capitalize())
        axis.invert_yaxis()
    figure.savefig(destination / "model-comparison.png", dpi=150)
    plt.close(figure)

    benchmark = json.loads((REPORT / "benchmark.json").read_text(encoding="utf-8"))
    figure, axis = plt.subplots(figsize=(7, 4), layout="constrained")
    for statistic in ("p50_ms", "p95_ms"):
        axis.plot([int(count) for count in benchmark],
                  [row["extraction"][statistic] for row in benchmark.values()],
                  marker="o", label=statistic.removesuffix("_ms"))
    axis.set(xlabel="PDF page count", ylabel="Milliseconds", title="Isolated pypdf extraction")
    axis.legend()
    figure.savefig(destination / "extraction-latency.png", dpi=150)
    plt.close(figure)

    sampling = REPORT / "sampling_comparison.csv"
    if sampling.exists():
        decisions = defaultdict(lambda: [0, 0, 0])
        with sampling.open(encoding="utf-8") as source:
            for row in csv.DictReader(source):
                index = (0 if row["decision"] == row["expected"] else
                         1 if row["decision"] == "INSUFFICIENT_CONFIDENCE" else 2)
                decisions[row["strategy"]][index] += 1
        figure, axis = plt.subplots(figsize=(8, 4), layout="constrained")
        offsets = [0] * len(decisions)
        for index, label in enumerate(("Expected decision", "Abstention", "Wrong decision")):
            values = [counts[index] for counts in decisions.values()]
            axis.barh(list(decisions), values, left=offsets, label=label)
            offsets = [left + width for left, width in zip(offsets, values, strict=True)]
        axis.set(xlabel="Controlled cases", title="Decisions by page-sampling strategy")
        axis.legend()
        figure.savefig(destination / "sampling-comparison.png", dpi=150)
        plt.close(figure)


if __name__ == "__main__":
    main()
