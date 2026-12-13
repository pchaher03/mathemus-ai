# Mathemus AI frontend

The web interface for Mathemus AI, the Socratic math tutor. A single chat page built with
React 19, Vite and Tailwind CSS 4. Math in messages is rendered with KaTeX.

## Running it

```bash
npm install
npm run dev        # http://localhost:5173
```

The app talks to the FastAPI backend at `http://127.0.0.1:8000` by default.
To point it somewhere else, create `.env.local` with:

```
VITE_API_URL=http://your-backend:8000
```

Other scripts: `npm run build` (production build into `dist/`), `npm run preview`
(serve that build), `npm run lint` (oxlint).

## How the code is organized

```
src/
├── main.jsx                 Entry point: mounts <App /> and loads global CSS
├── App.jsx                  Page layout: header, conversation, input
├── api/
│   └── mathemusApi.js        One function per backend endpoint (/health, /chat, /feedback)
├── hooks/
│   ├── useChat.js           Conversation state: messages, sending, rating replies
│   └── useBackendHealth.js  Checks /health on load (and on click) and reports "ready", "offline", etc.
├── components/
│   ├── Header.jsx           Logo, status indicator, "New session" button
│   ├── StatusIndicator.jsx  Coloured dot + label for backend/model status
│   ├── EmptyState.jsx       Welcome text and example prompts before the first message
│   ├── MessageList.jsx      Renders the conversation and auto-scrolls to the newest turn
│   ├── Message.jsx          One student or tutor turn
│   ├── FeedbackControls.jsx Helpful / Not helpful buttons under tutor replies
│   ├── ThinkingIndicator.jsx Dots shown while waiting for a reply
│   ├── Composer.jsx         Auto-growing message box (Enter sends, Shift+Enter = new line)
│   ├── MathText.jsx         Splits text into plain text and KaTeX-rendered math
│   └── Icons.jsx            Small inline SVG icons
└── styles/
    └── index.css            Tailwind import and design tokens (colours, fonts)
```

**Where state lives.** Components only display things and report clicks. All data
logic is in the two hooks, and all network calls are in `api/mathemusApi.js`. To change
what the backend receives, start there; to change how something looks, start in
`components/`.

**Changing the look.** Colours and fonts are defined once in `styles/index.css`
under `@theme`. Each `--color-name` becomes Tailwind classes like `text-name` and
`bg-name`, so editing a value there restyles the whole app.
