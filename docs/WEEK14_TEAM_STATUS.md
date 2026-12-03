# Week 14 team status — Study Materials Exchange

2026-12-03. Course: Basics of Information Systems. Live deployment: [website](https://study-materials-web.onrender.com/) · [API health](https://study-materials-api-v15q.onrender.com/api/health).

## Summary of Week 14 Progress

Week 14 added **Stage 3 ML Upload Validation (`AI Material Validator V3`)**: bounded PDF text extraction and content-level verification against both the selected course and the material title before storing the PDF or recording XP. **Only Ibrashov Anuar** submitted Week 14 changes (`9d1a824`, branch `feature/week14-document-content-validation` → `main`).

| Student / ID | Week 14 Area | Delivered on `main` | Key Commits | Report |
| --- | --- | --- | --- | --- |
| **Ibrashov Anuar** 24B031812 | PDF Document Content Validation (`AI Material Validator V3`) | Isolated subprocess `pypdf` page sampler (≤ 8 pages, ≤ 20k chars, 3s timeout, concurrency semaphore, Linux 128 MiB address-space limit); lightweight pure-Python TF-IDF Logistic Regression (`204.3 KB` `model.json`) checking course relevance & title–body alignment (`COURSE_MISMATCH`, `TITLE_MISMATCH`, `NON_ACADEMIC_CONTENT`); `off` / `shadow` / `enforce` modes integrated into `save_pdf(..., before_store=...)` before storage/DB/XP writes | `9d1a824` | [week14/ANUAR_DOCUMENT_VALIDATION.md](week14/ANUAR_DOCUMENT_VALIDATION.md) |
| **Kozhakhmetov Talgat** 24B031852 | — | No Week 14 changes submitted | — | — |
| **Ainakul Arnur** 24B031609 | — | No Week 14 changes submitted | — | — |
| **Abylay Daryn** 24B031598 | — | No Week 14 changes submitted | — | — |
| **Anuarbek Alibek** 24B031648 | — | No Week 14 changes submitted | — | — |

## Executed Verification Evidence

- **Backend & PostgreSQL test suite:** **139 / 139 passed** (`OK`), including 7 new tests in `tests/test_week14.py` covering page sampling, technical tokenization, blank/corrupt/encrypted PDF handling, extraction timeout/concurrency limits, classifier decisions, and HTTP upload behavior in `shadow` and `enforce` modes (verifying zero DB, storage, and XP side effects on 422 rejection).
- **Browser tests (Playwright):** `frontend/browser-tests/week14.spec.js` verified end-to-end upload flows in both `shadow` and `enforce` modes (screenshots saved under `ml_moderation/reports/week14/browser/`).
- **Zero schema or dependency changes:** No new production packages or Alembic migrations required; controlled via `MATERIAL_VALIDATOR_V3_ENABLED` and `MATERIAL_VALIDATOR_V3_MODE` (`off` by default, `shadow` or `enforce` when enabled).
