# Frontend Architecture

## Tech Stack

- **React 18** with TypeScript
- **Vite** (build tool)
- **TailwindCSS** (styling)
- **Recharts** (charts)
- **react-circular-progressbar** (progress indicators)
- **react-dropzone** (file upload)
- **lucide-react** (icons)
- **axios** (HTTP client)

## Project Structure

```
frontend/src/
├── api/
│   └── client.ts          # Axios API client + TypeScript interfaces
├── pages/
│   ├── ResumeReviewer.tsx  # RAG resume review page
│   ├── Interviewer.tsx     # AI interview simulation
│   ├── JobMatcher.tsx      # Job search and matching
│   └── DigitalFootprint.tsx # GitHub profile analysis
├── components/             # (reserved for shared components)
├── App.tsx                 # Root layout with tab navigation
├── main.tsx                # React entry point
└── index.css               # TailwindCSS directives
```

## Page Descriptions

### ResumeReviewer.tsx
- Split-panel layout: upload area + results
- Drag-and-drop file upload via `react-dropzone` (PDF/TXT)
- Circular progress bar for overall score
- Collapsible sections for strengths, weaknesses, gaps, suggestions
- States: `idle → uploading → analyzing → done/error`

### Interviewer.tsx
- Chat interface (user messages right-aligned, AI left-aligned)
- Session start form (name + job role)
- Real-time scoring sidebar with `RadialBarChart`
- Audio recording button (UI only, backend integration ready)
- Final report modal with overall score and suggestions
- Auto-scroll to latest message

### JobMatcher.tsx
- Textarea for pasting resume text
- Optional location input
- Job cards sorted by similarity score
- Color-coded score badges (green/yellow/red)
- Direct apply links to original job postings

### DigitalFootprint.tsx
- GitHub username input with Enter key support
- Horizontal bar chart for top languages (Recharts)
- Professional summary card
- Technical strengths as tag chips
- Improvement suggestions list

## API Client

```typescript
// All API calls are centralized in src/api/client.ts
// Base URL from VITE_API_URL env var, falls back to localhost:8000

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
})
```

## Theme

Dark theme (`bg-gray-950`) with indigo accent (`text-indigo-400`) throughout the application.
