import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException, UploadFile
from pg_base import PostgresCase
from pypdf import PdfWriter

from backend.app.services.document_validation import enforce_document_validation
from backend.app.services.storage import save_pdf, settings
from ml_moderation.document_validation.extraction_worker import sample_pages
from ml_moderation.document_validation.pdf_extractor import (
    extract_pdf,
    extraction_slots,
)
from ml_moderation.document_validation.predictor import load_model, predict, tokens
from ml_moderation.scripts.benchmark_week14 import fixture


def pdf_bytes(pages=1, encrypted=False):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(100, 100)
    if encrypted:
        writer.encrypt("test-password")
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


class Week14Tests(unittest.TestCase):
    def test_sampling_and_technical_tokens(self):
        self.assertEqual(sample_pages(3, 8), [0, 1, 2])
        self.assertEqual(sample_pages(101, 3), [0, 50, 100])
        self.assertEqual(tokens("C++ TCP/IP SELECT Қазақша"), ["c++", "tcp/ip", "select", "қазақша"])

    def test_worker_blank_corrupt_and_encrypted(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / "test.pdf"
            pdf.write_bytes(pdf_bytes(10))
            result = extract_pdf(pdf)
            self.assertEqual(result.status, "OK")
            self.assertEqual(result.total_pages, 10)
            self.assertEqual(len(result.sampled_pages), 8)
            self.assertEqual(result.characters, 7)
            for data in (b"%PDF-broken", pdf_bytes(encrypted=True), pdf_bytes(0)):
                with self.subTest(data_size=len(data)):
                    pdf.write_bytes(data)
                    self.assertEqual(extract_pdf(pdf).status, "INVALID_PDF")

    def test_concurrency_and_timeout(self):
        with extraction_slots():
            self.assertEqual(extract_pdf("ignored").status, "RESOURCE_LIMIT_EXCEEDED")
        from subprocess import TimeoutExpired

        with patch("subprocess.run", side_effect=TimeoutExpired("test", 1)):
            self.assertEqual(extract_pdf("ignored").status, "EXTRACTION_TIMEOUT")
        self.assertTrue(extraction_slots().acquire(blocking=False))
        extraction_slots().release()

    def test_classifier(self):
        self.assertIn("DB101", load_model()["classes"])
        body = [("SQL joins combine relational tables. A SELECT query uses matching keys on "
                "both sides of a join. A left join preserves rows when the second table has no match.")]
        self.assertEqual(predict("SQL joins", "DB101", body)["predicted_course"], "DB101")
        self.assertEqual(predict("SQL joins", "UNKNOWN", body)["status"], "INSUFFICIENT_CONFIDENCE")

    def test_storage_gate_and_modes(self):
        data = pdf_bytes()
        cases = (("off", False, 0), ("shadow", False, 1), ("enforce", True, 1))
        for mode, rejected, calls in cases:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory, (
                patch.multiple(settings, storage_backend="local", uploads_dir=Path(directory))
            ), patch.dict("os.environ", {"MATERIAL_VALIDATOR_V3_ENABLED": "true",
                                         "MATERIAL_VALIDATOR_V3_MODE": mode}), patch(
                "backend.app.services.document_validation.analyze"
            ) as analyze:
                from ml_moderation.document_validation.pdf_extractor import Extraction

                analyze.return_value = Extraction("OK"), {"status": "COURSE_MISMATCH"}, 1
                upload = UploadFile(io.BytesIO(data), filename="test.pdf")
                def callback(path):
                    enforce_document_validation(path, "SQL", "DB101", "test.pdf")

                if rejected:
                    with self.assertRaises(HTTPException) as error:
                        save_pdf(upload, before_store=callback)
                    self.assertEqual(error.exception.status_code, 422)
                    self.assertEqual(list(Path(directory).iterdir()), [])
                else:
                    name, size = save_pdf(upload, before_store=callback)
                    self.assertEqual(size, len(data))
                    self.assertEqual((Path(directory) / name).read_bytes(), data)
                self.assertEqual(analyze.call_count, calls)


class Week14UploadTests(PostgresCase):
    def test_real_model_in_shadow_and_enforce(self):
        text = (
            "SQL joins combine relational tables. A SELECT query pairs rows using a matching key in the ON clause. "
            "A left join preserves unmatched rows on the left. Filtering those rows in WHERE can change the result."
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sql.pdf"
            fixture(path, text, 3)
            body = path.read_bytes()
        xp_before = self.client.get("/api/gamification/me", headers=self.one).json()["xp_points"]
        with patch.dict("os.environ", {
            "MATERIAL_VALIDATOR_V2_ENABLED": "false",
            "MATERIAL_VALIDATOR_V3_ENABLED": "true",
            "MATERIAL_VALIDATOR_V3_MODE": "enforce",
        }):
            rejected = self.upload(title="SQL joins", body=body, course_id=1)
            self.assertEqual(rejected.status_code, 422, rejected.text)
            self.assertEqual(list(self.stored_files()), [])
            listing = self.client.get("/api/materials", headers=self.one).json()
            self.assertFalse(any(item["title"] == "SQL joins" for item in listing["items"]))
            self.assertEqual(
                self.client.get("/api/gamification/me", headers=self.one).json()["xp_points"], xp_before,
            )
        with patch.dict("os.environ", {
            "MATERIAL_VALIDATOR_V2_ENABLED": "false",
            "MATERIAL_VALIDATOR_V3_ENABLED": "true",
            "MATERIAL_VALIDATOR_V3_MODE": "shadow",
        }):
            accepted = self.upload(title="SQL joins", body=body, course_id=1)
            self.assertEqual(accepted.status_code, 201, accepted.text)
            self.assertEqual(
                self.client.get("/api/gamification/me", headers=self.one).json()["xp_points"], xp_before + 50,
            )
