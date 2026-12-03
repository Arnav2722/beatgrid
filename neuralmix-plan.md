# NEURALMIX AI — Implementation Plan

> **Tagline:** "Feel the Music. Let AI Mix It."
> **Category:** AI/ML · Digital Signal Processing · Audio Automation
> **Duration:** 48-hour hackathon sprint
> **Team:** 3–5 developers

---

## Top-Level Overview

NEURALMIX AI is a full-stack, AI-powered DJ mixing platform. A user uploads three audio files; the system analyzes them (BPM, key, energy), scores their musical compatibility, determines the optimal playback order, beat-synchronizes them, generates smooth crossfade transitions and exports a downloadable DJ-style mashup.

**Confirmed design decisions:**
- Database: **SQLite** (local dev, zero-config) with SQLAlchemy ORM + Alembic migrations; schema is PostgreSQL-compatible for deployment.
- Demucs stem separation: **skipped** — focus 100% on the P0 pipeline.
- Progress reporting: **WebSockets** — backend pushes live progress % during audio generation.
- Auth: **Optional lightweight auth** — name + email field (no passwords). Mixes are associated to a user. The USERS table exists but auth does not block the main workflow.

**Repository layout (target):**

```
AI DJ/
├── frontend/            # React + Vite + TypeScript + Tailwind
│   ├── src/
│   │   ├── pages/       # Landing, Studio, Analysis, MixStudio, Player
│   │   ├── components/  # Shared UI components
│   │   ├── hooks/       # Custom React hooks (useWebSocket, useAnalysis…)
│   │   ├── api/         # Axios client + typed API functions
│   │   ├── types/       # TypeScript interfaces
│   │   └── styles/      # Global CSS / Tailwind config
│   ├── public/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   └── package.json
│
├── backend/             # Python FastAPI
│   ├── app/
│   │   ├── main.py          # FastAPI app entry-point, CORS, routers
│   │   ├── config.py        # Settings (env vars, paths, limits)
│   │   ├── database.py      # SQLAlchemy engine + session
│   │   ├── models/          # ORM models (User, Song, SongAnalysis, Mix, MixTransition)
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── routers/         # FastAPI routers (songs, mixes, health, ws)
│   │   ├── services/        # Business logic (audio_service, mix_service, storage_service)
│   │   ├── audio/           # Audio processing modules (analyzer, compatibility, mixer)
│   │   └── migrations/      # Alembic migrations
│   ├── tests/               # Pytest test suite
│   ├── uploads/             # Uploaded audio files (gitignored)
│   ├── outputs/             # Generated mixes (gitignored)
│   ├── requirements.txt
│   ├── alembic.ini
│   └── .env.example
│
├── README.md
├── neuralmix-plan.md        # This file
└── .gitignore
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend framework | React 18 + Vite + TypeScript |
| Styling | Tailwind CSS |
| Icons | Lucide React |
| Waveform | WaveSurfer.js |
| HTTP client | Axios |
| Routing | React Router v6 |
| Backend framework | FastAPI + Uvicorn |
| Validation | Pydantic v2 |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Audio analysis | Librosa, NumPy, SciPy |
| Audio processing | Pydub, FFmpeg |
| Background tasks | FastAPI BackgroundTasks |
| WebSocket | FastAPI WebSocket |
| Testing | Pytest, pytest-asyncio |

---

## Database Schema

### users
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | auto-increment |
| name | TEXT NOT NULL | display name |
| email | TEXT UNIQUE NOT NULL | |
| created_at | DATETIME | default now() |

### songs
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | |
| user_id | INTEGER FK → users.id | nullable (anonymous session) |
| original_filename | TEXT NOT NULL | |
| stored_filename | TEXT NOT NULL | UUID-based |
| duration | REAL | seconds |
| sample_rate | INTEGER | |
| file_format | TEXT | mp3 / wav |
| file_size | INTEGER | bytes |
| file_path | TEXT NOT NULL | |
| uploaded_at | DATETIME | default now() |

### song_analysis
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | |
| song_id | INTEGER FK → songs.id | UNIQUE |
| bpm | REAL | |
| estimated_key | TEXT | e.g. "C major" |
| energy_score | REAL | 0.0–1.0 |
| beat_positions | JSON | list of timestamps (seconds) |
| analysis_metadata | JSON | raw librosa extras |
| created_at | DATETIME | |

### mixes
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | |
| user_id | INTEGER FK → users.id | nullable |
| mix_name | TEXT | |
| mixing_style | TEXT | party / smooth / club |
| song_order | JSON | ordered list of song ids |
| compatibility_score | REAL | 0–100 |
| status | TEXT | pending / processing / done / failed |
| progress | INTEGER | 0–100 (%) |
| output_path | TEXT | |
| output_format | TEXT | mp3 / wav |
| duration | REAL | seconds |
| error_message | TEXT | nullable |
| created_at | DATETIME | |

### mix_transitions
| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | |
| mix_id | INTEGER FK → mixes.id | |
| source_song_id | INTEGER FK → songs.id | |
| target_song_id | INTEGER FK → songs.id | |
| transition_start | REAL | seconds into final mix |
| transition_duration | REAL | crossfade length (seconds) |
| tempo_adjustment | REAL | ratio applied, e.g. 1.04 |
| transition_type | TEXT | crossfade / cut / echo |

---

## Backend API Contract

### Health
| Method | Path | Description |
|---|---|---|
| GET | /api/health | Liveness check → `{status: "ok"}` |

### Users (optional lightweight auth)
| Method | Path | Description |
|---|---|---|
| POST | /api/users | Create / retrieve user by email → UserOut |

### Songs
| Method | Path | Description |
|---|---|---|
| POST | /api/songs/upload | Multipart upload (up to 3 files) → list[SongOut] |
| POST | /api/songs/analyze | Trigger analysis for a song_id → SongAnalysisOut |
| GET | /api/songs/{song_id}/analysis | Retrieve existing analysis |

### Mixes
| Method | Path | Description |
|---|---|---|
| POST | /api/mixes/compatibility | Score all orderings for 3 song_ids → CompatibilityResult |
| POST | /api/mixes/generate | Create mix job → MixOut (status=pending) |
| GET | /api/mixes/{mix_id} | Poll mix status + metadata |
| GET | /api/mixes/{mix_id}/download | Stream audio file |
| GET | /api/mixes | List mixes for a user (optional) |

### WebSocket
| Path | Description |
|---|---|
| WS /ws/mixes/{mix_id} | Push progress updates `{progress: 0-100, stage: "..."}` |

---

## Frontend Page Structure

| Route | Page | Purpose |
|---|---|---|
| `/` | Landing | Branding, how-it-works, CTA |
| `/studio` | DJ Studio | 3 upload decks |
| `/analysis` | Analysis Dashboard | Per-song BPM / key / energy cards |
| `/mix` | AI Mixing Studio | Order, style, settings, generate |
| `/player` | Final Mix Player | Waveform, playback, download |

**Global state** (React Context or Zustand):
- `session.user` — optional user object
- `session.songs[0..2]` — uploaded + analyzed songs
- `session.mix` — current mix job

---

## AI/ML Implementation Strategy

All AI modules live in `backend/app/audio/`.

### analyzer.py — Modules A, B, C
- `load_audio(path)` → numpy array + sample_rate using librosa
- `detect_bpm(y, sr)` → (tempo: float, beat_frames: ndarray)
- `estimate_key(y, sr)` → key string using chroma_cqt + Krumhansl-Schmuckler key profiles
- `compute_energy(y, sr)` → (mean_energy: float, energy_curve: list)
- `analyze_song(path)` → SongAnalysisResult dataclass

### compatibility.py — Module E
- `bpm_compatibility(bpm_a, bpm_b)` → 0–100
- `key_compatibility(key_a, key_b)` → 0–100 using circle-of-fifths distance
- `energy_compatibility(e_a, e_b)` → 0–100
- `transition_suitability(analysis_a, analysis_b)` → 0–100
- `score_pair(a, b)` → weighted composite 0–100
- `recommend_order(analyses: list[3])` → best permutation + scores

Weights (configurable via env): BPM=0.35, Key=0.30, Energy=0.20, Transition=0.15

### mixer.py — Modules D, F, G
- `select_segment(analysis, role)` → (start_sec, end_sec) best transition segment
- `time_stretch(audio, ratio, max_ratio=0.08)` → pydub AudioSegment
- `crossfade(seg_a, seg_b, duration_ms)` → combined AudioSegment (equal-power)
- `normalize_loudness(segment)` → target -14 LUFS approximation
- `generate_mix(ordered_analyses, style, output_path)` → (AudioSegment, list[TransitionInfo])

Mixing styles control crossfade duration:
- Party: 4s crossfade, high-energy segment bias
- Smooth: 8s crossfade, gradual energy ramp
- Club: 6s crossfade, beat-perfect cut preference

Tempo adjustment is capped at ±8% (1.08x max stretch). If BPMs differ by more than 8%, a cut-and-align strategy is used instead of time-stretching.

---

## Audio Processing Workflow

```
Upload → Validate → Store → Analyze (librosa) → DB persist
                                ↓
                     Compatibility scoring (all 6 permutations of 3 songs)
                                ↓
                     User selects style + confirms order
                                ↓
                     Mix generation (BackgroundTask)
                       ├── Load audio (pydub)
                       ├── Time-stretch tracks to unified tempo
                       ├── Select transition segments (beat-aware)
                       ├── Crossfade tracks
                       ├── Normalize loudness
                       └── Export MP3 + WAV
                                ↓
                     WebSocket pushes progress 0→100
                                ↓
                     Frontend Player: stream + download
