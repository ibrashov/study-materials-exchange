# Project Progression & Weekly Roadmap (Weeks 9–14)

**Project:** Study Materials Exchange  
**Course:** Basics of Information Systems  
**Live Website:** https://study-materials-web.onrender.com/  
**Live API Health:** https://study-materials-api-v15q.onrender.com/api/health

This document provides a single chronological view of how **Study Materials Exchange** evolved week by week from an initial database schema into a deployed, multilingual (EN / RU / ҚАЗ), ML-moderated full-stack platform.

---

## Visual Evolution (Week 9 → Week 14)

~~~mermaid
flowchart LR
    W9["Week 9 (Oct 30)<br/>SQLite Schema, ERD<br/>& 7 DB Tests"] --> W10["Week 10 (Nov 5–6)<br/>FastAPI + React + PostgreSQL<br/>Auth, PDF Upload, Admin, Backups"]
    W10 --> W11["Week 11 (Nov 12–13)<br/>Render + Supabase Cloud<br/>Rate Limits, 2FA, Indexes, KZ UI"]
    W11 --> W12["Week 12 (Nov 19–20)<br/>ML Profanity Moderation<br/>Trash Bin, Gamification, Profiles, Chat"]
    W12 --> W13["Week 13 (Nov 26–27)<br/>Semantic Course-Title ML<br/>AI DB Tools, Dual LLM & 2FA QR"]
    W13 --> W14["Week 14 (Dec 3)<br/>PDF Content ML (V3)<br/>Bounded Extractor & Relevance"]
~~~

---

## Quantitative Progress by Week

| Stage | Dates | DB Migrations | Backend Tests | Frontend Unit Tests | Browser / UX Tests | Languages | Key Milestone |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Week 9** | 2026-10-30 | SQLite schema | 7 | — | — | EN | Relational schema, ERD, sample SQL queries |
| **Week 10** | 2026-11-05 – 11-06 | `0001`–`0002` | 75 | 44 | 32 | EN, RU | Connected FastAPI + React + PostgreSQL prototype, Admin, verified backups |
| **Week 11** | 2026-11-12 – 11-13 | `0001`–`0004` | 87 | 47 | 52 | EN, RU, ҚАЗ | Live cloud deployment (Render + Supabase), 429 rate limits, TOTP 2FA, trigram indexes |
| **Week 12** | 2026-11-19 – 11-20 | `0001`–`0006` | 121 | 52 | 54 | EN, RU, ҚАЗ | ML filename moderation (F1 98.82%), Trash bin, Gamification & public profiles, Scheduled backups, AI chatbot |
| **Week 13** | 2026-11-26 – 11-27 | `0001`–`0006` | 132 | 52 | 54+ | EN, RU, ҚАЗ | Course-aware ML title validation (`title_validator_v2`), read-only AI DB tools, Inception Mercury + Gemini, 2FA QR |
| **Week 14** | 2026-12-03 | `0001`–`0006` | **139** | **52** | **54+** | EN, RU, ҚАЗ | Bounded PDF body content ML validation (`AI Material Validator V3`, `shadow`/`enforce`) |

---

## Step-by-Step Weekly Breakdown & Reports

### Week 9 — Database Foundation (Task 9)
- **Delivered:** Functional requirements, normalized relational design (`users`, `categories`, `courses`, `materials`), entity-relationship diagram, sample dataset, and automated SQLite integrity checks.
- **Reports:**
  - [Task 9 Database Check](TASK09_PROGRESS.md)
  - [Entity-Relationship Diagram](../database/ERD.md)
  - [System Requirements](requirements.md)

### Week 10 — Connected Full-Stack PostgreSQL Prototype
- **Delivered:** Migration from SQLite prototype to real PostgreSQL 17 with Alembic (`0001_week10`, `0002_admin_reports`), Argon2id password hashing + HS256 JWT authentication, strict PDF validation and atomic upload/rollback, full-text/filter search, authenticated downloads, Admin dashboard (users, blocking, taxonomy, reports, storage reconciliation), verified `pg_dump` backups + restore drills, and EN/RU interface.
- **Summary Report:** [WEEK10_TEAM_STATUS.md](WEEK10_TEAM_STATUS.md) · [Executed Test Report](week10/TEST_REPORT.md) · [7-Minute Demo Guide](WEEK10_DEMO_GUIDE.md)
- **Individual Reports:**
  - [Kozhakhmetov Talgat — PostgreSQL, Migrations & Auth](week10/TALGAT_BACKEND.md)
  - [Ibrashov Anuar — Integration, API Contracts & Coordination](week10/ANUAR_INTEGRATION.md)
  - [Ainakul Arnur — Admin Panel, Roles & Negative Testing](week10/ARNUR_ADMIN_TESTING.md)
  - [Abylay Daryn — PDF Storage, Search & DB Integrity](week10/DARYN_FILES_DATABASE.md)
  - [Anuarbek Alibek — Frontend Forms, States & EN/RU Localization](week10/ALIBEK_FRONTEND.md)

