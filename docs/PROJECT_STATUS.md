# Project status — Study Materials Exchange

Updated: 2026-12-03 · Current schema: Alembic `0006_xp_event_material` · See chronological evolution in [ROADMAP_PROGRESS.md](ROADMAP_PROGRESS.md).

---

## Feature Readiness Matrix

| Capability | Status | Implementation & Verification |
| --- | --- | --- |
| **Registration, login & RBAC** | Done | Argon2id + HS256 JWT, server-side role/active recheck on every protected route (`routes/auth.py`, `api/dependencies.py`) |
| **Two-factor authentication (TOTP + QR)** | Done | Encrypted TOTP secrets, QR code setup (`SecurityPage.jsx`), `otp_required` / `otp_invalid` flows (`tests/test_week11.py`) |
| **Per-IP request rate limiting** | Done | Sliding-window rules (`login`, `register`, `2fa`, `upload`, `download`, `chat`, `default`) returning `429` + `Retry-After` |
| **PDF upload & atomic storage** | Done | Unencrypted PDF validation (1 B – 50 MB), local filesystem + Supabase Storage, rollback removes stored bytes on DB error |
| **Stage 1 ML filename & title moderation** | Done (Live) | `ml_moderation/` (`310.45 KB` `hybrid_char_tfidf_logreg`), EN/RU/ҚАЗ anti-obfuscation, Challenge F1 `98.82%`, FPR `0%` |
| **Stage 2 ML course-aware title validation** | Done (Live) | `validator_v2.py` (`32.6 KB` NumPy), checks title meaningfulness & course relevance (`PROG101`, `DB101`, `BIS101`, EN/RU/ҚАЗ) |
| **Stage 3 ML PDF content validation (V3)** | Done | `document_validation.py` (`204.3 KB` `model.json`), bounded subprocess `pypdf` sampler + course/title body checks (`off` / `shadow` / `enforce`) |
| **Fast search & filters** | Done | `pg_trgm` GIN + composite B-tree indexes (`0003_search_indexes`), p95 `33.2 ms` at 300,000 rows |
| **Soft-delete Trash Bin** | Done | Move to Trash, restore, permanent delete, empty Trash (`0005_trash_gamification`, `TrashPage.jsx`) |
| **Gamification & public profiles** | Done | Anti-farming XP ledger (`0006_xp_event_material`), 5 ranks, 7 badges, UTC+5 streaks, leaderboard, `#profile/<id>` with 12-week heatmap |
| **AI Study Assistant + DB tools** | Done | Inception Labs Mercury (`INCEPTION_API_KEY`) & Google Gemini (`GEMINI_API_KEY`) + 4 read-only SQLAlchemy tools (`chat_tools.py`) |
| **Admin panel & reports** | Done | Overview, user search/block/promote, taxonomy management, course & download reports, storage check |
| **Verified backups & scheduling** | Done | Atomic `pg_dump` + SHA-256 manifest, restore drills, in-app `backup_scheduler.py` + Admin UI + GitHub Actions daily cron |
| **Multilingual UI (EN / RU / ҚАЗ)** | Done | Full key & dynamic-placeholder parity enforced by automated tests (`frontend/tests/locales.test.js`) |
| **Cloud deployment** | Live | Render (`study-materials-api`, `study-materials-web`) + Supabase PostgreSQL & Storage (`render.yaml`) |

---

## Latest Executed Test Counts

| Suite | Result | Scope |
| --- | --- | --- |
| **Backend & PostgreSQL tests** | **139 passed** | Auth, 2FA, rate limits, admin, storage, backups/drills, migrations up/down (`0001`–`0006`), Trash, Gamification, ML Week 12, Week 13 & Week 14, Chat + DB tools |
| **Frontend unit tests** | **52 passed** | API client contract, material & gamification formatters, 12-week heatmap math, EN/RU/ҚАЗ translation parity |
| **Browser / UX tests (Playwright)** | **54+ passed** | End-to-end workflows, 20 UX/UI & keyboard/mobile checks, public profiles, Week 13 upload validation |
| **Schema & build checks** | **Passed** | `alembic check` (zero drift), `compileall`, `vite build` |

---

## Known Boundaries & Future Scope

- **Out-of-scope features (not claimed):** Password reset via email, email verification, server-side JWT revocation blacklist before 60-minute expiry, recovery codes for lost TOTP authenticator, antivirus binary scanning beyond structural PDF parsing.
- **Render Free tier constraints:** Single worker process (in-memory rate limiter is per process; cold starts after inactivity take ~30–50 seconds; 512 MB RAM budget — satisfied by keeping both production ML artifacts on pure NumPy/joblib under `< 350 KB` total).
