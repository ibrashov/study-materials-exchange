# Use-case diagram

![Use-case diagram](diagrams/use-case-diagram.png)

Source: [diagrams/use-case-diagram.svg](diagrams/use-case-diagram.svg)

## Actors

| Actor | Type | Description |
| --- | --- | --- |
| Guest | Person | Anyone who opens the site without signing in. |
| Student | Person | A registered user. A Student can do everything a Guest can. |
| Administrator | Person | A user with the admin role. An Administrator can do everything a Student can. |
| AI service | External system | Gemini or Inception API that answers the study assistant (optional, needs an API key). |
| GitHub Actions | External system | Runs the daily `pg_dump` database backup (`.github/workflows/scheduled-backup.yml`). |

## Use cases

| Actor | Use cases |
| --- | --- |
| Guest | Register an account; browse and search materials; view the leaderboard and public profiles; switch language (EN / RU / KK) |
| Student | Sign in (with a 2FA code); upload a PDF material; download a material; move a material to Trash and restore it; turn on 2FA with a QR code; ask the study assistant |
| Administrator | Block and unblock users; add courses and categories; view reports and the storage check; schedule database backups |
| Included | Every upload includes "Check the PDF and title"; a scheduled backup includes "Back up the database" |

5 actors and 16 use cases.