### Week 11 — Cloud Deployment, Security Hardening, Search Speed & Kazakh UI
- **Delivered:** Shared production deployment on **Render** (Web Service + Static Site) backed by **Supabase PostgreSQL & Storage**, sliding-window per-IP request rate limiting (`429` + `Retry-After`), encrypted TOTP Two-Factor Authentication (`0004_two_factor`), PostgreSQL `pg_trgm` + composite B-tree search indexes (`0003_search_indexes`, 300k-row p95 improved `63.8 ms → 33.2 ms`), "library card" UI redesign, full Kazakh (`ҚАЗ`) translation, and 20 automated Playwright UX/UI tests.
- **Summary Report:** [WEEK11_TEAM_STATUS.md](WEEK11_TEAM_STATUS.md) · [Executed Test Report](week11/TEST_REPORT_WEEK11.md)
- **Individual Reports:**
  - [Ibrashov Anuar — Render & Supabase Cloud Deployment](WEEK11_ANUAR_SERVER.md) · [Deployment Guide](DEPLOYMENT.md)
  - [Kozhakhmetov Talgat — Per-IP Request Rate Limiting](week11/TALGAT_REQUEST_LIMIT.md)
  - [Ainakul Arnur — TOTP Two-Factor Authentication & Backups](week11/ARNUR_2FA_BACKUP.md)
  - [Abylay Daryn — Trigram/Composite Indexes & 300k Benchmark](week11/DARYN_INDEXES.md)
  - [Anuarbek Alibek — UI Redesign, Kazakh Locale & 20 UX/UI Tests](week11/ALIBEK_UX_UI_REPORT.md)

### Week 12 — ML Filename Moderation, Gamification, Trash Bin, Scheduled Backups & Chatbot
- **Delivered:**
  - Multilingual character-level ML profanity & obfuscation detector (`ml_moderation/`, 310 KB `hybrid_char_tfidf_logreg` artifact, Challenge F1 `98.82%`, FPR `0.00%`, `+5.12 MB` RSS on Render).
  - Soft-delete **Trash Bin** (`0005_trash_gamification`) with restore and permanent empty actions.
  - Anti-farming **Gamification & Public Student Profiles** (`0006_xp_event_material`): XP ledger, retroactive backfill, 5 ranks, 7 badges, UTC+5 streaks, 12-week activity heatmap, and `#profile/<id>`.
  - Built-in **Scheduled Backups** (`backup_scheduler.py` + Admin UI + `.github/workflows/scheduled-backup.yml`).
  - Optional floating **AI Study Assistant Chatbot** (`ChatWidget.jsx`, EN/RU/ҚАЗ).
- **Summary Report:** [WEEK12_TEAM_STATUS.md](WEEK12_TEAM_STATUS.md)
- **Detailed Reports:**
  - [Ibrashov Anuar — ML Filename & Title Moderation Report](week12/ANUAR_ML_MODERATION.md) · [Progress Checklist](week12/PROGRESS_CHECKLIST.md)
  - [Gamification, Public Profiles, Trash Bin & Scheduled Backups](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md)

### Week 13 — Course-Aware Semantic ML Validation, AI Database Tools & 2FA QR
- **Delivered:**
  - **Stage 2 Upload ML Validator (`title_validator_v2.npz`, 32.6 KB NumPy):** verifies title meaningfulness and semantic relevance to the selected course (`PROG101`, `DB101`, `BIS101`) across EN/RU/ҚАЗ (`99.4%` test accuracy, `F1 = 98.9%`), benchmarked against INT8 ONNX `MiniLM-L12-v2` and `multilingual-e5-small` + distilled static student (`v2_2`), deployed live on Render with localized upload feedback.
  - **Read-Only AI Database Tools (`chat_tools.py`) & Dual AI Provider:** safe catalogue tools (`search_materials`, `list_courses`, `list_categories`, `get_platform_overview`) working with both **Inception Labs Mercury** (`INCEPTION_API_KEY`) and **Google Gemini** (`GEMINI_API_KEY`).
  - **2FA QR Code Setup:** instant authenticator onboarding via scannable QR code on the Security page.
- **Summary Report:** [WEEK13_TEAM_STATUS.md](WEEK13_TEAM_STATUS.md)
- **Detailed Reports:**
  - [Ibrashov Anuar — AI Material Validator V2 & Distillation Experiments](week13/ANUAR_SEMANTIC_VALIDATOR.md)
  - [AI Database Tools, Dual LLM Provider & 2FA QR Provisioning](week13/AI_ASSISTANT_AND_2FA_QR.md)

### Week 14 — PDF Content ML Validation (`AI Material Validator V3`)
- **Delivered (Ibrashov Anuar):**
  - Isolated subprocess `pypdf` page sampler (up to 8 pages, 20k chars, 3s timeout, concurrency semaphore, Linux 128 MiB limit).
  - Pure-Python TF-IDF Logistic Regression (`204.3 KB` `model.json`) checking PDF body relevance to the selected course and material title (`COURSE_MISMATCH`, `TITLE_MISMATCH`, `NON_ACADEMIC_CONTENT`), wired into `save_pdf(..., before_store=...)` before storage, DB, or XP writes (`off` / `shadow` / `enforce`).
- **Summary Report:** [WEEK14_TEAM_STATUS.md](WEEK14_TEAM_STATUS.md)
- **Detailed Report:** [Ibrashov Anuar — AI Material Validator V3 (PDF Content Analysis)](week14/ANUAR_DOCUMENT_VALIDATION.md)

---

## Core Technical Reference
- [Current Project Status](PROJECT_STATUS.md)
- [System Architecture](ARCHITECTURE.md)
- [Shared API Contract](API_CONTRACT.md)
- [Backup & Restore Guide](BACKUP_RESTORE.md)
- [Team Conventions](TEAM_CONVENTIONS.md)
