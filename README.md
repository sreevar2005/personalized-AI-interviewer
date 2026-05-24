# HireSense AI — Intelligent Interview Simulator

> A voice-first AI interview simulator with a Siri-style 3D orb.
> Upload your resume, have a real conversation with an AI interviewer,
> and get scored feedback with actionable tips.

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#api">API</a> ·
  <a href="#documentation">Docs</a>
</p>

---

## ✨ Features

| Capability | What it does |
|---|---|
| 🎙️ **Voice-first interview** | An animated 3D orb speaks each question via OpenAI TTS and listens to your answer through the browser mic |
| 🧠 **Personalized questions** | LLM crafts technical, behavioral, and experience-based questions tied to *your* resume |
| 📊 **Dual-signal evaluation** | Each answer is scored 0–10 using LLM judgment **and** sentence-embedding similarity vs an ideal reference |
| 💡 **Actionable tips** | Per-question strengths + improvements + one-line summary, plus a colored score badge |
| 🎨 **Animated 3D orb** | Custom GLSL shader (noise-displaced icosahedron + iridescent palette) with bloom post-processing — *pulses with the voice in real time* |
| 🌗 **Light / dark themes** | One-click toggle, smooth CSS-variable transitions, glassmorphic UI |
| ⚙️ **Settings drawer** | Pick voice (6 options), question count, theme |
| 🔐 **Auth ready** | JWT + bcrypt user accounts (SQLite) wired into the FastAPI backend |
| 📈 **Performance dashboard** | Overall score, category breakdown, filler-word counts, per-question table |

---

## 🏗️ Architecture

```
                ┌─────────────────────────────────┐
                │  React voice-app (Vite)         │
                │  • Three.js orb (R3F + Bloom)   │
                │  • Web Audio amplitude          │
                │  • MediaRecorder mic            │
                │  → http://localhost:5173        │
                └────────────────┬────────────────┘
                                 │
  ┌──────────────────────┐       │       ┌──────────────────────────┐
  │ Streamlit MVP        │───────┼───────│ FastAPI backend          │
  │ (legacy text UI)     │  HTTP/JSON    │ → http://localhost:8000  │
  │ :8501                │               │  • /resume/upload        │
  └──────────────────────┘               │  • /interview/questions  │
                                         │  • /interview/evaluate   │
                                         │  • /audio/transcribe     │
                                         │  • /voice/tts            │
                                         │  • /analytics/summary    │
                                         │  • /auth/*               │
                                         └──────────┬───────────────┘
                                                    │
            ┌───────────────────────────────────────┴────────┐
            │                       │                         │
       OpenAI APIs          sentence-transformers          SQLite
   (chat / TTS / Whisper)   (similarity embeddings)    (users + future history)
```

**Why this shape?** Stateless backend, conversation state in the client, swappable adapters
(swap OpenAI for any LLM/TTS provider by editing one service file).

---

## 🧰 Tech Stack

**Backend** — Python 3.10+, FastAPI, SQLAlchemy 2, Pydantic v2, PyMuPDF, OpenAI SDK
(GPT-4o-mini for chat & eval, `tts-1-hd` for speech, Whisper for transcription),
`sentence-transformers` (MiniLM L6) for similarity, `bcrypt` + `python-jose` for auth.

**Voice app (React)** — Vite 5, TypeScript 5, React 18, `three`, `@react-three/fiber`,
`@react-three/drei`, `@react-three/postprocessing` (Bloom).

**Streamlit MVP** — Streamlit 1.31+ (`st.audio_input` widget for typed-flow practice).

**Database** — SQLite (zero-config, swap to Postgres by changing one env var).

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- An OpenAI API key

### 1. Clone & install backend
```bash
git clone https://github.com/sreevar2005/personalized-AI-interviewer.git
cd personalized-AI-interviewer

pip install fastapi uvicorn python-multipart pydantic pydantic-settings
pip install pymupdf openai sentence-transformers httpx
pip install sqlalchemy bcrypt "python-jose[cryptography]"
```

