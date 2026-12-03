# Architecture — Study Materials Exchange

Updated: 2026-12-01 · Current schema: Alembic `0001`–`0006` · Earlier Week 10 skeleton preserved in [history/week10-skeleton/ARCHITECTURE.md](history/week10-skeleton/ARCHITECTURE.md).

---

## System Overview

~~~mermaid
flowchart LR
    User["Guest / Student / Admin"] --> Web["React 19 + Vite SPA<br/>(EN / RU / ҚАЗ)"]
    Web -->|"JSON / Multipart + Bearer JWT"| API["FastAPI Service<br/>Rate Limiter + RBAC"]

    API --> Auth["Auth & Security<br/>Argon2id · JWT · TOTP 2FA + QR"]
    API --> Mat["Materials & Trash<br/>Upload · Search · Download · Restore"]
    API --> Gami["Gamification & Profiles<br/>XP Ledger · Ranks · Badges · Heatmap"]
    API --> Chat["AI Study Assistant<br/>Inception Mercury / Gemini"]
    API --> Admin["Admin & Backups<br/>Reports · Reconcile · Scheduler"]

    Mat --> ML1["Stage 1 ML (Week 12)<br/>Profanity & Obfuscation (310 KB)"]
    ML1 --> ML2["Stage 2 ML (Week 13)<br/>Course-Title Validator (32.6 KB)"]
    ML2 --> ML3["Stage 3 ML (Week 14)<br/>PDF Content Validator (204 KB)"]
    ML3 --> Store["Storage Backend<br/>Local FS or Supabase Bucket"]

    Chat --> Tools["Read-Only DB Tools<br/>(chat_tools.py)"]
    Auth --> DB[("PostgreSQL 17<br/>7 Tables · Migrations 0001–0006")]
    Mat --> DB
    Gami --> DB
    Tools --> DB
    Admin --> DB
~~~

---

## Request & Data Flows

### 1. Authentication, 2FA & Authorization
- `POST /api/auth/register` normalizes emails, hashes passwords with **Argon2id**, and relies on PostgreSQL `UNIQUE` constraints for concurrency safety.
- `POST /api/auth/login` verifies credentials in constant-ish time (using a dummy hash for unknown emails), enforces encrypted **TOTP 2FA** (`services/twofactor.py`) when enabled, and issues a 60-minute HS256 JWT kept strictly in React memory.
- Protected dependencies (`api/dependencies.py`) re-query the database user on every request so role changes and account blocks (`is_active=false`) take effect immediately.

### 2. Two-Stage ML Upload & Storage Pipeline
When a student submits `POST /api/materials`:
1. **Reference validation:** Verifies non-empty title and existing `Category` and `Course` rows.
2. **Stage 1 ML (`services/moderation.py`):** Runs `ml_moderation` (`hybrid_char_tfidf_logreg`) on both `title` and `filename` to block explicit and obfuscated profanity across EN/RU/ҚАЗ (`422`).
3. **Stage 2 ML (`services/title_validation.py`):** Runs `validator_v2` against the selected `Course` (`course_code`, `course_name`, `description`) to reject meaningless strings (`MEANINGLESS_TITLE`), context-free titles (`INSUFFICIENT_CONTEXT`), or off-course topics (`IRRELEVANT_TITLE`) with `422`.
4. **PDF validation, Stage 3 ML & atomic write (`services/storage.py`):** Streams bounded chunks (`≤ 50 MB`), parses PDF structure (`pypdf`), rejects encrypted/corrupt files (`415`), optionally runs **Stage 3 ML (`services/document_validation.py`)** via an isolated bounded subprocess before upload (`off` / `shadow` / `enforce`), writes to local storage or private **Supabase Storage**, inserts `Material` + `+50 XP` (`xp_events`), and rolls back + deletes stored bytes on any error.

### 3. Search, Trash Bin & Gamification Ledger
- **Search:** `GET /api/materials` filters `deleted_at IS NULL` and combines `pg_trgm` GIN indexes on titles/courses/categories with composite `(course_id, material_id DESC)` / `(category_id, material_id DESC)` indexes.
- **Trash Bin:** Soft-deleting sets `deleted_at` and revokes upload XP (`-50 XP` `upload_revoked`); restoring clears `deleted_at` and restores XP; emptying permanently removes DB rows and stored PDFs.
- **Gamification:** `xp_events` acts as an append-only audit log with row-level locking on `users` and idempotent `ON CONFLICT DO NOTHING` badge grants in `user_badges`.

### 4. AI Study Assistant & Read-Only Catalogue Tools
- `POST /api/chat` forwards bounded user conversations to **Inception Labs Mercury** (`INCEPTION_API_KEY`) or **Google Gemini** (`GEMINI_API_KEY`).
- `services/chat_tools.py` exposes four read-only queries (`get_platform_overview`, `list_categories`, `list_courses`, `search_materials`) that project only public catalogue columns—never emails, password hashes, TOTP secrets, or internal file paths.

### 5. Database Schema (`0001`–`0006`)
Seven application tables managed by Alembic:
- `users` (credentials, role, `is_active`, encrypted `totp_secret`, `xp_points`, streaks)
- `categories` & `courses` (with `pg_trgm` indexes)
- `materials` (FKs, size/title checks, `download_count`, `deleted_at`, `deleted_by_id`)
- `xp_events` (signed XP ledger linked to `users` and nullable `material_id`)
- `user_badges` (unique `(user_id, badge_code)` achievements)
- `app_settings` (persistent JSON configuration for the in-app backup scheduler)
