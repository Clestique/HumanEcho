# Clestique Web

Vite + React app with pages for Chat, Voice, and Profile.

## Setup

1. Install deps and start dev server:

```bash
npm install
npm run dev
```

2. Backend API URL:

Create `.env` in project root:

```
VITE_API_URL=http://localhost:8000
```

Backend lives in `../ClestiqueServices` (FastAPI). Key endpoints:
- `POST /v1/sessions/`
- `POST /v1/chat/send`

Profile email is used as `userId` for chat (stored in localStorage).
