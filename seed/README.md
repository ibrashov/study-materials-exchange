# Demo data

Everything here is fictional and safe to load into a local or demo database. No real passwords are stored: you choose them when you run the commands.

| What | How to load | Result |
| --- | --- | --- |
| Courses and categories | `.venv/bin/python -m backend.app.db.seed` | 3 categories (Lecture Notes, Presentations, Assignments) and 3 courses (PROG101, DB101, BIS101) |
| Demo administrator | `DEMO_ADMIN_EMAIL=admin@example.com DEMO_ADMIN_PASSWORD='<12+ characters>' .venv/bin/python -m backend.app.db.seed --admin` | One local admin account (the script refuses to promote an existing student) |
| Demo student and materials | Start the backend, then `DEMO_STUDENT_PASSWORD='<12+ characters>' .venv/bin/python seed/load_demo.py` | Student `demo.student@example.com` and the 3 PDFs in [`sample_materials/`](sample_materials/), uploaded through the real API (so the upload checks and XP rules run too) |

The sample PDFs are one-page study notes, one per course. [`sample_materials/manifest.json`](sample_materials/manifest.json) lists their titles, courses and categories.

The Week 9 SQLite prototype data is in [`database/sample_data.sql`](../database/sample_data.sql).
