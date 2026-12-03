"""Evaluate page sampling on controlled long documents with misleading pages."""

import csv
from time import perf_counter

from ml_moderation.document_validation.extraction_worker import sample_pages
from ml_moderation.document_validation.predictor import predict
from ml_moderation.scripts.train_week14 import REPORT, read_rows


def main():
    passages = {row[3]: row[-1] for row in read_rows()}
    sql = passages["SQL joins"]
    python = passages["Python loops"]
    football = passages["Football results"]
    cases = {
        "matching": ([sql] * 20, "ACCEPTED"),
        "misleading_opening": ([sql] * 8 + [python] * 12, "COURSE_MISMATCH"),
        "misleading_ending": ([python] * 12 + [sql] * 8, "COURSE_MISMATCH"),
        "isolated_matching_page": ([football] * 10 + [sql] + [football] * 9, "NON_ACADEMIC_CONTENT"),
        "wrong_title": ([passages["Database normalization"]] * 20, "TITLE_MISMATCH"),
    }
    rows = []
    for name, (pages, expected) in cases.items():
        for strategy, indices in {
            "first": list(range(8)),
            "begin_middle_end": [0, 1, 2, 9, 10, 17, 18, 19],
            "uniform": sample_pages(len(pages), 8),
            "full_reference": list(range(len(pages))),
        }.items():
            started = perf_counter()
            actual = predict("SQL joins", "DB101", [pages[index] for index in indices])
            rows.append({
                "case": name, "strategy": strategy, "pages": len(indices), "expected": expected,
                "decision": actual["status"], "predicted_course": actual["predicted_course"],
                "course_score": actual["course_score"], "title_score": actual["title_score"],
                "inference_ms": (perf_counter() - started) * 1000,
            })
    with (REPORT / "sampling_comparison.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