```

---

## Integration Strategy

1. Frontend communicates with backend via Axios to `VITE_API_BASE_URL` (default `http://localhost:8000`).
2. During mix generation the frontend opens a WebSocket to `/ws/mixes/{mix_id}` and updates a progress bar in real time.
3. File uploads use `multipart/form-data`; downloads use `StreamingResponse`.
4. CORS is configured in FastAPI to allow the Vite dev origin (`http://localhost:5173`).
5. `.env.example` files in both `frontend/` and `backend/` document all required env vars.

---

## Testing Strategy

### Backend (pytest)
- `test_health.py` — health endpoint returns 200
- `test_upload.py` — valid MP3, valid WAV, invalid file, oversized file, empty file
- `test_analysis.py` — BPM/key/energy on a known audio fixture
- `test_compatibility.py` — score pair, recommend order correctness
- `test_mixer.py` — crossfade produces non-zero output, duration is in expected range
- `test_api_mix.py` — full end-to-end generate → poll → download

### Frontend (manual / Playwright optional)
- Upload three files → see analysis cards populated from real data
- Trigger mix generation → WebSocket progress bar reaches 100%
- Player renders waveform → audio plays → download succeeds

### Test fixtures
- Short (5s) synthesized MP3/WAV files committed under `backend/tests/fixtures/`
- Tests use those fixtures so they run fast and without network calls

