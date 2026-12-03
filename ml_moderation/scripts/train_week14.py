"""Fit and compare local CPU models, then export a dependency-free inference artifact."""

import csv
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion
from sklearn.svm import LinearSVC

from ml_moderation.document_validation.predictor import (
    ARTIFACT,
    char_features,
    load_model,
    pair_features,
    predict,
    word_features,
)

ROOT = Path(__file__).parents[1]
DATA = ROOT / "datasets/week14/passages.tsv"
REPORT = ROOT / "reports/week14"


def read_rows():
    return [
        line.split("|") for line in DATA.read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    ]


def fit_courses(train, dev):
    comparison = []
    selected = None
    for branches in (("word",), ("char",), ("word", "char")):
        analyzers = {"word": word_features, "char": char_features}
        vectorizer = FeatureUnion([
            (name, TfidfVectorizer(analyzer=analyzers[name], dtype=np.float32, max_features=3000))
            for name in branches
        ])
        train_matrix = vectorizer.fit_transform([row[-1] for row in train])
        dev_matrix = vectorizer.transform([row[-1] for row in dev])
        for model in (LogisticRegression(C=12), LinearSVC(random_state=14), MultinomialNB()):
            model.fit(train_matrix, [row[1] for row in train])
            start = perf_counter()
            predictions = model.predict(dev_matrix)
            comparison.append({
                "task": "course", "features": "+".join(branches), "model": type(model).__name__,
                "dev_macro_f1": f1_score([row[1] for row in dev], predictions, average="macro"),
                "dev_prediction_ms": (perf_counter() - start) * 1000,
            })
            if branches == ("word", "char") and isinstance(model, LogisticRegression):
                selected = vectorizer, model
    return selected, comparison


def pairs(rows):
    for row in rows:
        _, _code, _, title, alternate, body = row
        yield pair_features(title, [body]), 1
        yield pair_features(alternate, [body]), 1
        for other in rows:
            if other is not row:
                yield pair_features(other[3], [body]), 0


def export(vectorizer, course, title):
    branches = []
    offset = 0
    for _, branch in vectorizer.transformer_list:
        branches.append({"features": {
            term: [round(float(branch.idf_[index]), 6), *[
                round(float(coef), 6) for coef in course.coef_[:, offset + index]
            ]] for term, index in branch.vocabulary_.items()
        }})
        offset += len(branch.vocabulary_)
    model = {
        "version": 1, "classes": course.classes_.tolist(), "branches": branches,
        "intercept": course.intercept_.tolist(),
        "title": {"weights": title.coef_[0].tolist(), "intercept": float(title.intercept_[0])},
    }
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACT.write_text(json.dumps(model, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
                        encoding="utf-8")


def evaluate(expected, actual):
    return {
        "accuracy": accuracy_score(expected, actual),
        "macro_f1": f1_score(expected, actual, average="macro"),
        "weighted_f1": f1_score(expected, actual, average="weighted"),
        "labels": sorted(set(expected) | set(actual)),
        "confusion_matrix": confusion_matrix(expected, actual).tolist(),
        "per_class": classification_report(expected, actual, output_dict=True, zero_division=0),
    }


def main():
    rows = read_rows()
    train, dev, test = ([row for row in rows if row[0] == split] for split in ("train", "dev", "test"))
    (vectorizer, course), comparison = fit_courses(train, dev)
    train_x, train_y = zip(*pairs(train))
    dev_x, dev_y = zip(*pairs(dev))
    for alternative in (LinearSVC(random_state=14, class_weight="balanced"),
                        LogisticRegression(C=12, class_weight="balanced")):
        alternative.fit(train_x, train_y)
        start = perf_counter()
        predictions = alternative.predict(dev_x)
        comparison.append({
            "task": "title", "features": "overlap+chunks", "model": type(alternative).__name__,
            "dev_macro_f1": f1_score(dev_y, predictions, average="macro"),
            "dev_prediction_ms": (perf_counter() - start) * 1000,
        })
    # Use LR for the runtime because it exports normalized scores for the abstention policy.
    title = alternative
    export(vectorizer, course, title)
    test_x, test_y = zip(*pairs(test))
    expected = [row[1] for row in test]
    actual = course.predict(vectorizer.transform([row[-1] for row in test])).tolist()
    runtime = load_model()
    course_pairs = [
        (code, row[1] == code, predict(row[3], code, [row[-1]]))
        for row in test for code in runtime["classes"] if code != "NON_ACADEMIC"
    ]
    rejections = {"COURSE_MISMATCH", "NON_ACADEMIC_CONTENT"}
    metrics = {
        "documents": {"train": len(train), "dev": len(dev), "test": len(test)},
        "course": evaluate(expected, actual),
        "title": evaluate(test_y, title.predict(test_x).tolist()),
        "course_relevance_at_argmax": evaluate(
            [expected_match for _, expected_match, _ in course_pairs],
            [prediction["predicted_course"] == code for code, _, prediction in course_pairs],
        ),
        "course_policy": {
            "wrong_course_detected": sum(not match and row["status"] in rejections for _, match, row in course_pairs),
            "wrong_course_total": sum(not match for _, match, _ in course_pairs),
            "valid_pairs": sum(match for _, match, _ in course_pairs),
            "valid_course_rejections": sum(match and row["status"] in rejections for _, match, row in course_pairs),
            "abstentions": sum(row["status"] == "INSUFFICIENT_CONFIDENCE" for _, _, row in course_pairs),
        },
        "language_course_accuracy": {
            language: float(np.mean([prediction == row[1] for row, prediction in zip(test, actual)
                                     if row[2] == language]))
            for language in sorted({row[2] for row in test})
        },
        "artifact_bytes": ARTIFACT.stat().st_size,
    }
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    with (REPORT / "model_comparison.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(comparison[0]))
        writer.writeheader()
        writer.writerows(comparison)
    print(json.dumps({key: value for key, value in metrics.items() if key not in {"course", "title"}}))
    print("Holdout macro F1", metrics["course"]["macro_f1"], metrics["title"]["macro_f1"])


if __name__ == "__main__":
    main()
