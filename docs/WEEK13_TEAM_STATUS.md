# Week 13 team status — Study Materials Exchange

2026-11-27. Course: Basics of Information Systems. Live deployment: [website](https://study-materials-web.onrender.com/) · [API health](https://study-materials-api-v15q.onrender.com/api/health).

## Summary of Week 13 Progress

Week 13 focused on **semantic content quality**, **database-grounded AI assistance**, and **usable security**:

1. **Stage 2 ML Upload Validation (`AI Material Validator V2`):** Added course-aware title validation after Week 12 profanity moderation so uploaded study materials must be both meaningful and semantically relevant to the selected university course (`PROG101`, `DB101`, `BIS101`) across English, Russian, and Kazakh.
2. **Read-Only Database Tools & Dual AI Provider for Study Assistant:** Equipped the chatbot with four read-only SQLAlchemy catalogue tools (`search_materials`, `list_courses`, `list_categories`, `get_platform_overview`) and dual provider support (**Inception Labs Mercury** via `INCEPTION_API_KEY` and **Google Gemini** via `GEMINI_API_KEY`).
3. **QR Code Two-Factor Onboarding:** Added client-side QR rendering (`qrcode`) on the Security setup screen so students and admins can scan TOTP secrets directly with Google Authenticator / Authy / 1Password.

| Student / ID | Week 13 Area | Delivered on `main` | Key Commits / PRs | Report |
| --- | --- | --- | --- | --- |
| **Ibrashov Anuar** 24B031812 | Course-aware ML title validation, transformer benchmarks, Render activation & dual AI provider | `title_validator_v2.npz` (`32.6 KB` NumPy, `99.4%` relevance accuracy, `F1 = 98.9%`), INT8 ONNX benchmarks (`MiniLM-L12-v2`, `multilingual-e5-small`), distilled static student (`v2_2`), Render auto-activation, EN/RU/ҚАЗ upload error reasons, Inception Mercury restoration | `102b431`, `6be1f1c`, `80c7b44` (PR #7), `735c017`, `1ee53e9` | [week13/ANUAR_SEMANTIC_VALIDATOR.md](week13/ANUAR_SEMANTIC_VALIDATOR.md) |
| **Abylay Daryn** 24B031598 | Read-only database tools for AI Study Assistant | `backend/app/services/chat_tools.py` (`get_platform_overview`, `list_categories`, `list_courses`, `search_materials`) with strict public-only column selection and bounded tool-call loop (`MAX_TOOL_ROUNDS=4`) | `c868acc` | [week13/AI_ASSISTANT_AND_2FA_QR.md](week13/AI_ASSISTANT_AND_2FA_QR.md) |
| **Ainakul Arnur** 24B031609 | Two-factor QR code setup | Scannable `otpauth://` QR code on `SecurityPage.jsx` alongside manual secret copy fallback + EN/RU/ҚАЗ accessibility labels | `2218874`, PR #8 (`82f1e8c`) | [week13/AI_ASSISTANT_AND_2FA_QR.md](week13/AI_ASSISTANT_AND_2FA_QR.md) |
| **Kozhakhmetov Talgat** 24B031852 | Gemini tool-loop integration & rate-limit resilience | Retry/fallback pipeline (`gemini-3.6-flash` → `gemini-3.1-flash-lite`) integrated with function-calling loop | `2dc2f02`, `c868acc` | [week13/AI_ASSISTANT_AND_2FA_QR.md](week13/AI_ASSISTANT_AND_2FA_QR.md) |
| **Anuarbek Alibek** 24B031648 | Multilingual UX consistency & upload feedback | Localized validation messages (`en`, `ru`, `kk`) in `UploadForm.jsx` and `SecurityPage.jsx`, full locale parity verification | `06a2ff8`, `735c017`, `2218874` | [week11/ALIBEK_UX_UI_REPORT.md](week11/ALIBEK_UX_UI_REPORT.md) |

## Executed Verification Evidence

- **Backend & PostgreSQL test suite:** **132 / 132 passed**, `alembic check` clean (`0001`–`0006`).
- **ML Course-Title Benchmark (EN / RU / ҚАЗ):** 100% separation on 99 course–title pairs across `PROG101`, `DB101`, `BIS101`, generic titles (`Lecture 5`, `Lab 3` → `INSUFFICIENT_CONTEXT`), gibberish (`asdfghjkl` → `MEANINGLESS_TITLE`), and off-topic titles (`Cooking pasta recipe` → `IRRELEVANT_TITLE`), with zero DB/storage/XP side effects on rejected uploads.
- **Frontend unit tests & build:** **52 / 52 passed**, `vite build` clean.
