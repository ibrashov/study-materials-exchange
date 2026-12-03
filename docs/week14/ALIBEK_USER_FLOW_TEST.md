# Week 14 — full user flow test and frontend fixes (Anuarbek Alibek)

2026-12-03 · Anuarbek Alibek · 24B031648 · AI-assisted: the test script and the fixes were prepared with an AI coding assistant and checked as described below.

## What was tested

One end-to-end run in a real browser (Google Chrome, Playwright) against a local copy of `main`: PostgreSQL 17, FastAPI and the Vite frontend, with rate limiting switched on as in production. Three accounts were used: two students (A and B) and a local demo admin. The live Render site was only viewed as a guest, so real users' data and XP were not changed.

| # | Step | Result |
| --- | --- | --- |
| 1 | Guest opens the site; the Upload page asks to sign in | Pass |
| 2 | Registration rejects an empty form, mismatched passwords and a password shorter than 12 characters | Pass |
| 3–4 | Student A registers; the same email cannot register twice | Pass |
| 5–6 | A wrong password gives "Email or password is incorrect."; A signs in | Pass |
| 7 | Page reload | Pass — the student is signed out (see finding 4) |
| 8 | A text file named `.pdf` is rejected: "Choose a nonempty PDF of at most 50 MB." | Pass |
| 9 | A uploads two PDFs; XP = 100 | Pass |
| 10–11 | Search by title, filter by category, search with no matches | Pass |
| 12 | A downloads own file: real PDF, no XP | Pass |
| 13 | Student B sees A's file without a Delete button | Pass |
| 14 | B downloads A's file twice: +5 XP once, A gets +10 once | Pass |
| 15–16 | Leaderboard and public profile; a guest does not see which files B downloaded | Pass |
| 17–18 | Trash: cancel keeps the file; Trash −50 XP, Restore +50 XP, permanent delete | Pass |
| 19–20 | 2FA with QR: a wrong code is refused, the right code turns it on (+25 XP); next sign-in asks for the code | Pass |
| 21 | Student B is denied the admin page | Pass |
| 22–23 | Admin overview, reports, storage check; blocking B stops B's sign-in, unblocking restores it | Pass |
| 24 | A course added by the admin appears in the student upload form | Pass — checked again by hand; the script first read the list before it had loaded |
| 25 | The admin cannot block their own account | Pass |
| 26 | Signed-in pages in Russian and Kazakh, Kazakh dates, categories, footer | Pass after the fixes below |
| 27 | Phone width 390 px: no sideways scrolling on 7 signed-in pages | Pass |
| 28 | Keyboard: "Skip to content" is the first Tab stop and moves focus to the page content | Pass |
| 29 | Without an API key the study assistant stays hidden | Pass |
| 30 | Repeated wrong sign-ins get "Too many attempts. Wait a minute and try again." | Pass |

The team browser suite also passed after the fixes: 54 passed, 2 skipped (`npm run test:browser`). Frontend unit tests: 55 passed, including 3 new ones.

## Found and fixed

1. **Kazakh dates in Chrome looked like "2026 M12 3".** Chrome has no Kazakh month names. Kazakh dates are now built from our own month table in the standard Kazakh form, for example "2026 ж. 3 жел.". A unit test compares the table with the official Kazakh month names in Node.
2. **The footer said "Week 11" on every page.** The week number was removed in all three languages, so it cannot go out of date.
3. **Category names stayed in English in Russian and Kazakh.** The three built-in categories (Lecture Notes, Presentations, Assignments) are now shown in the chosen language on the home page, materials list, search filter, upload form, Trash and profiles. A category an administrator adds later is shown as it was typed. Course names are official course titles and stay as they are.
4. **The upload form listed courses by name only**, so two courses with the same name looked identical. The upload form now shows the course code too, like the search filter: "Database Systems (DB101)".

## Found, not fixed yet

1. **A page reload signs the student out.** The token is kept only in memory. This is safer, but users must sign in again after every refresh.
2. **The filename moderation rejects some harmless names.** `fake.pdf` and titles with a random ending such as "Normalization notes k3x9a" are rejected as inappropriate names.
3. **Request limits are counted per IP address.** `TRUST_PROXY_HEADERS` is not set in `render.yaml`. If it is also not set in the Render dashboard, every user may be counted as the same proxy address. This needs to be checked in the Render settings; it was not tested on the live site, because that would block sign-ins.
4. **`/favicon.ico` returns 404.** Cosmetic only.
