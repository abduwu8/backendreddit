# Reddit Thread Intelligence — Chrome Extension

AI-powered Reddit thread analysis panel. This is the **boilerplate + UI architecture** phase — all AI/backend responses are currently mocked.

## Tech Stack

- TypeScript
- React 18
- Vite 5
- Tailwind CSS 3
- Chrome Extension Manifest V3

## Directory Structure

```
extension/
├── src/
│   ├── components/          # UI panel components
│   ├── content/             # Content script + Reddit DOM scraper
│   ├── background/          # MV3 service worker
│   ├── api/                 # API client (mocked)
│   ├── types/               # Shared TypeScript interfaces
│   ├── utils/               # Constants + message passing helpers
│   ├── App.tsx              # Root React component
│   ├── main.tsx             # React entry (used by content script)
│   └── index.css            # Tailwind styles
├── public/icons/            # Extension icons
├── dist/                    # Production build output (load this in Chrome)
├── manifest.json
├── vite.config.ts
└── package.json
```

## Install Dependencies

```bash
cd extension
npm install
```

## Build

```bash
# One-time production build
npm run build

# Watch mode during development
npm run dev

# Type-check only
npm run typecheck
```

The build outputs to `extension/dist/` with:
- `manifest.json`
- `content.js` — content script + React UI
- `background.js` — service worker
- `icons/` — extension icons

## Load in Chrome

1. Run `npm run build`
2. Open `chrome://extensions`
3. Enable **Developer mode**
4. Click **Load unpacked**
5. Select the `extension/dist` folder
6. Navigate to any Reddit thread, e.g. `https://www.reddit.com/r/AskReddit/comments/...`
7. Click the floating **Summarize Thread** button (bottom-right)

## Internal Communication

```
Reddit Page (DOM)
      │
      ▼
contentScript.ts ── scrapes via redditScraper.ts
      │
      ▼
App.tsx (React UI in Shadow DOM)
      │
      │ chrome.runtime.sendMessage()
      ▼
serviceWorker.ts (background)
      │
      ▼
api/client.ts (mocked responses)
```

**Message types** (defined in `src/types/reddit.ts`):

| Type | Direction | Purpose |
|------|-----------|---------|
| `SUMMARIZE_THREAD` | Content → Background | Scrape + return thread summary |
| `ASK_THREAD` | Content → Background | Ask a question about the thread |
| `GET_THREAD_ANALYSIS` | Content → Background | Full analysis payload |
| `PING` | Any → Background | Health check |

## Currently Mocked

- `summarizeThread()` — returns generated placeholder summary
- `askThread()` — returns placeholder Q&A answer
- `getThreadAnalysis()` — returns placeholder full analysis
- All AI, RAG, embeddings, vector DB, and backend network calls

## Configuration

Set the future API base URL via environment variable at build time:

```bash
VITE_API_BASE_URL=https://api.example.com npm run build
```

Default: `http://localhost:3000` (defined in `src/utils/constants.ts`)

## Notes

- The panel renders inside a **Shadow DOM** to avoid CSS conflicts with Reddit
- Reddit DOM selectors in `redditScraper.ts` are basic placeholders — refine as Reddit's DOM evolves
- Only activates on thread URLs matching `/r/*/comments/*`