---

## Deployment Strategy

| Component | Platform | Notes |
|---|---|---|
| Frontend | Vercel | `frontend/` as root, `npm run build` |
| Backend | Render | Python 3.11 web service, `uvicorn app.main:app` |
| Database | Switch to PostgreSQL on Render | `DATABASE_URL` env var |
| File storage | Render disk or Supabase Storage | `STORAGE_PATH` env var |

Environment variables to set on deployment:
- `DATABASE_URL` (backend)
- `STORAGE_PATH` (backend)
- `MAX_UPLOAD_MB` (backend, default 50)
- `VITE_API_BASE_URL` (frontend)
- `VITE_WS_BASE_URL` (frontend)

---

## Sub-Tasks

---

### SUB-TASK 1 — Project Scaffolding & Configuration
**Status:** `[ ] pending`

**Intent:** Create the complete folder structure, config files and dependency manifests so every developer can run the project immediately.

**Expected Outcomes:**
- `frontend/` Vite + React + TypeScript + Tailwind project boots with `npm run dev`
- `backend/` FastAPI project boots with `uvicorn app.main:app --reload`
- SQLite database is created on first run
- Alembic migration creates all five tables
- `.env.example` files exist for both sides
- `README.md` has full setup instructions

**Todo List:**
1. Create `frontend/` via `npm create vite@latest` with React + TypeScript template
2. Install frontend deps: `tailwindcss`, `lucide-react`, `wavesurfer.js`, `axios`, `react-router-dom`
3. Configure `tailwind.config.ts` and global CSS
4. Create `backend/` Python package structure
5. Write `requirements.txt` (fastapi, uvicorn, sqlalchemy, alembic, librosa, pydub, numpy, scipy, python-multipart, websockets, pytest, pytest-asyncio)
6. Write `backend/app/config.py` using Pydantic BaseSettings
7. Write `backend/app/database.py` (SQLAlchemy engine, session factory, Base)
8. Write all five ORM models in `backend/app/models/`
9. Initialize Alembic and write the initial migration
10. Write `backend/app/main.py` with CORS, routers placeholder, lifespan
11. Write `.env.example` for both frontend and backend
12. Write `README.md` with step-by-step setup commands
13. Write `.gitignore`

