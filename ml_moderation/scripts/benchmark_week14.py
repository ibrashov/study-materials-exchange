"""Generate harmless PDF fixtures and measure local extraction and V3 latency."""

import argparse
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import perf_counter

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.app.services.document_validation import analyze
from ml_moderation.document_validation.extraction_worker import sample_pages


def fixture(path, text, count):
    writer = PdfWriter()
    for _ in range(count):
        page = writer.add_blank_page(width=612, height=792)
        font = DictionaryObject({
            NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        })
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
        })
        stream = DecodedStreamObject()
        safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream.set_data(f"BT /F1 12 Tf 36 700 Td ({safe}) Tj ET".encode("ascii"))
        page.replace_contents(stream.flate_encode())
    writer.write(path)


def summary(samples):
    samples = sorted(samples)
    return {"p50_ms": median(samples), "p95_ms": samples[(95 * len(samples) + 99) // 100 - 1]}


def compare(path, count):
    from importlib.metadata import PackageNotFoundError, version

    from pypdf import PdfReader

    indices = sample_pages(count, 8)

    def pypdf():
        with path.open("rb") as source:
            reader = PdfReader(source, strict=True)
            return sum(len(reader.pages[index].extract_text()) for index in indices)

    def pymupdf():
        import pymupdf as fitz

        with fitz.open(path) as reader:
            return sum(len(reader[index].get_text()) for index in indices)

    def pdfium():
        import pypdfium2

        with pypdfium2.PdfDocument(path) as reader:
            return sum(len(reader[index].get_textpage().get_text_range()) for index in indices)

    result = {}
    for name, extract in (("pypdf", pypdf), ("PyMuPDF", pymupdf), ("pypdfium2", pdfium)):
        try:
            installed = version(name)
        except PackageNotFoundError:
            continue
        characters = extract()
        timings = []
        for _ in range(10):
            start = perf_counter()
            extract()
            timings.append((perf_counter() - start) * 1000)
        result[name] = {"version": installed, "characters": characters, **summary(timings)}
    return result


def sample_memory(stop, peaks):
    import psutil

    parent = psutil.Process()
    while not stop.is_set():
        parent_rss = parent.memory_info().rss
        children_rss = 0
        for child in parent.children(recursive=True):
            try:
                children_rss += child.memory_info().rss
            except psutil.NoSuchProcess:
                continue
        for key, value in (("parent", parent_rss), ("children", children_rss),
                           ("combined", parent_rss + children_rss)):
            peaks[key] = max(peaks.get(key, 0), value)
        stop.wait(0.02)


def main():
    from ml_moderation.scripts.train_week14 import REPORT, read_rows

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path)
    args = parser.parse_args()
    rows = read_rows()
    english = {row[3]: row[-1] for row in rows if row[2] == "en"}
    if args.fixtures:
        args.fixtures.mkdir(parents=True, exist_ok=True)
        for title in ("SQL joins", "Database normalization", "Python loops", "Football results"):
            fixture(args.fixtures / (title + ".pdf"), english[title], 3)
        writer = PdfWriter()
        writer.add_blank_page(612, 792)
        writer.write(args.fixtures / "Blank.pdf")
    measurements = {}
    with TemporaryDirectory() as directory:
        path = Path(directory) / "sample.pdf"
        for count in (1, 5, 10, 50, 100):
            fixture(path, english["SQL joins"], count)
            extraction, inference, complete = [], [], []
            peaks = {}
            stop = Event()
            sampler = Thread(target=sample_memory, args=(stop, peaks))
            sampler.start()
            try:
                for _ in range(10):
                    start = perf_counter()
                    result, decision, inference_ms = analyze(path, "SQL joins", "DB101")
                    complete.append((perf_counter() - start) * 1000)
                    if result.status != "OK":
                        raise RuntimeError(result.status)
                    extraction.append(result.elapsed_ms)
                    inference.append(inference_ms)
            finally:
                stop.set()
                sampler.join()
            measurements[count] = {
                "bytes": path.stat().st_size, "decision": decision["status"],
                "extraction": summary(extraction), "inference": summary(inference),
                "sampled_peak_working_set_bytes": peaks,
                "v3_total": summary(complete), "parser_comparison": compare(path, count),
            }
    (REPORT / "benchmark.json").write_text(json.dumps(measurements, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
