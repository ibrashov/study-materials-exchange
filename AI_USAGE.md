# AI usage

Team 15, Study Materials Exchange. This file lists the AI tools the team used and how we checked their output. It matches section 7 of the End-term group report; each member's individual report gives the details for their own part.

| AI tool | Used for | What we checked or changed |
| --- | --- | --- |
| Codex (OpenAI) | First drafts of the Week 10 backend (database, migrations, sign-in, file storage), admin routes, 2FA, Trash, backups, and ML scripts. | The role is re-read from the database on every request, and an admin cannot block their own account. The 2FA secret is encrypted, and turning 2FA off needs the password and a code. Only the uploader or an admin can move a file to Trash. Each part was checked with tests (for example 27 admin negative tests, 4 TOTP, 3 Trash and 14 backup tests) and in the browser. |
| Claude (Anthropic) | Chat assistant and its read-only database tools, search indexes, request limits, Gemini retries and fallback, frontend pages, translations, redesign, gamification fix, the 30-step user flow test, and drafts of reports. | The tools run only SELECT and never return emails, password hashes or secrets; results are capped at 20 and tool rounds at 4. We re-ran the 300,000-row search benchmark, the limiter tests (11) and the Gemini retry tests (5). The 30-step browser test found problems with Kazakh dates, category names and the footer, and we fixed them. API keys stay in local `.env` files, not in Git. Every report claim was checked against GitHub. |
| Antigravity / Gemini (Google) | Project skeleton and API contracts, Render + Supabase deployment, ML moderation and title validation (V1, V2), PDF content check (V3). | We kept the small 32.6 KB model as the cloud default, because INT8 transformer models needed about 537 MiB (over the 512 MB free limit). We fixed Russian and Kazakh word endings, kept V3 off in production, and checked `/api/health` and cloud upload and download on the live site. |
| ChatGPT (OpenAI) | Structure and wording of report text. | Every commit, file path, number and test count was compared with GitHub and with local test runs; claims we could not prove were removed. |

## Rules we followed

- No API keys, passwords or other secrets in prompts that were saved to the repository, and none in Git.
- AI output was reviewed and tested before it was merged; tests run against a separate test database.
- Numbers in reports (test counts, benchmark times, model accuracy) come from our own runs, not from the AI.
