# ER diagram

![ER diagram](diagrams/er-diagram.png)

Source: [diagrams/er-diagram.dot](diagrams/er-diagram.dot), made from [`backend/app/models/entities.py`](../backend/app/models/entities.py) (PostgreSQL 17, Alembic migrations `0001`–`0006`). The first Week 9 ERD with 4 tables is kept in [`database/ERD.md`](../database/ERD.md).

## Entities

| Table | Primary key | Foreign keys | Purpose |
| --- | --- | --- | --- |
| `users` | `user_id` | none | Students and administrators: email (unique), Argon2id password hash, role, 2FA secret (encrypted), XP and streaks |
| `categories` | `category_id` | none | Material types, for example Lecture Notes (name is unique) |
| `courses` | `course_id` | none | University courses (course code is unique) |
| `materials` | `material_id` | `uploader_id` → `users`, `category_id` → `categories`, `course_id` → `courses`, `deleted_by_id` → `users` | Uploaded PDFs: title, stored file name, size (1 B – 50 MB), download count, Trash fields |
| `xp_events` | `event_id` | `user_id` → `users`, `material_id` → `materials` (optional) | Every XP change, so each reward is paid only once |
| `user_badges` | `badge_id` | `user_id` → `users` | Earned badges; (`user_id`, `badge_code`) is unique |
| `app_settings` | `key` | none | Settings such as the backup schedule |

## Relationships

- One user uploads many materials; one user can move many materials to Trash.
- One category and one course each have many materials.
- One user has many XP events and many badges.
- One material can appear in many XP events; when a material is deleted, its events keep the history (`ON DELETE SET NULL`).