### 2. Configure secrets
Create `.env` at the project root:
```bash
OPENAI_API_KEY=sk-your-key-here
JWT_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(48))")
```

### 3. Run the backend
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
# Swagger docs → http://localhost:8000/docs
```

### 4. Run the voice app (in another terminal)
```bash
cd voice-app
npm install
npm run dev
# Voice UI → http://localhost:5173
```

### 5. (Optional) Streamlit text UI
```bash
cd frontend
pip install -r requirements.txt
python -m streamlit run app.py
# Streamlit → http://localhost:8501
```

---

## 🎬 Usage

1. **Upload** your resume PDF in the voice app
2. Click **Begin interview** → grant microphone permission
3. The orb introduces itself and asks **Question 1** — speak your answer
4. Click **✓ Done answering** → it transcribes via Whisper, evaluates in the background, asks **Question 2**, …
5. After all questions, see your full **summary panel**: overall score, per-question strengths + tips, color-coded scores

---

## 📡 API

All endpoints are stateless JSON / multipart. Visit `/docs` for an interactive Swagger UI.

| Method | Path | Purpose |
|---|---|---|
| POST | `/resume/upload` | PDF → extracted text |
| POST | `/interview/questions` | Resume text → personalized questions |
| POST | `/interview/evaluate` | Question + answer → score + tips |
| POST | `/audio/transcribe` | Audio → transcript (Whisper) |
| POST | `/voice/tts` | Text → MP3 (OpenAI tts-1-hd) |
| POST | `/analytics/summary` | All answers → dashboard metrics |
| POST | `/auth/register` | Create user |
| POST | `/auth/login` | OAuth2 form → JWT |
| GET | `/auth/me` | Current user (Bearer token) |
| GET | `/health` | Liveness probe |

---

## 🛠️ Project Structure

```
.
├── backend/                  # FastAPI app
│   └── app/
│       ├── main.py            # Routers + table init
│       ├── config.py          # Pydantic Settings
│       ├── db.py              # SQLAlchemy engine + session
│       ├── api/routes/        # Thin HTTP handlers
│       ├── services/          # Business logic (PDF, LLM, TTS, eval, …)
│       ├── models/orm.py      # User table
│       └── utils/prompts.py   # System + user prompt templates
│
├── frontend/                 # Streamlit MVP (typed-flow)
│
├── voice-app/                # React + Vite voice UI
│   └── src/
│       ├── App.tsx             # State machine
│       ├── Orb.tsx             # 3D shader orb
│       ├── components/         # TopNav, SettingsPanel, Particles
│       ├── useAudioAmplitude.ts # Web Audio analyser
│       ├── useMicCapture.ts    # MediaRecorder lifecycle
│       └── theme.ts            # Light/dark toggle
│
├── HireSense_AI_Documentation.pdf  # 21-page deep-dive
├── generate_docs.py          # Re-generate the PDF anytime
└── .env.example              # Template for secrets
```

---

## 📚 Documentation

A full **21-page A-Z reference PDF** (`HireSense_AI_Documentation.pdf`) lives in the repo
root. It covers architecture, every service, every endpoint with examples, environment
variables, troubleshooting notes, and a phase-by-phase project journey.

Re-generate after adding features:
```bash
python generate_docs.py
```

---

## 🛣️ Roadmap

- [ ] Persist interviews to the existing DB
- [ ] History page in the voice app
- [ ] Progress charts (score over time, radar by category)
- [ ] Conversational verbal feedback (orb summarizes between questions)
- [ ] Re-record button while listening
- [ ] Streaming TTS / Whisper over WebSockets
- [ ] ElevenLabs TTS adapter
- [ ] RAG over a job description for role-specific questions

---

## 📝 License

MIT — feel free to fork, learn from, and remix.

---

<p align="center">
  Made with FastAPI, React, Three.js, and the OpenAI API.
</p>