**Relevant Context:**
- Database: SQLite at `backend/neuralmix.db`
- All file paths in `config.py`; never hardcoded elsewhere
- Tailwind dark-mode class strategy: `class` mode

---

### SUB-TASK 2 — Backend Core: Upload + Storage + Health
**Status:** `[ ] pending`

**Intent:** Implement the file upload endpoint, validation, UUID-based storage and the health endpoint. This unblocks all subsequent work.

**Expected Outcomes:**
- `POST /api/songs/upload` accepts 1–3 audio files, validates format and size, saves to `uploads/`, persists Song rows, returns SongOut list
- `GET /api/health` returns `{status: "ok", version: "1.0.0"}`
- Invalid / oversized / non-audio files return a 422 with a clear message
- Tests in `test_upload.py` and `test_health.py` pass

**Todo List:**
1. Write `backend/app/schemas/song.py` (SongCreate, SongOut Pydantic models)
2. Write `backend/app/services/storage_service.py` (save file, generate UUID name, delete)
3. Write `backend/app/routers/songs.py` with upload endpoint
4. Write `backend/app/routers/health.py`
5. Register routers in `main.py`
6. Write `tests/test_health.py`
7. Write `tests/test_upload.py` using short fixture audio files
8. Create `backend/tests/fixtures/` with two short synthesized test audio files

**Relevant Context:**
- Accepted MIME types: `audio/mpeg`, `audio/wav`, `audio/x-wav`, `audio/mp3`
- Max file size from `config.MAX_UPLOAD_MB` (default 50 MB)
- Stored path pattern: `uploads/{uuid}.{ext}`

---

### SUB-TASK 3 — AI Analysis Engine
**Status:** `[ ] pending`

**Intent:** Implement the BPM detector, key estimator and energy analyzer as pure functions, then expose them through the analysis endpoint. This is the core ML brain of the application.

**Expected Outcomes:**
- `analyzer.analyze_song(path)` returns BPM, key, energy and beat positions from a real audio file
- `POST /api/songs/analyze` triggers analysis, persists SongAnalysis row, returns SongAnalysisOut
- `GET /api/songs/{song_id}/analysis` retrieves stored analysis
- Tests in `test_analysis.py` pass on fixture files

**Todo List:**
1. Write `backend/app/audio/analyzer.py`:
   - `load_audio` using librosa
   - `detect_bpm` using `librosa.beat.beat_track`
   - `estimate_key` using `librosa.feature.chroma_cqt` + Krumhansl-Schmuckler profiles
   - `compute_energy` using `librosa.feature.rms`
   - `analyze_song` orchestrator → `SongAnalysisResult` dataclass
2. Write `backend/app/schemas/analysis.py` (SongAnalysisOut)
3. Write `backend/app/services/audio_service.py` wrapping the audio module with DB persistence
4. Add analyze endpoint to `backend/app/routers/songs.py`
5. Write `tests/test_analysis.py`

**Relevant Context:**
- Krumhansl-Schmuckler profiles are well-documented; implement them as a lookup table
- Beat positions should be stored as a JSON list of floats (seconds), capped at 500 entries to control DB size
- Key estimation is best-effort; include `confidence` field in metadata JSON

---

### SUB-TASK 4 — Compatibility Engine
**Status:** `[ ] pending`

**Intent:** Implement the song-pair compatibility scorer and optimal-order recommender. This is the AI decision-making layer that tells the user which order to play the songs in.

