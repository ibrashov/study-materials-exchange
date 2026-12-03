# Aim and objectives

## Problem and users

Students of our university need lecture notes, slides and assignments for their courses, but these files are shared in many different chats, groups and websites. Students lose time searching and cannot easily tell which file belongs to which course or whether it is a real, safe document.

- **Students** share and look for materials.
- **Administrators** keep the library clean and safe.

## Aim

To build a free web platform where students can upload, find and download study materials for their courses in one place, in English, Russian or Kazakh.

## Objectives

Each objective can be checked in the running system or with the tests in this repository.

| # | Objective | How it is checked | Result |
| --- | --- | --- | --- |
| 1 | A student can register, sign in (with an optional 2FA code) and upload a PDF of up to 50 MB with a title, course and category. | `tests/test_week10.py`, `tests/test_week11.py`, browser tests | Works |
| 2 | Search by title, course or category returns results in under 3 seconds (NFR-01). | `scripts/benchmark_indexes.py` on 300,000 rows ([report](week11/DARYN_INDEXES.md)) | p95 34.8 ms |
| 3 | Every page of the interface is available in English, Russian and Kazakh. | `frontend/tests/locales.test.js` checks that all three dictionaries have the same keys | Works |
| 4 | An administrator can block users, add courses and categories, see reports and check that stored files match the database. | `tests/test_admin_features.py`, Admin page | Works |
| 5 | The system runs online (Render + Supabase) and is covered by automated tests. | 144 backend, 57 frontend unit and 54 browser tests pass (4 December 2026) | Works |

Related: [competitors and SWOT](COMPETITORS_AND_SWOT.md), [use-case diagram](USE_CASE_DIAGRAM.md), [ER diagram](ER_DIAGRAM.md).
