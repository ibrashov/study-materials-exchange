import logging
import os
from time import perf_counter

from fastapi import HTTPException

from ml_moderation.document_validation.pdf_extractor import extract_pdf
from ml_moderation.document_validation.predictor import predict, tokens

logger = logging.getLogger(__name__)
REJECTIONS = {
    "COURSE_MISMATCH": "The uploaded document does not appear to match the selected course.",
    "TITLE_MISMATCH": "The document content does not appear to match the provided material title.",
    "NON_ACADEMIC_CONTENT": "The document does not appear to contain academic material.",
}


def validation_mode():
    if os.getenv("MATERIAL_VALIDATOR_V3_ENABLED", "").lower() not in {"1", "true", "yes", "on"}:
        return "off"
    mode = os.getenv("MATERIAL_VALIDATOR_V3_MODE", "shadow").lower()
    return mode if mode in {"shadow", "enforce"} else "off"


def analyze(path, title, course_code):
    extraction = extract_pdf(path)
    if extraction.status != "OK":
        return extraction, {"status": extraction.status}, 0
    start = perf_counter()
    if sum(len(tokens(page)) for page in extraction.pages) < 25:
        decision = {"status": "OCR_REQUIRED" if extraction.images else "INSUFFICIENT_CONTENT"}
    else:
        try:
            decision = predict(title, course_code, extraction.pages)
        except (OSError, ValueError, KeyError, TypeError, ArithmeticError):
            decision = {"status": "MODEL_UNAVAILABLE"}
    return extraction, decision, (perf_counter() - start) * 1000


def enforce_document_validation(path, title, course_code, filename):
    mode = validation_mode()
    if mode == "off":
        return
    if not (filename or "").lower().endswith(".pdf"):
        status = "INVALID_EXTENSION"
        extraction_ms = inference_ms = 0
    else:
        extraction, decision, inference_ms = analyze(path, title, course_code)
        status, extraction_ms = decision["status"], extraction.elapsed_ms
    logger.info("document_validation mode=%s status=%s extraction_ms=%.1f inference_ms=%.1f",
                mode, status, extraction_ms, inference_ms)
    if mode == "enforce" and status in REJECTIONS:
        raise HTTPException(422, REJECTIONS[status])
