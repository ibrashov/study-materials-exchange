# Competitor analysis and SWOT

## Competitors

| Competitor | What they do well | Weak points | How we are different |
| --- | --- | --- | --- |
| Studocu | A very large library of notes and exam papers from many universities, with search by university and course. | Full access to many documents needs a paid Premium plan. Materials for our own university courses are rare. | Free for every student and built around our own course codes and categories. Uploads are checked before they are saved. |
| Course Hero | A large library of study documents and a question-and-answer service with tutors. | Paid membership, or you must upload your own files to unlock others. Content is mostly for US courses and in English. | Free, made for local courses and available in English, Russian and Kazakh. |
| Telegram group chats and shared Google Drive folders | Free, everyone already uses them, and sharing a file takes seconds. | Files get lost in the chat history. There is no search by course or category, no checks of what people post and no moderation. | One searchable library by course and category, file checks, an admin panel, download counts, and XP and a leaderboard that motivate students to share. |

## SWOT

| Strengths | Weaknesses |
| --- | --- |
| Free and built for our own courses (course code and category). | Free Render plan: the server sleeps and needs about a minute to wake up; only 512 MB of memory. |
| Fast search: trigram and composite indexes, p95 under 35 ms on 300,000 rows. | A page reload signs the user out (the token is kept only in memory). |
| Three interface languages: English, Russian, Kazakh. | The ML check sometimes rejects harmless file names; the PDF content check (V3) is off in production. |
| Security: Argon2id passwords, 2FA with a QR code, request limits, roles checked on the server. | Only PDF files are accepted; there is no virus scan. |
| Upload checks: real PDF only, ML check of the title and file name. | No recovery codes for 2FA. |
| XP, badges and a leaderboard motivate sharing. | |

| Opportunities | Threats |
| --- | --- |
| Add all faculties and courses, and later other universities. | Copyright: students may upload books or files they are not allowed to share. |
| Sign-in with the university account and links from the university LMS. | Students may keep using Telegram chats out of habit. |
| An installable mobile version and notifications about new materials for a course. | Spam or unsuitable files if moderation misses them. |
| The AI assistant could summarise a material or answer questions about a course. | Limits of free hosting and outages of the AI service (Gemini answered with HTTP 503 during tests). |
