"""Run local PDF validation without uploading or storing the document."""

import argparse
import json
from pathlib import Path
from types import SimpleNamespace

from fastapi import HTTPException

from backend.app.services.document_validation import REJECTIONS, analyze
from backend.app.services.moderation import enforce_material_moderation
from backend.app.services.storage import validate_pdf
from backend.app.services.title_validation import enforce_title_validation

COURSES = {
    "DB101": "Database Systems",
    "PROG101": "Introduction to Programming",
    "BIS101": "Basics of Information Systems",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=str(COURSES))
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--case", nargs=2, action="append", metavar=("COURSE", "TITLE"), required=True)
    parser.add_argument("--mode", choices=("off", "shadow", "enforce"), default="shadow")
    args = parser.parse_args()
    for code, title in args.case:
        if code not in COURSES:
            parser.error(f"Choose a course from {', '.join(COURSES)}")
        course = SimpleNamespace(course_code=code, course_name=COURSES[code], description=None)
        output = {"course": code, "title": title, "filename": args.pdf.name, "mode": args.mode}
        stage = "V1"
        try:
            enforce_material_moderation(title=title, filename=args.pdf.name)
            output["V1"] = "passed"
            stage = "V2"
            enforce_title_validation(title, course)
            output["V2"] = "passed or disabled by configuration"
            stage = "PDF"
            validate_pdf(args.pdf)
            output["final"] = "allowed"
            if args.mode != "off":
                extracted, decision, inference_ms = analyze(args.pdf, title, code)
                output.update(decision, extraction_status=extracted.status, pages=extracted.total_pages,
                              sampled_pages=extracted.sampled_pages, characters=extracted.characters,
                              extraction_ms=extracted.elapsed_ms, inference_ms=inference_ms,
                              total_v3_ms=extracted.elapsed_ms + inference_ms)
                if args.mode == "enforce" and decision["status"] in REJECTIONS:
                    output["final"] = "rejected"
        except HTTPException as error:
            output.update(final="rejected", stage=stage, http_status=error.status_code, reason=error.detail)
        print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