**Expected Outcomes:**
- `compatibility.score_pair(a, b)` returns a float 0–100 using the weighted formula
- `compatibility.recommend_order(analyses)` evaluates all 6 permutations and returns the best ordering with per-pair scores
- `POST /api/mixes/compatibility` returns a CompatibilityResult with the recommended order and a 3×3 compatibility matrix
- Tests in `test_compatibility.py` pass

**Todo List:**
1. Write `backend/app/audio/compatibility.py`:
   - `bpm_compatibility` using ratio distance, normalized to 0–100
   - `key_compatibility` using circle-of-fifths distance (12 keys, minor/major)
   - `energy_compatibility` using absolute difference, normalized
   - `transition_suitability` using combined BPM + key + beat regularity heuristic
   - `score_pair` with configurable weights from `config`
   - `recommend_order` iterating all permutations of 3 songs
2. Write `backend/app/schemas/mix.py` (CompatibilityResult, MixOut, MixCreate, etc.)
3. Write `backend/app/routers/mixes.py` with the compatibility endpoint
4. Write `tests/test_compatibility.py`

**Relevant Context:**
- Weights from config: `BPM_WEIGHT=0.35`, `KEY_WEIGHT=0.30`, `ENERGY_WEIGHT=0.20`, `TRANSITION_WEIGHT=0.15`
- Circle-of-fifths: C, G, D, A, E, B, F#, Db, Ab, Eb, Bb, F — adjacent keys score 90+, opposite score 10–20
- Minor key relative to major: same root shifts to position +9 on circle, compatibility is high

---

### SUB-TASK 5 — Audio Mixing Engine
**Status:** `[ ] pending`

**Intent:** Implement the full audio mixing pipeline: segment selection, time stretching, beat-aligned crossfading, loudness normalization and final MP3/WAV export. This is what makes NEURALMIX AI produce real audio output.

**Expected Outcomes:**
- `mixer.generate_mix(...)` produces a playable audio file
- Crossfades are smooth; output is not clipped or silent
- Tempo adjustment is capped at ±8%
- Three mixing styles produce audibly different crossfade behaviors
- Tests in `test_mixer.py` pass using short fixture files

**Todo List:**
1. Write `backend/app/audio/mixer.py`:
   - `select_segment(analysis, role, duration_sec)` picks start/end near a beat boundary
   - `time_stretch(audio_path, target_bpm, source_bpm)` using pydub + scipy rate resample, capped at ±8%
   - `equal_power_crossfade(seg_a, seg_b, duration_ms)` — fade out seg_a, fade in seg_b
   - `normalize_loudness(segment, target_dbfs=-14)` using pydub's normalize
   - `generate_mix(ordered_songs, style, output_path, progress_callback)` orchestrator
2. Write `backend/app/services/mix_service.py` wrapping mixer with DB persistence and progress callbacks
3. Write `tests/test_mixer.py`

**Relevant Context:**
- Pydub works in milliseconds; librosa in samples/seconds — be explicit about units throughout
- FFmpeg must be installed on the system (document in README)
- Party style: segment ~60s each, 4000ms crossfade
- Smooth style: segment ~90s each, 8000ms crossfade
- Club style: segment ~75s each, 6000ms crossfade, beat-snap priority

---

### SUB-TASK 6 — Mix Generation Endpoint + WebSocket Progress
**Status:** `[ ] pending`

**Intent:** Wire the mixing engine to the API. `POST /api/mixes/generate` starts a background task; the frontend tracks progress over WebSocket; `GET /api/mixes/{mix_id}/download` streams the file.

**Expected Outcomes:**
- `POST /api/mixes/generate` returns immediately with `{mix_id, status: "pending"}`
- WebSocket `/ws/mixes/{mix_id}` receives `{progress: 0–100, stage: "..."}` messages during processing
- When done, mix status becomes "done" and output file exists
- `GET /api/mixes/{mix_id}/download` streams the MP3 file with correct Content-Type
- End-to-end test in `test_api_mix.py` passes

