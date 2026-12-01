# Week 12 team status — Study Materials Exchange

2026-11-20. Course: Basics of Information Systems. Live deployment: [website](https://study-materials-web.onrender.com/) · [API health](https://study-materials-api-v15q.onrender.com/api/health).

## Summary of Week 12 Progress

Week 12 expanded the cloud-deployed platform with **machine-learning upload moderation**, **user-facing lifecycle & engagement features (Trash Bin, Gamification, Public Student Profiles)**, **automated backup scheduling**, and an **optional AI Study Assistant**. Database schema progressed cleanly through migrations `0005_trash_gamification` and `0006_xp_event_material`.

| Student / ID | Week 12 Area | Delivered on `main` | Key Commits / PRs | Report |
| --- | --- | --- | --- | --- |
| **Ibrashov Anuar** 24B031812 | ML filename moderation, Trash bin, Scheduled backups, Render integration | Multilingual character-level ML profanity/obfuscation detector (`310.45 KB`, Challenge F1 `98.82%`, FPR `0%`); soft-delete Trash bin (`0005`); in-app backup scheduler + GitHub Actions daily cron; live Render verification | `de64821`, `e56cf12`, `ebee99d`, `8c3ee83` | [week12/ANUAR_ML_MODERATION.md](week12/ANUAR_ML_MODERATION.md) |
| **Anuarbek Alibek** 24B031648 | Gamification integrity & public student profiles | Anti-XP-farming ledger (`0006`), retroactive XP backfill, UTC+5 local study-day streaks, 5 ranks & 7 badges, 12-week activity heatmap, public student profile pages (`#profile/<id>`) with privacy controls | `c1e7bb6`, PR #6 (`29de7b5`) | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Abylay Daryn** 24B031598 | AI Study Assistant foundation | Authenticated `/api/chat` + `/api/chat/status` endpoints, rate-limited `20 req/min`, floating `ChatWidget.jsx` with EN/RU/ҚАЗ localization | `a410c38`, PR #5 (`8bb70f5`) | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Kozhakhmetov Talgat** 24B031852 | Gemini chatbot backend & resilience | Google Gemini integration with automatic retry/backoff (`429/500/503`), lightweight fallback model, minimal-thinking latency tuning | `2dc2f02` | [week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md](week12/GAMIFICATION_TRASH_BACKUPS_REPORT.md) |
| **Ainakul Arnur** 24B031609 | Backup & 2FA compatibility across migrations | Preserved verified backup/restore checksums and 2FA security flows across migrations `0005`–`0006` (followed by QR provisioning in Week 13) | `tests/test_backup.py`, `tests/test_week11.py` | [week11/ARNUR_2FA_BACKUP.md](week11/ARNUR_2FA_BACKUP.md) |

## Executed Verification Evidence

- **Backend & PostgreSQL test suite:** **121 / 121 passed** (up from 87 in Week 11), including 12 ML moderation unit/integration tests, 14 anti-farming & profile privacy tests, migration `0006` backfill/downgrade tests, Trash & Scheduled Backup tests, and mocked chat endpoint tests.
- **Frontend unit tests & build:** **52 / 52 passed** (including `gamification-format.test.js` and strict EN/RU/ҚАЗ key parity), `vite build` clean.
- **Production Render verification:** Verified live on `https://study-materials-api-v15q.onrender.com/api` (`GET /api/health` → `200`, obfuscated profanity uploads rejected with `422` before storage/DB writes, valid PDF uploads accepted with `201`, leaderboard & public profiles live).
