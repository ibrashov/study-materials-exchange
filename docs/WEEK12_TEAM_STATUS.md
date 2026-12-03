# Week 12 team status — Study Materials Exchange

2026-11-20. Course: Basics of Information Systems. Live deployment: [website](https://study-materials-web.onrender.com/) · [API health](https://study-materials-api-v15q.onrender.com/api/health).

## Summary of Week 12 Progress

Week 12 expanded the cloud-deployed platform with **machine-learning upload moderation**, **user-facing lifecycle & engagement features (Trash Bin, Gamification, Public Student Profiles)**, **automated backup scheduling**, and an **optional AI Study Assistant**. Database schema progressed cleanly through migrations `0005_trash_gamification` and `0006_xp_event_material`.

| Student / ID | Week 12 Area | Delivered on `main` | Key Commits / PRs | Report |
| --- | --- | --- | --- | --- |
| **Ibrashov Anuar** 24B031812 | ML filename moderation & Render integration | Multilingual character-level ML profanity/obfuscation detector (`310.45 KB`, Challenge F1 `98.82%`, FPR `0%`), live Render verification & system integration | `de64821`, `e56cf12`, `a0cb55f` | [week12/ANUAR_ML_MODERATION.md](week12/ANUAR_ML_MODERATION.md) |
| **Anuarbek Alibek** 24B031648 | Gamification integrity & public student profiles | Anti-XP-farming ledger (`0006`), retroactive XP backfill, UTC+5 local study-day streaks, 5 ranks & 7 badges, 12-week activity heatmap, public student profile pages (`#profile/<id>`) with privacy controls | `6d95be3`, PR #6 (`7419e47`) | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Abylay Daryn** 24B031598 | AI Study Assistant foundation | Authenticated `/api/chat` + `/api/chat/status` endpoints, rate-limited `20 req/min`, floating `ChatWidget.jsx` with EN/RU/ҚАЗ localization | `7dbb403`, PR #5 (`c139901`) | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Kozhakhmetov Talgat** 24B031852 | Gemini chatbot backend & resilience | Google Gemini integration with automatic retry/backoff (`429/500/503`), lightweight fallback model, minimal-thinking latency tuning | `1668fe6` | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Ainakul Arnur** 24B031609 | Trash bin & Scheduled backups | Soft-delete Trash bin (`0005`, restore & permanent empty), in-app async backup scheduler (`backup_scheduler.py` + Admin UI) & GitHub Actions daily cron, 2FA/backup verification across migrations | `d505b1b`, `tests/test_backup.py`, `tests/test_new_features.py` | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |

## Executed Verification Evidence

- **Backend & PostgreSQL test suite:** **121 / 121 passed** (up from 87 in Week 11), including 12 ML moderation unit/integration tests, 14 anti-farming & profile privacy tests, migration `0006` backfill/downgrade tests, Trash & Scheduled Backup tests, and mocked chat endpoint tests.
- **Frontend unit tests & build:** **52 / 52 passed** (including `gamification-format.test.js` and strict EN/RU/ҚАЗ key parity), `vite build` clean.
- **Production Render verification:** Verified live on `https://study-materials-api-v15q.onrender.com/api` (`GET /api/health` → `200`, obfuscated profanity uploads rejected with `422` before storage/DB writes, valid PDF uploads accepted with `201`, leaderboard & public profiles live).