**Todo List:**
1. Add `POST /api/mixes/generate` to `mixes.py` router — creates Mix row, fires BackgroundTask
2. Add `GET /api/mixes/{mix_id}` status polling endpoint
3. Add `GET /api/mixes/{mix_id}/download` StreamingResponse endpoint
4. Write `backend/app/routers/ws.py` — WebSocket endpoint that subscribes to mix progress events
5. Write a simple in-process pub/sub (dict of `{mix_id: list[WebSocket]}`) for broadcasting progress
6. Connect `mix_service.generate_mix_task` to progress broadcaster
7. Register `ws` router in `main.py`
8. Write `tests/test_api_mix.py`

**Relevant Context:**
- FastAPI BackgroundTasks run in the same process; shared in-memory pub/sub is sufficient
- If the WebSocket client disconnects, suppress the `WebSocketDisconnect` exception gracefully
- Progress stages: "Loading audio" (0–10%), "Analyzing beats" (10–30%), "Synchronizing tempo" (30–50%), "Applying crossfades" (50–75%), "Normalizing" (75–90%), "Exporting" (90–100%)

---

### SUB-TASK 7 — Frontend Foundation: Routing, Theme, Shared Components
**Status:** `[ ] pending`

**Intent:** Set up React Router, the dark studio theme, Axios client, TypeScript types and shared components (Button, Card, Badge, ProgressBar, Spinner) so all pages build on a consistent foundation.

**Expected Outcomes:**
- `npm run dev` shows the Landing page at `/`
- Navigation between all 5 routes works (even if pages are empty shells)
- Tailwind dark theme is applied globally
- `src/api/client.ts` configures Axios with base URL from env
- All TypeScript interfaces for API responses are defined in `src/types/`
- Shared components are in `src/components/ui/`

**Todo List:**
1. Configure `tailwind.config.ts` with dark palette (black/charcoal/electric-blue/violet)
2. Write `src/types/index.ts` with Song, SongAnalysis, CompatibilityResult, Mix, MixTransition interfaces
3. Write `src/api/client.ts` (Axios instance) and `src/api/songs.ts`, `src/api/mixes.ts`
4. Write `src/hooks/useWebSocket.ts` custom hook
5. Write shared UI components: `Button`, `Card`, `Badge`, `ProgressBar`, `Spinner`, `Deck`
6. Set up React Router in `src/App.tsx` with routes for all 5 pages
7. Write `src/context/SessionContext.tsx` (global songs + mix state)
8. Create empty page shell components for all 5 routes

**Relevant Context:**
- Color palette: background `#0a0a0f`, surface `#111118`, accent blue `#3b82f6`, accent violet `#7c3aed`, neon cyan `#06b6d4`
- Font: Inter (Google Fonts)
- All API calls go through the typed functions in `src/api/`; never raw axios calls in components

---

### SUB-TASK 8 — Landing Page
**Status:** `[ ] pending`

**Intent:** Build the premium landing page that communicates the product vision and drives users to the studio.

**Expected Outcomes:**
- Hero section with NEURALMIX AI logo, headline, subheadline, CTA button
- "How It Works" section (3 steps with icons)
- "Features" section (6 feature cards)
- Professional footer
- Fully responsive, matches dark studio aesthetic
- CTA navigates to `/studio`

**Todo List:**
1. Write `src/pages/Landing.tsx` with Hero, HowItWorks, Features, Footer sections
2. Create `src/components/landing/Hero.tsx`, `HowItWorks.tsx`, `FeatureGrid.tsx`, `Footer.tsx`
3. Add smooth scroll and entrance animations using Tailwind `animate-` utilities
4. Ensure mobile responsiveness

**Relevant Context:**
- Headline: "Your Music. Your Mix. Powered by AI."
- Sub-headline: "Upload three tracks. Our AI analyzes, sequences and blends them into a studio-quality mashup."
- How it works steps: Upload → Analyze → Mix
- Feature cards: BPM Detection, Key Analysis, Smart Ordering, Beat Sync, Crossfade Engine, Download Ready

---

### SUB-TASK 9 — DJ Studio Page (Upload Decks)
**Status:** `[ ] pending`

**Intent:** Build the three-deck upload interface. Drag-and-drop, file metadata display, audio preview and "Analyze" trigger.

