# Beat Grid
### "Feel the Music. Let AI Mix It."

An intelligent DJ music mixing platform. Upload three tracks, let the AI analyze BPM, musical key and energy, calculate compatibility, pick the optimal order, synchronize beats and produce a downloadable DJ-style mashup.

---

## Quick Start

### Prerequisites

| Tool | Version | Notes |
|---|---|---|
| Python | 3.11+ | |
| Node.js | 18+ | |
| FFmpeg | any | Required for MP3 export (WAV always works without it) |

**Install FFmpeg (Windows):**
```
winget install ffmpeg
```
or download from https://ffmpeg.org/download.html and add to PATH.

---

### 1. Backend Setup

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env

# Generate test audio fixtures (optional, for running tests)
python -m tests.generate_fixtures

# Start the backend server
uvicorn app.main:app --reload --port 8000
```

The API will be available at **http://localhost:8000**.

Interactive API docs: **http://localhost:8000/docs**

---

### 2. Frontend Setup

```bash
cd frontend

# Install Node dependencies
npm install

# Copy environment config
cp .env.example .env.local

# Start the dev server
npm run dev
```

The app will be available at **http://localhost:5173**.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./neuralmix.db` | SQLAlchemy connection string |
| `UPLOAD_DIR` | `uploads` | Directory for uploaded audio files |
| `OUTPUT_DIR` | `outputs` | Directory for generated mixes |
| `MAX_UPLOAD_MB` | `50` | Maximum file size per upload |
| `BPM_WEIGHT` | `0.35` | Compatibility scoring weight for BPM |
| `KEY_WEIGHT` | `0.30` | Compatibility scoring weight for key |
| `ENERGY_WEIGHT` | `0.20` | Compatibility scoring weight for energy |
| `TRANSITION_WEIGHT` | `0.15` | Compatibility scoring weight for transition suitability |
| `CORS_ORIGINS` | `http://localhost:5173` | Allowed frontend origins |

### Frontend (`frontend/.env.local`)

| Variable | Default | Description |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend API base URL |
| `VITE_WS_BASE_URL` | `ws://localhost:8000` | WebSocket base URL |
| `VITE_MAX_UPLOAD_MB` | `50` | Shown in upload UI |

---

## Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

Expected: **21 tests passed**

To run the end-to-end integration test (requires both servers running):
```bash
python tests/e2e_test.py
```

---

## Project Structure

```
beat-grid/
├── frontend/              # React + Vite + TypeScript + Tailwind
│   ├── src/
│   │   ├── pages/         # Landing, Studio, Analysis, MixStudio, Player
│   │   ├── components/    # UI components (Button, Card, Badge, etc.)
│   │   ├── api/           # Typed Axios wrappers
│   │   ├── hooks/         # useWebSocket
│   │   ├── context/       # SessionContext (global state)
│   │   └── types/         # TypeScript interfaces
│   └── package.json
│
├── backend/               # Python FastAPI
│   ├── app/
│   │   ├── audio/         # AI/DSP modules
│   │   │   ├── analyzer.py      # BPM, key, energy detection
│   │   │   ├── compatibility.py # Compatibility scoring engine
│   │   │   └── mixer.py         # Beat sync, crossfade, export
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── routers/       # FastAPI route handlers
│   │   ├── schemas/       # Pydantic request/response models
│   │   ├── services/      # Business logic layer
│   │   └── main.py        # FastAPI app entry point
│   ├── tests/             # pytest test suite (21 tests)
│   └── requirements.txt
│
├── neuralmix-plan.md      # Architecture and implementation plan
└── README.md
```

---

## AI/ML Modules

| Module | Technology | What it does |
|---|---|---|
| BPM Detection | Librosa `beat.beat_track` | Detects tempo and beat timestamps |
| Key Estimation | Chroma CQT + Krumhansl-Schmuckler profiles | Estimates musical key (A major, etc.) |
| Energy Analysis | Librosa `feature.rms` | Measures RMS energy over time |
| Beat Sync | scipy `resample_poly` | Time-stretches audio ±8% max |
| Compatibility | Weighted 4-factor score | Scores BPM + key + energy + transition |
| Crossfade | Equal-power curves | Smooth equal-power crossfades |
| Loudness | Pydub normalize | Normalizes to –14 dBFS |

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/users` | Create/get user by email |
| POST | `/api/songs/upload` | Upload 1–3 audio files |
| POST | `/api/songs/analyze` | Analyze a song (BPM/key/energy) |
| GET | `/api/songs/{id}/analysis` | Get cached analysis |
| POST | `/api/mixes/compatibility` | Score compatibility of 3 songs |
| POST | `/api/mixes/generate` | Start mix generation (background) |
| GET | `/api/mixes/{id}` | Poll mix status and progress |
| GET | `/api/mixes/{id}/download` | Download generated mix |
| WS | `/ws/mixes/{id}` | Real-time progress updates |

Full interactive docs: http://localhost:8000/docs

---

## User Workflow

1. Open **http://localhost:5173**
2. Click **Start Mixing** → go to DJ Studio
3. Upload three audio files (MP3 or WAV) to Deck A, B, C
4. Click **Analyze All Songs** — backend runs librosa analysis
5. View real BPM, key and energy on the Analysis Dashboard
6. On the Mix Studio page, see the AI compatibility matrix and recommended song order
7. Choose a mixing style (Party / Smooth / Club)
8. Click **Generate Mix** — WebSocket streams progress 0→100%
9. Play the waveform on the Player page
10. Download MP3 or WAV

---

## Deployment

### Frontend — Vercel

1. Push `frontend/` to a Git repository
2. Import the project in Vercel
3. Set build command: `npm run build`
4. Set output directory: `dist`
5. Add environment variable: `VITE_API_BASE_URL=https://your-backend.onrender.com`

### Backend — Render

1. Create a new **Web Service** pointing to `backend/`
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables from `.env.example`
5. Change `DATABASE_URL` to a PostgreSQL connection string
6. Add a **Disk** to persist `uploads/` and `outputs/` directories

### PostgreSQL on Render

Replace `DATABASE_URL` with:
```
postgresql://user:password@host:5432/neuralmix
```

SQLAlchemy will automatically use PostgreSQL syntax. The schema is fully compatible.

---

## Notes

- **FFmpeg** is required for MP3 export. Without it, the mixer falls back to WAV output automatically.
- Key estimation is AI-based and may not be exact for every track. BPM and energy values are precise.
- Compatibility scores use initial weights that have not been scientifically validated. Weights are configurable via environment variables.
- Audio analysis (librosa) can take 5–15 seconds per track depending on file size.
- Mix generation takes 30–120 seconds depending on track lengths and mixing style.
