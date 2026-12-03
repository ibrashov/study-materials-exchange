# Week 12 Platform Features — Gamification, Public Profiles, Trash Bin & Scheduled Backups

Updated: 2026-11-26 · Migrations: `0005_trash_gamification`, `0006_xp_event_material`

---

## 1. Anti-Farming Gamification & Public Student Profiles (Anuarbek Alibek)

**Routes:** `GET /api/gamification/me`, `GET /api/gamification/leaderboard`, `GET /api/gamification/badges`, `GET /api/gamification/users/{user_id}`  
**Frontend:** `frontend/src/features/gamification/GamificationPage.jsx`, `ProfilePage.jsx`, `format.js`

### XP Rules & Abuse Prevention (`0006_xp_event_material`)
- **Upload material (`+50 XP`):** Credited when a valid PDF passes moderation and is saved. Moving a material to Trash or deleting it records an `upload_revoked` (`-50 XP`) event so `upload → delete → re-upload` cannot farm points; restoring from Trash restores the XP.
- **Download material (`+5 XP` to downloader, `+10 XP` to uploader):** Awarded **at most once per `(student, material)` pair**. Downloading one's own material or downloading as an administrator awards `0 XP`.
- **Enable 2FA (`+25 XP`):** Awarded once per account (`once_ever=True`).
- **AI Study Session (`+5 XP`):** Awarded at most once per local study day (`GAMIFICATION_UTC_OFFSET_HOURS=5`, Kazakhstan UTC+5).
- **Concurrency & Backfill:** User rows are locked during XP updates and badges use `ON CONFLICT DO NOTHING`. Migration `0006` retroactively credited pre-existing uploads and 2FA setups and recomputed `xp_points` from `xp_events`.

### Ranks, Badges & Privacy-Safe Profiles
- **5 Ranks:** `Novice` (0) → `Contributor` (50) → `Scholar` (150) → `Mentor` (350) → `Academic Legend` (700).
- **7 Automatic Badges:** `first_upload`, `prolific_author` (5+ uploads), `popular_notes` (10+ downloads received), `curious_learner` (3+ distinct downloads), `security_champion` (2FA enabled), `streak_starter` (3-day streak), `rising_star` (150+ XP).
- **Public Student Profiles (`#profile/<id>`):** Displays rank, XP breakdown by source, earned badges, a **12-week daily activity heatmap**, uploaded materials, and recent timeline in EN / RU / ҚАЗ. Privacy boundary enforced on the server: other users never see a student's `security_champion` 2FA status, emails, or which materials the student downloaded; only the profile owner (`is_self=true`) sees private items.

---

## 2. Soft-Delete Trash Bin (`Корзина` / `Себет`) — Ainakul Arnur

**Routes:** `POST /api/materials/{id}/trash`, `GET /api/materials/trash`, `POST /api/materials/{id}/restore`, `DELETE /api/materials/trash`, `DELETE /api/materials/{id}`  
**Frontend:** `frontend/src/features/materials/TrashPage.jsx`

- **Soft Delete:** Deleting a material from the library sets `deleted_at` and `deleted_by_id` instead of immediately destroying the record and stored PDF.
- **Isolation:** Trashed materials are excluded from `GET /api/materials`, `GET /api/materials/{id}/download`, AI search tools, and active admin course/download counts, while `reconcile.scan()` still recognizes their stored files so they are never misreported as orphans.
- **Recovery & Permanent Cleanup:** Students see and restore/delete only their own trashed materials; administrators can inspect and manage all trashed items or empty the trash permanently.

---

## 3. Scheduled Backups — Ainakul Arnur

**Routes:** `GET /api/admin/backups`, `PATCH /api/admin/backups/schedule`, `POST /api/admin/backups/run`  
**Backend & CI:** `backend/app/services/backup_scheduler.py`, `app_settings` table, `.github/workflows/scheduled-backup.yml`  
**Frontend:** `frontend/src/features/admin/BackupSchedulePanel.jsx`

- **In-App Async Scheduler:** Runs inside FastAPI `lifespan`, persists schedule configuration (`enabled`, `interval_hours`, `hour_utc`, `keep`) in PostgreSQL (`app_settings`), verifies SHA-256 manifest checksums on every snapshot, and exposes one-click manual backup creation and status monitoring in the Admin panel.
- **Cloud Cron Workflow:** `.github/workflows/scheduled-backup.yml` provides automated daily `02:00 UTC` `pg_dump` backups with SHA-256 checksums for cloud PostgreSQL deployments where local file snapshots are disabled.

---

## 4. Optional AI Study Assistant

**Routes:** `GET /api/chat/status`, `POST /api/chat`  
**Frontend:** `frontend/src/features/chat/ChatWidget.jsx`

- Floating study assistant widget visible to signed-in users whenever an AI API key is configured on the server; hidden automatically when unconfigured.
- Protected by authentication, `20 requests/min` per-IP rate limiting, bounded conversation history (20 messages, max 2,000 chars each), and strict upstream error redaction so API keys are never exposed.