**Expected Outcomes:**
- Three deck cards (Deck A, B, C) accept drag-and-drop or click-to-browse
- Each deck shows: filename, duration, file size, format badge, remove button
- Audio preview button plays a short clip using HTML5 `<audio>`
- Validation: only audio files, max size, clear error message otherwise
- "Analyze All Songs" button sends files to backend, navigates to `/analysis` on success
- Loading spinner during upload

**Todo List:**
1. Write `src/pages/Studio.tsx`
2. Write `src/components/studio/DeckCard.tsx` with drag-and-drop (HTML5 drag API)
3. Write `src/components/studio/AudioPreview.tsx`
4. Connect upload logic to `src/api/songs.ts` → `POST /api/songs/upload`
5. Connect analyze trigger to `POST /api/songs/analyze` (called per song or batch)
6. Store results in `SessionContext`
7. Add navigation to `/analysis` after all three are analyzed

**Relevant Context:**
- Accept: `audio/mpeg, audio/wav, .mp3, .wav`
- Max size: 50 MB per file (read from `VITE_MAX_UPLOAD_MB`)
- Deck color coding: A=blue, B=violet, C=cyan

---

### SUB-TASK 10 — Analysis Dashboard Page
**Status:** `[ ] pending`

**Intent:** Display the actual AI analysis results for all three songs in a visually rich dashboard. No mock data — all values come from the backend.

**Expected Outcomes:**
- Three song analysis cards showing real BPM, key, energy, duration, beat count
- Energy level visualized as a horizontal bar or radial gauge
- Key displayed with a musical keyboard/note icon
- BPM displayed with a metronome-style indicator
- Compatibility preview teaser (short summary)
- "Continue to Mix Studio" CTA navigates to `/mix`

**Todo List:**
1. Write `src/pages/Analysis.tsx`
2. Write `src/components/analysis/SongCard.tsx` (BPM, Key, Energy, Duration)
3. Write `src/components/analysis/EnergyBar.tsx`
4. Write `src/components/analysis/BpmDisplay.tsx`
5. Read analysis data from `SessionContext`
6. Add a "Re-analyze" option per song
7. Add CTA button to `/mix`

**Relevant Context:**
- Energy is 0–1 float from backend; display as percentage bar 0–100%
- Key estimation has uncertainty; display a note stating "AI estimation — may not be exact"
- Beat positions are not shown directly but beat count is derived from the list length

---

### SUB-TASK 11 — AI Mixing Studio Page
**Status:** `[ ] pending`

**Intent:** Let the user review the compatibility matrix, see the recommended song order, choose a mixing style and launch generation. Display real-time WebSocket progress.

**Expected Outcomes:**
- 3×3 compatibility matrix table with color-coded scores
- Recommended order highlighted, with ability to drag-reorder manually
- Mixing style selector (Party / Smooth / Club) with descriptions
- "Generate Mix" button triggers `POST /api/mixes/generate`
- WebSocket progress bar fills from 0% to 100% in real time with stage labels
- On completion, navigates to `/player`

**Todo List:**
1. Write `src/pages/MixStudio.tsx`
2. Write `src/components/mix/CompatibilityMatrix.tsx`
3. Write `src/components/mix/OrderSelector.tsx` (drag-reorder with visual arrows)
4. Write `src/components/mix/StyleSelector.tsx`
5. Write `src/components/mix/GenerationProgress.tsx` (WebSocket-driven)
6. Connect compatibility call to `POST /api/mixes/compatibility`
7. Connect generate call to `POST /api/mixes/generate`
8. Use `useWebSocket` hook to receive progress
9. Store mix in `SessionContext`, navigate to `/player` on 100%

**Relevant Context:**
- Compatibility scores: 80–100 = green, 50–79 = yellow, 0–49 = red
- WebSocket message shape: `{progress: number, stage: string}`
- If WebSocket is unavailable, fall back to polling `GET /api/mixes/{mix_id}` every 2s

---

### SUB-TASK 12 — Final Mix Player Page
**Status:** `[ ] pending`

**Intent:** Build the premium audio player with WaveSurfer.js waveform, playback controls, transition timeline, and download buttons.

**Expected Outcomes:**
- WaveSurfer.js waveform visualization loads the generated mix audio
- Play/Pause, seek, volume controls work
- Elapsed time / total duration display
- Transition timeline marks where each song begins/ends
- "Download MP3" and "Download WAV" buttons stream from backend
- "Create New Mix" button resets session and returns to `/studio`

