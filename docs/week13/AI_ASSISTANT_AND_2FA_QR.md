# Week 13 — AI Database Tools, Dual LLM Provider & 2FA QR Provisioning

Updated: 2026-11-27

---

## 1. Read-Only Database Tools for the Study Assistant (`chat_tools.py`)

**Files:** `backend/app/services/chat_tools.py`, `backend/app/services/chatbot.py`, `backend/app/core/config.py`

Previously, the AI Study Assistant could explain general concepts but could not see what courses, categories, or study materials actually existed on the platform. Week 13 adds four read-only SQLAlchemy tools (`CHATBOT_TOOLS_ENABLED=true`, up to `MAX_TOOL_ROUNDS = 4` tool-calling turns per request):

| Tool | Purpose | Returned Fields |
| --- | --- | --- |
| `get_platform_overview` | Aggregate platform counts | Active `materials`, `courses`, `categories`, `students_registered`, `total_downloads` |
| `list_categories` | Available material categories | `name`, `description`, active `materials` count |
| `list_courses` | Available university courses | `code`, `name`, `description`, active `materials` count |
| `search_materials` | Search active (non-trashed) materials by title keyword, `course_code`, or `category_name` | `id`, `title`, `uploaded_at`, `downloads`, `course_code`, `course_name`, `category` (clamped `1..20`) |

### Security & Privacy Guarantees
- **Public-only projection:** Queries explicitly select only public catalogue columns. User `email`, `password_hash`, `totp_secret`, and internal storage `file_path` are never selected, so the LLM cannot leak them even under prompt injection.
- **Trash isolation & wildcard escaping:** Every material query enforces `Material.deleted_at.is_(None)` and escapes `%` / `_` wildcards in `ILIKE` patterns.
- **Read-only resilience:** Any unexpected database error rolls back the session and returns a generic error object without exposing SQL details.

---

## 2. Dual AI Provider Support (Inception Labs Mercury & Google Gemini)

**Files:** `backend/app/services/chatbot.py`, `backend/app/core/config.py`, `tests/test_chat.py`

To support flexible deployment keys without changing the frontend contract (`GET /api/chat/status`, `POST /api/chat`), `chatbot.py` supports two upstream providers out of the box:

1. **Inception Labs Mercury (`INCEPTION_API_KEY`):** Calls `https://api.inceptionlabs.ai/v1/chat/completions` (`mercury-2` by default, configurable via `INCEPTION_MODEL`) using OpenAI-compatible `tools` / `tool_calls` schema conversion and automatic retry on transient `429/500/503` responses.
2. **Google Gemini (`GEMINI_API_KEY`):** Calls `generateContent` (`gemini-3.6-flash` with automatic fallback to `gemini-3.1-flash-lite` and minimal thinking budget) using Gemini `functionDeclarations` / `functionResponse`.

If neither key is set, `GET /api/chat/status` returns `{"enabled": false}` and the frontend hides `ChatWidget`. Upstream error bodies and API keys are never echoed to clients (`tests/test_chat.py`: 8/8 unit tests passed).

---

## 3. QR Code Two-Factor Authentication Setup

**Files:** `frontend/src/features/auth/SecurityPage.jsx`, `frontend/src/locales/messages.js`, `frontend/src/locales/kk.js`

- During `POST /api/auth/2fa/setup`, the backend returns a standard `otpauth://totp/...` provisioning URI alongside the Base32 secret.
- `SecurityPage.jsx` renders the URI locally in the browser into a crisp SVG/DataURL QR image (`qrcode` package) so users can scan it immediately with Google Authenticator, Authy, or 1Password, while keeping the copyable text secret key for desktop password managers.
- Localized alt text and instructions are provided in English, Russian, and Kazakh.
