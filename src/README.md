# src: where the code is

The code of Study Materials Exchange is in these folders at the root of the repository. It is not moved into `src/` because Render builds the API from the repository root (`uvicorn backend.app.main:app`) and the website from `frontend/` (see [`render.yaml`](../render.yaml)); moving the folders would break the live site.

| Folder | What is inside |
| --- | --- |
| [`backend/app/`](../backend/app/) | FastAPI API: `api/` routes, `models/` (SQLAlchemy tables), `schemas/`, `services/` (storage, 2FA, gamification, request limits, backups, upload checks, AI assistant), `core/` settings, `db/` session and seed |
| [`backend/migrations/`](../backend/migrations/) | Alembic migrations `0001`–`0006` |
| [`frontend/src/`](../frontend/src/) | React 19 + Vite: pages in `features/` and `pages/`, shared parts in `components/`, API client in `api/`, English, Russian and Kazakh texts in `locales/` |
| [`ml_moderation/`](../ml_moderation/) | ML models and training scripts that check upload titles and PDF contents |
| [`database/`](../database/) | SQL schema, ER notes and sample queries from Week 9 |
| [`scripts/`](../scripts/) | Local PostgreSQL, backup and restore, search benchmark |
| [`tests/`](../tests/) | Backend tests (run against a separate test database) |
| [`seed/`](../seed/) | Demo data: a demo student and three sample PDFs |

How to run everything: see [How to run](../README.md#how-to-run) in the main README.