**Todo List:**
1. Write `src/pages/Player.tsx`
2. Write `src/components/player/Waveform.tsx` using WaveSurfer.js React hook
3. Write `src/components/player/PlaybackControls.tsx`
4. Write `src/components/player/TransitionTimeline.tsx`
5. Write `src/components/player/DownloadPanel.tsx`
6. Connect download buttons to `GET /api/mixes/{mix_id}/download?format=mp3` and `?format=wav`
7. Display mix metadata: total duration, compatibility score, song order

**Relevant Context:**
- WaveSurfer.js v7 uses `WaveSurfer.create({ container, url, ... })` API
- Audio URL: `${VITE_API_BASE_URL}/api/mixes/{mix_id}/download`
- TransitionTimeline uses `mix_transitions` data from the mix status response

---

### SUB-TASK 13 — Integration Testing & End-to-End Verification
**Status:** `[ ] pending`

**Intent:** Run the full workflow end-to-end: upload 3 real audio files → analyze → compatibility → generate → download. Fix any integration issues.

**Expected Outcomes:**
- Full workflow completes without errors
- Generated audio file is playable and not corrupted
- Transitions are audible
- Output duration is correct
- Download works in browser
- All automated tests pass

**Todo List:**
1. Run all pytest tests: `cd backend && pytest tests/ -v`
2. Start backend and frontend together, test with real MP3 files
3. Verify CORS is not blocking any requests
4. Verify WebSocket works correctly end-to-end
5. Test edge cases: short files (<10s), large files, different sample rates
6. Fix any bugs found during integration
7. Verify audio output quality (no clipping, no silence gaps)
8. Confirm downloads work in browser for both MP3 and WAV

**Relevant Context:**
- Test with files of different BPMs (e.g. 90, 120, 128) to exercise tempo adjustment
- Test with files close in BPM to exercise the smooth-sync path
- Check browser console for any CORS or WebSocket errors

---

### SUB-TASK 14 — README, Deployment Notes & Final Polish
**Status:** `[ ] pending`

**Intent:** Write the final README, deployment guide and do light UX polish (error states, loading skeletons, empty states).

**Expected Outcomes:**
- `README.md` has local setup, test commands, env var docs, deployment guide
- All pages have loading and error states (not blank/broken)
- Empty state on Player page if no mix exists (redirect to studio)
- Architecture documentation is in `neuralmix-plan.md` (this file)

**Todo List:**
1. Write final `README.md` with local setup (backend + frontend), FFmpeg install instructions, test commands
2. Add error boundary component in React
3. Add empty-state guards: redirect to `/studio` if session has no songs
4. Add toast/notification system for API errors
5. Verify `.env.example` files are complete
6. Write `DEPLOYMENT.md` with Vercel + Render instructions

---

## Development Milestones

| Milestone | Sub-tasks | Key Deliverable |
|---|---|---|
| M1 — Foundation | 1, 2 | Project boots, files upload, DB works |
| M2 — AI Brain | 3, 4 | Real BPM/key/energy + compatibility scores |
| M3 — Audio Output | 5, 6 | Actual mashup audio file generated |
| M4 — Frontend Core | 7, 8, 9, 10 | Upload → analysis visible in browser |
| M5 — Full Loop | 11, 12 | End-to-end browser workflow |
| M6 — Ship | 13, 14 | Tests pass, README done, deployed |

---

## Essential vs Optional Features

### P0 — Must Work
- Three-song upload and validation
- BPM detection, key estimation, energy analysis
- Compatibility scoring and order recommendation
- Beat synchronization and crossfade generation
- Actual mashup export (MP3)
- Playback and download in browser

### P1 — Should Work
- WaveSurfer.js waveform visualization
- Three distinct mixing styles
- WebSocket progress bar
- Transition timeline on player

### P2 — Optional / Post-Hackathon
- Demucs stem separation
- Mix history per user
- Advanced DJ effects (echo-out, filter sweeps)
- Real-time parameter controls during generation

---

*Plan created for NEURALMIX AI hackathon sprint.*
