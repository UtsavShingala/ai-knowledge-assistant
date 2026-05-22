# UI - AI Knowledge Assistant

Minimal Next.js 14 (App Router, TypeScript) chat interface for the AI Knowledge
Assistant backend.

## Features

- Clean chat layout with user / assistant message bubbles
- Expandable citation list under each assistant answer
- Animated typing indicator while the backend is generating
- Auto-resizing textarea, `Enter` to send, `Shift+Enter` for newline
- Auto-scroll to latest message
- Clear-conversation button
- Plain CSS (no Tailwind / no UI kit) - single `globals.css`, system fonts

## Setup

```bash
cd ui
npm install
npm run dev
```

Open <http://localhost:3000>.

The UI calls `POST {NEXT_PUBLIC_API_BASE_URL}/ask`. Default is
`http://localhost:8001`. Override per-environment by creating `ui/.env.local`:

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8001
```

Make sure the FastAPI backend is running and its `CORS_ORIGINS` env var
includes `http://localhost:3000` (this is the default).

## Structure

```
ui/
├── app/
│   ├── components/
│   │   ├── ChatInput.tsx     # textarea + Send button, autoresize, Enter-to-send
│   │   ├── Citations.tsx     # expandable source list (client component)
│   │   └── Message.tsx       # message bubble + optional citations
│   ├── lib/
│   │   └── api.ts            # typed fetch client + types + newId()
│   ├── globals.css           # all styling
│   ├── layout.tsx            # root layout, imports globals.css
│   └── page.tsx              # chat page, state machine
├── next.config.js
├── package.json
└── tsconfig.json
```

## Request / response contract

```
POST {API}/ask
Content-Type: application/json

{ "question": "How do I submit a science based target to SBTi?" }
```

```
200 OK
{
  "answer": "...",
  "citations": [
    { "source": "guide-sbti-submission.md", "title": "...", "type": "guide" }
  ],
  "latency_ms": 482
}
```

Non-2xx responses are surfaced inline in the assistant bubble as
`Error: <detail>` so the user gets immediate feedback if the backend is
unreachable or returns 5xx.
