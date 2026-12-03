import json
import os
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from threading import BoundedSemaphore
from time import perf_counter


def setting(name, default, minimum, maximum):
    try:
        value = int(os.getenv(f"MATERIAL_VALIDATOR_V3_{name}", default))
    except ValueError:
        return default
    return min(maximum, max(minimum, value))


@lru_cache(maxsize=1)
def extraction_slots():
    return BoundedSemaphore(setting("MAX_CONCURRENT", 1, 1, 2))


@dataclass(frozen=True)
class Extraction:
    status: str
    pages: tuple[str, ...] = ()
    total_pages: int = 0
    sampled_pages: tuple[int, ...] = ()
    images: bool = False
    truncated: bool = False
    elapsed_ms: float = 0

    @property
    def characters(self):
        return len("\n".join(self.pages))


def extract_pdf(path):
    slots = extraction_slots()
    if not slots.acquire(blocking=False):
        return Extraction("RESOURCE_LIMIT_EXCEEDED")
    start = perf_counter()
    try:
        command = [
            sys.executable, "-I", "-X", "utf8",
            str(Path(__file__).with_name("extraction_worker.py")),
            str(Path(path).resolve()),
            str(setting("MAX_PAGES", 8, 1, 24)),
            str(setting("MAX_CHARS", 20000, 500, 50000)),
            str(setting("MEMORY_MIB", 128, 64, 192)),
        ]
        process = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=setting("TIMEOUT_SECONDS", 3, 1, 15), check=True,
        )
        result = json.loads(process.stdout)
        for name in ("pages", "sampled_pages"):
            if name in result:
                result[name] = tuple(result[name])
    except subprocess.TimeoutExpired:
        result = {"status": "EXTRACTION_TIMEOUT"}
    except (OSError, ValueError, subprocess.CalledProcessError):
        result = {"status": "EXTRACTOR_UNAVAILABLE"}
    finally:
        slots.release()
    return Extraction(**result, elapsed_ms=(perf_counter() - start) * 1000)
