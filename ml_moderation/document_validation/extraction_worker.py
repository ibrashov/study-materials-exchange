"""Standalone worker. Keep imports independent of the backend and ML runtime."""

import json
import sys


def sample_pages(total, limit):
    count = min(total, limit)
    if count == 1:
        return [total // 2]
    return [i * (total - 1) // (count - 1) for i in range(count)]


def extract(path, max_pages, max_chars):
    from pypdf import PdfReader

    with open(path, "rb") as source:
        if source.read(5) != b"%PDF-":
            return {"status": "INVALID_PDF"}
        source.seek(0)
        reader = PdfReader(source, strict=True)
        if reader.is_encrypted:
            return {"status": "INVALID_PDF"}
        total = len(reader.pages)
        if not total:
            return {"status": "INVALID_PDF"}
        indices = sample_pages(total, max_pages)
        quota = (max_chars - len(indices) + 1) // len(indices)
        pages = []
        images = False
        truncated = False
        for index in indices:
            page = reader.pages[index]
            contents = page.get_contents()
            if contents is not None and len(contents.get_data()) > 2_000_000:
                return {"status": "RESOURCE_LIMIT_EXCEEDED"}
            content = page.extract_text()
            if len(content.strip()) < 40:
                images |= bool(len(page.images))
            truncated |= len(content) > quota
            pages.append(content[:quota])
        return {
            "status": "OK",
            "pages": pages,
            "total_pages": total,
            "sampled_pages": [i + 1 for i in indices],
            "images": images,
            "truncated": truncated,
        }


def main():
    path, pages, chars, memory = sys.argv[1:]
    if sys.platform.startswith("linux"):
        import resource

        bytes_limit = int(memory) * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (bytes_limit, bytes_limit))
    try:
        result = extract(path, int(pages), int(chars))
    except MemoryError:
        result = {"status": "RESOURCE_LIMIT_EXCEEDED"}
    except Exception:  # noqa: BLE001 - Untrusted parser errors stay inside the worker.
        result = {"status": "INVALID_PDF"}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
