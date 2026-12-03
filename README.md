# Study Materials Exchange

| | |
| --- | --- |
| **Lecture time** | Friday 9:00–12:00 (Fri 9-12) |
| **Group number and name** | Fri 9-12 stream, project group No. 30 in BIS_Project_Group_Registration.xlsx |
| **Team number** | 15 |
| **Project name** | Study Materials Exchange |
| **Live site** | https://study-materials-web.onrender.com/ (the free server can take about a minute to wake up) |

## Team

| Student ID | GitHub username | Contribution |
| --- | --- | --- |
| 24B031812 | [ibrashov](https://github.com/ibrashov) | Project Manager & System Analyst: architecture and API contracts, Render + Supabase deployment, ML checks for uploads (V1–V3), integration |
| 24B031852 | [deadcell111](https://github.com/deadcell111) | Database & Backend Developer: PostgreSQL and Alembic migrations, Argon2id/JWT sign-in, per-IP request limits (`429`), Gemini assistant retries and fallback |
| 24B031598 | [darynabylai3-arch](https://github.com/darynabylai3-arch) | File Management & Search Developer: PDF storage and download, `pg_trgm` and composite search indexes (300k-row benchmark), AI study assistant with read-only database tools |
| 24B031648 | [alibekn6](https://github.com/alibekn6) | Frontend & Multilanguage Developer: UI redesign and admin screens, EN/RU/KK interface, 20 UX/UI browser tests, gamification fix and public profiles, 30-step user flow test |
| 24B031609 | [arnur-ainakul2](https://github.com/arnur-ainakul2) | Admin Panel & Testing Developer: admin API and role checks, TOTP 2FA with QR code, Trash, scheduled backups |

## What the system does

Students upload PDF study materials (lecture notes, presentations, assignments) for their courses, then anyone can search them by title, course or category and signed-in students can download them. Every upload is checked: it must be a real PDF of up to 50 MB, and small ML models check the title and file name. Students earn XP and badges for sharing, which shows on a leaderboard and public profiles. Administrators manage users, courses and categories, see reports and schedule backups. The interface is in English, Russian and Kazakh, and an optional AI study assistant answers questions about the library.

## How to run

Quick start on macOS or Linux (Python 3.12+, Node 22.12+, PostgreSQL 17 binaries). Windows PowerShell steps and tests are in [Local Setup](#local-setup) below.

~~~bash
python3.12 -m venv .venv && .venv/bin/python -m pip install -r backend/requirements.txt
cp frontend/.env.example frontend/.env && (cd frontend && npm ci)
.venv/bin/python scripts/local_postgres.py start
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m backend.app.db.seed            # courses and categories
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
# second terminal: cd frontend && npm run dev, then open http://127.0.0.1:5173
# optional demo student and sample PDFs: see seed/README.md
~~~

All settings are listed in [`.env.example`](.env.example). Demo accounts are created by the seed scripts with passwords you choose; no real passwords are in this repository.

## Status of the 4 demo components

| Component | Status | What works | Code |
| --- | --- | --- | --- |
| 5+ functions | Works | 1) registration and sign-in with optional 2FA, 2) PDF upload with checks, 3) search and filters, 4) download, 5) Trash with restore, 6) XP, badges, leaderboard and public profiles, 7) AI study assistant (when an API key is set) | [backend routes](backend/app/api/routes/) · [frontend features](frontend/src/features/) |
| Multi-language | Works | Every page in English, Russian and Kazakh; the choice is saved; tests check that the three dictionaries have the same keys | [frontend/src/locales/](frontend/src/locales/) |
| Search | Works | Title, course and category search with filters and pages; trigram and composite indexes; p95 34.8 ms on 300,000 rows | [materials.py](backend/app/api/routes/materials.py#L38-L63) · [migration 0003](backend/migrations/versions/0003_search_indexes.py) |
| Admin panel | Works | Overview, user search, block and unblock, admin role, new courses and categories, course and download reports, storage check, backup schedule | [admin.py](backend/app/api/routes/admin.py) · [frontend admin](frontend/src/features/admin/) |

## Project structure and documents

| Path | What is inside |
| --- | --- |
| `backend/` | Server source code (FastAPI): API routes, services, models, migrations |
| `frontend/` | Web app source code (React 19 + Vite), unit and browser tests |
| `tests/` | Backend tests (run against a separate test database) |
| `ml_moderation/` | ML models, training scripts and evaluation reports for the upload checks |
| `database/` | Week 9 SQL schema, sample queries and the first ERD |
| `seed/` | Demo data: sample PDFs and the loader script ([seed/README.md](seed/README.md)) |
| `scripts/` | Local PostgreSQL, benchmarks, backups and storage checks |
| `docs/` | Project documents and weekly reports |
| `.env.example` | Every setting with placeholder values |
| [`AI_USAGE.md`](AI_USAGE.md) | Which AI tools we used, for what, and what we checked or changed |

The source code is in `backend/` and `frontend/` instead of one `src/` folder, because `render.yaml` builds the API from the repository root and the website from `frontend/`.

Project documents: [aim and objectives](docs/AIM_AND_OBJECTIVES.md) · [competitors and SWOT](docs/COMPETITORS_AND_SWOT.md) · [use-case diagram](docs/USE_CASE_DIAGRAM.md) · [ER diagram](docs/ER_DIAGRAM.md) · [architecture diagram](docs/diagrams/architecture.png)

---

**Live Deployment:** [Website (`study-materials-web`)](https://study-materials-web.onrender.com/) · [API Health (`/api/health`)](https://study-materials-api-v15q.onrender.com/api/health) · [Weekly Progression & Roadmap (Weeks 9–14)](docs/ROADMAP_PROGRESS.md)

University platform for sharing, discovering, and moderating PDF course materials (**Basics of Information Systems** project). Built with **FastAPI**, **React 19 + Vite**, **PostgreSQL 17 + Alembic** (`0001`–`0006`), **Supabase Storage**, three lightweight **CPU ML validation pipelines (Weeks 12–14)**, and full **English / Russian / Kazakh (`ҚАЗ`)** localization.

---

## Key Platform Capabilities

| Area | Implemented Capabilities | Key Docs |
| --- | --- | --- |
| **Authentication & Security** | Argon2id password hashing, HS256 JWT (in-memory client storage), encrypted TOTP **2FA with QR code setup**, per-IP sliding-window rate limiting (`429` + `Retry-After`), server-enforced RBAC | [2FA & Backup](docs/week11/ARNUR_2FA_BACKUP.md), [Rate Limits](docs/week11/TALGAT_REQUEST_LIMIT.md) |
| **Materials & Trash Bin** | Validated unencrypted PDF upload (≤ 50 MB) with atomic DB/storage rollback, `pg_trgm` + composite B-tree fast search, authenticated download, soft-delete **Trash Bin** with restore & permanent cleanup | [Search Indexes](docs/week11/DARYN_INDEXES.md), [Trash & Gamification](docs/week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Three-Stage ML Upload Moderation** | **Stage 1 (Week 12):** Multilingual profanity & obfuscation detector (`310 KB`, F1 `98.82%`). **Stage 2 (Week 13):** Course-aware title validator (`32.6 KB` NumPy, `99.4%` accuracy). **Stage 3 (Week 14):** Bounded PDF body content validator (`204 KB` JSON, `shadow`/`enforce`) before storage/DB/XP writes | [Week 12 ML](docs/week12/ANUAR_ML_MODERATION.md) · [Week 13 ML](docs/week13/ANUAR_SEMANTIC_VALIDATOR.md) · [Week 14 ML](docs/week14/ANUAR_DOCUMENT_VALIDATION.md) |
| **Gamification & Profiles** | Anti-farming XP ledger (`xp_events`), 5 academic ranks, 7 automatic badges, UTC+5 study streaks, public **Leaderboard**, and privacy-safe **Student Profiles** (`#profile/<id>`) with a 12-week activity heatmap | [Gamification & Profiles](docs/week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **AI Study Assistant** | Optional floating assistant (`ChatWidget.jsx`) supporting **Inception Labs Mercury** (`INCEPTION_API_KEY`) and **Google Gemini** (`GEMINI_API_KEY`), equipped with 4 read-only database tools (`search_materials`, `list_courses`, `list_categories`, `get_platform_overview`) | [AI Assistant & 2FA QR](docs/week13/AI_ASSISTANT_AND_2FA_QR.md) |
| **Admin & Scheduled Backups** | User management/blocking, taxonomy creation, course/download reports, orphan storage check, verified `pg_dump` + SHA-256 backups, restore drills, in-app **Backup Scheduler**, and GitHub Actions daily cron | [Backup & Restore](docs/BACKUP_RESTORE.md), [Deployment](docs/DEPLOYMENT.md) |

---

## Step-by-Step Weekly Progress & Reports

Full chronological progression, metrics, and links to all 20+ engineering reports: **[docs/ROADMAP_PROGRESS.md](docs/ROADMAP_PROGRESS.md)**

| Stage | Summary | Team Status & Reports | Verification |
| --- | --- | --- | --- |
| **Week 9** | Relational schema, ERD, sample SQL queries | [Task 9 Check](docs/TASK09_PROGRESS.md) · [ERD](database/ERD.md) | 7 DB tests |
| **Week 10** | Connected FastAPI + React + PostgreSQL prototype, Admin, verified backups | [Week 10 Status](docs/WEEK10_TEAM_STATUS.md) · [5 Role Reports](docs/week10/) | 75 Python · 44 unit · 32 browser |
| **Week 11** | Render + Supabase cloud, 429 rate limits, TOTP 2FA, search indexes, Kazakh UI | [Week 11 Status](docs/WEEK11_TEAM_STATUS.md) · [5 Role Reports](docs/week11/) | 87 Python · 47 unit · 52 browser |
| **Week 12** | ML filename moderation, Trash bin, Gamification & public profiles, Scheduled backups, Chatbot | [Week 12 Status](docs/WEEK12_TEAM_STATUS.md) · [Week 12 Reports](docs/week12/) | 121 Python · 52 unit · 54 browser |
| **Week 13** | Course-aware ML title validation, AI read-only DB tools, Inception + Gemini, 2FA QR | [Week 13 Status](docs/WEEK13_TEAM_STATUS.md) · [Week 13 Reports](docs/week13/) | 132 Python · 52 unit · 54+ browser |
| **Week 14** | Bounded PDF body content validation (`AI Material Validator V3`, `shadow`/`enforce`) | [Week 14 Status](docs/WEEK14_TEAM_STATUS.md) · [Week 14 Report](docs/week14/ANUAR_DOCUMENT_VALIDATION.md) | **139 Python · 52 unit · 54+ browser** |

Core technical references: [Architecture](docs/ARCHITECTURE.md) · [API Contract](docs/API_CONTRACT.md) · [Project Status](docs/PROJECT_STATUS.md) · [Team Conventions](docs/TEAM_CONVENTIONS.md).

---

## Optional AI Chatbot & ML Validator Configuration

### AI Study Assistant
Off by default; turns on automatically for signed-in users when an API key is configured in `backend/.env` (or Render Environment):
1. **Inception Labs Mercury (recommended):** get a key at https://platform.inceptionlabs.ai/dashboard/api-keys and set `INCEPTION_API_KEY=...` (optional: `INCEPTION_MODEL=mercury-2`).
2. **Google Gemini (fallback):** get a key at https://aistudio.google.com/apikey and set `GEMINI_API_KEY=...`.

### Material Validation (Week 13 & Week 14 ML)
- **Title validation (V2, Week 13):** Enabled automatically on cloud deployments (`RENDER=true` / `STORAGE_BACKEND=supabase`) and via `MATERIAL_VALIDATOR_V2_ENABLED=true` locally. Rollback: `MATERIAL_VALIDATOR_V2_ENABLED=false`.
- **PDF content validation (V3, Week 14):** Off by default; enable with `MATERIAL_VALIDATOR_V3_ENABLED=true` and `MATERIAL_VALIDATOR_V3_MODE=shadow` (log only) or `enforce` (reject mismatches with `422`). See [docs/week14/ANUAR_DOCUMENT_VALIDATION.md](docs/week14/ANUAR_DOCUMENT_VALIDATION.md).

---

## Local Setup

### macOS or Linux

Requirements: Python 3.12+, Node 22.12+, PostgreSQL 17, and Google Chrome for browser tests.

~~~bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
cp frontend/.env.example frontend/.env
(cd frontend && npm ci)
.venv/bin/python scripts/local_postgres.py start
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m backend.app.db.seed
.venv/bin/python -m backend.app.db.seed --admin   # optional demo admin
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
~~~

In a second terminal run `cd frontend && npm run dev`, then open http://127.0.0.1:5173.

### Windows PowerShell

Requirements: Python 3.12+, Node 22.12+, PostgreSQL 17 binaries (Microsoft Edge is used for browser tests).

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
Copy-Item frontend/.env.example frontend/.env
cd frontend
npm.cmd ci
cd ..

# Start isolated project-local PostgreSQL on 127.0.0.1:55432 (creates study_materials & study_materials_test):
.\.venv\Scripts\python.exe scripts/local_postgres.py start

# Migrate and seed taxonomy:
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m backend.app.db.seed
.\.venv\Scripts\python.exe -m backend.app.db.seed --admin   # optional local demo admin
~~~

Run backend (`.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload`) and frontend (`cd frontend; npm.cmd run dev`), then open http://127.0.0.1:5173 (OpenAPI docs: http://127.0.0.1:8000/docs). Stop the local PostgreSQL instance when finished with `.\.venv\Scripts\python.exe scripts/local_postgres.py stop`.

---

## Verification

Run Python tests before browser tests; both use the separate `_test` database and never touch development data.

~~~powershell
.\.venv\Scripts\python.exe -m compileall -q backend tests scripts
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
# With the development backend running on port 8000:
cd frontend
npm.cmd test
npm.cmd run build
npm.cmd run test:browser
~~~
