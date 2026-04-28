"""Generate the HireSense AI A-Z documentation PDF."""
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, inch
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUTPUT = r"D:\PROJECTS\AI Interview simulator\HireSense_AI_Documentation.pdf"

# Brand palette (matches the app)
PINK = colors.HexColor("#ff2d87")
PURPLE = colors.HexColor("#9b4bff")
CYAN = colors.HexColor("#19d6df")
INK = colors.HexColor("#1a1a26")
MUTED = colors.HexColor("#6a6a7c")
SOFT = colors.HexColor("#eeebf5")
PAPER = colors.HexColor("#fafaff")

# ---------- Styles ----------
styles = getSampleStyleSheet()

H1 = ParagraphStyle(
    "H1",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=22,
    leading=28,
    textColor=PURPLE,
    spaceBefore=18,
    spaceAfter=10,
)
H2 = ParagraphStyle(
    "H2",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=15,
    leading=20,
    textColor=PINK,
    spaceBefore=14,
    spaceAfter=6,
)
H3 = ParagraphStyle(
    "H3",
    parent=styles["Heading3"],
    fontName="Helvetica-Bold",
    fontSize=12,
    leading=16,
    textColor=INK,
    spaceBefore=8,
    spaceAfter=4,
)
BODY = ParagraphStyle(
    "Body",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=10.5,
    leading=15,
    textColor=INK,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)
MUTED_S = ParagraphStyle(
    "Muted",
    parent=BODY,
    textColor=MUTED,
    fontSize=9.5,
    alignment=TA_LEFT,
)
LIST_ITEM = ParagraphStyle(
    "ListItem",
    parent=BODY,
    leftIndent=18,
    bulletIndent=6,
    spaceAfter=2,
)
CODE = ParagraphStyle(
    "Code",
    parent=styles["Code"],
    fontName="Courier",
    fontSize=8.8,
    leading=12,
    textColor=INK,
    backColor=SOFT,
    borderColor=colors.HexColor("#d8d4e8"),
    borderWidth=0.5,
    borderPadding=8,
    spaceBefore=4,
    spaceAfter=10,
)
COVER_TITLE = ParagraphStyle(
    "CoverTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=42,
    leading=48,
    alignment=TA_CENTER,
    textColor=PURPLE,
)
COVER_SUB = ParagraphStyle(
    "CoverSub",
    parent=styles["Heading2"],
    fontName="Helvetica",
    fontSize=18,
    leading=22,
    alignment=TA_CENTER,
    textColor=PINK,
    spaceBefore=8,
)
COVER_LINE = ParagraphStyle(
    "CoverLine",
    parent=BODY,
    fontSize=11,
    alignment=TA_CENTER,
    textColor=MUTED,
    spaceBefore=4,
)
TOC_ITEM = ParagraphStyle(
    "TOC",
    parent=BODY,
    fontSize=11,
    leading=18,
    textColor=INK,
    spaceAfter=2,
)


# ---------- Helpers ----------
def hr():
    return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dcd8e8"), spaceBefore=4, spaceAfter=8)


def bullets(items):
    return [
        Paragraph(f"&bull;&nbsp;&nbsp;{it}", LIST_ITEM) for it in items
    ]


def make_table(rows, header=True, col_widths=None):
    style = [
        ("FONT", (0, 0), (-1, -1), "Helvetica", 9.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PAPER, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#dcd8e8")),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), PURPLE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9.5),
        ]
    t = Table(rows, colWidths=col_widths, repeatRows=1 if header else 0)
    t.setStyle(TableStyle(style))
    return t


def code_block(text):
    # Preserve indentation in code listings
    return Preformatted(text, CODE)


# ---------- Page decorations ----------
def page_decor(canv, doc):
    canv.saveState()
    # Footer line
    canv.setStrokeColor(colors.HexColor("#dcd8e8"))
    canv.setLineWidth(0.5)
    canv.line(2 * cm, 1.6 * cm, A4[0] - 2 * cm, 1.6 * cm)

    # Footer text
    canv.setFont("Helvetica", 8)
    canv.setFillColor(MUTED)
    canv.drawString(2 * cm, 1.1 * cm, "HireSense AI · Documentation")
    canv.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")

    # Header accent on every page after cover
    if doc.page > 1:
        canv.setFillColor(PINK)
        canv.rect(0, A4[1] - 6, 130, 6, fill=1, stroke=0)
        canv.setFillColor(PURPLE)
        canv.rect(130, A4[1] - 6, 90, 6, fill=1, stroke=0)
        canv.setFillColor(CYAN)
        canv.rect(220, A4[1] - 6, 60, 6, fill=1, stroke=0)
    canv.restoreState()


def cover_decor(canv, doc):
    canv.saveState()
    # Top stripe
    canv.setFillColor(PINK)
    canv.rect(0, A4[1] - 80, A4[0] * 0.55, 80, fill=1, stroke=0)
    canv.setFillColor(PURPLE)
    canv.rect(A4[0] * 0.55, A4[1] - 80, A4[0] * 0.30, 80, fill=1, stroke=0)
    canv.setFillColor(CYAN)
    canv.rect(A4[0] * 0.85, A4[1] - 80, A4[0] * 0.15, 80, fill=1, stroke=0)

    # Big diamond mark
    canv.setFillColor(PURPLE)
    canv.setStrokeColor(PURPLE)
    canv.translate(A4[0] / 2, A4[1] / 2 + 90)
    canv.rotate(45)
    canv.rect(-30, -30, 60, 60, fill=1, stroke=0)
    canv.rotate(-45)
    canv.translate(-A4[0] / 2, -(A4[1] / 2 + 90))

    # Bottom stripe
    canv.setFillColor(CYAN)
    canv.rect(0, 0, A4[0] * 0.20, 60, fill=1, stroke=0)
    canv.setFillColor(PURPLE)
    canv.rect(A4[0] * 0.20, 0, A4[0] * 0.50, 60, fill=1, stroke=0)
    canv.setFillColor(PINK)
    canv.rect(A4[0] * 0.70, 0, A4[0] * 0.30, 60, fill=1, stroke=0)
    canv.restoreState()


# ---------- Content ----------
story = []

# ===== Cover =====
story.append(Spacer(1, 5 * cm))
story.append(Paragraph("HireSense AI", COVER_TITLE))
story.append(Paragraph("Intelligent Interview Simulator", COVER_SUB))
story.append(Spacer(1, 0.6 * cm))
story.append(Paragraph("Complete A-Z Documentation", COVER_LINE))
story.append(Spacer(1, 4 * cm))
story.append(Paragraph(f"Version 0.6 &middot; {date.today().isoformat()}", COVER_LINE))
story.append(PageBreak())

# ===== Table of Contents =====
story.append(Paragraph("Table of Contents", H1))
story.append(hr())
toc_entries = [
    "1. Project Overview",
    "2. System Architecture",
    "3. Technology Stack",
    "4. Project Structure",
    "5. Backend Reference",
    "6. Frontend &mdash; Streamlit MVP",
    "7. Frontend &mdash; Voice App (React)",
    "8. Voice Interaction Pipeline",
    "9. API Reference",
    "10. Setup &amp; Installation",
    "11. Environment Variables",
    "12. Project Journey (Phases 1-6)",
    "13. Troubleshooting Notes",
    "14. Future Improvements",
    "15. File Inventory",
]
for entry in toc_entries:
    story.append(Paragraph(entry, TOC_ITEM))
story.append(PageBreak())

# ===== 1. Overview =====
story.append(Paragraph("1. Project Overview", H1))
story.append(hr())
story.append(Paragraph(
    "<b>HireSense AI</b> is a production-style AI interview simulator that helps "
    "candidates rehearse interviews with a personalized, voice-driven AI interviewer. "
    "Upload a resume, and the system generates tailored questions, conducts a spoken "
    "interview through an animated 3D orb, transcribes your answers in real time, and "
    "returns scored feedback with actionable improvement tips.",
    BODY,
))
story.append(Paragraph("Key capabilities", H3))
story += bullets([
    "<b>Resume parsing</b> &mdash; PDF in, structured text out (PyMuPDF).",
    "<b>Personalized question generation</b> &mdash; LLM crafts technical, behavioral, and experience-based questions tied to the candidate's actual projects and stack.",
    "<b>Voice-first conversation</b> &mdash; Siri-style 3D orb that speaks questions, listens to answers via the browser microphone, and reacts to audio amplitude in real time.",
    "<b>Speech-to-text</b> &mdash; OpenAI Whisper transcribes spoken answers.",
    "<b>Dual-signal evaluation</b> &mdash; LLM-graded score combined with sentence-embedding similarity against an LLM-generated reference answer.",
    "<b>Performance dashboard</b> &mdash; per-question scores, category breakdown, filler-word counts, overall summary.",
    "<b>Authentication-ready</b> &mdash; JWT + bcrypt user accounts already wired into the FastAPI backend.",
    "<b>Themed UI</b> &mdash; light/dark theme toggle, glassmorphism, bloom post-processing on the orb, animated particle field.",
])
story.append(Paragraph("Who it's for", H3))
story.append(Paragraph(
    "Job-seekers practising for technical and behavioral interviews, "
    "career coaches running mock-interview programs, and engineers prototyping "
    "voice-AI experiences with React + WebGL.",
    BODY,
))
story.append(PageBreak())

# ===== 2. Architecture =====
story.append(Paragraph("2. System Architecture", H1))
story.append(hr())
story.append(Paragraph(
    "The project is split into three top-level applications sharing one HTTP API:",
    BODY,
))
story += bullets([
    "<b>FastAPI backend</b> (port 8000) &mdash; stateless REST endpoints for resume parsing, question generation, evaluation, transcription, TTS, analytics, and auth. SQLite holds users (and, in future steps, interviews).",
    "<b>Streamlit MVP</b> (port 8501) &mdash; the original text-based interface for resume upload, typed answers, and dashboard. Useful for non-voice flows.",
    "<b>React voice-app</b> (port 5173) &mdash; the rich, voice-first experience with the 3D orb. Built on Vite + React + Three.js.",
])
story.append(Spacer(1, 0.3 * cm))
diagram = (
    "                      +-----------------------------+\n"
    "                      |  React voice-app (Vite)     |\n"
    "                      |  - Three.js orb (R3F)       |\n"
    "                      |  - Web Audio amplitude      |\n"
    "                      |  - MediaRecorder mic        |\n"
    "                      |  http://localhost:5173      |\n"
    "                      +--------------+--------------+\n"
    "                                     |\n"
    "  +------------------------+         |        +-----------------------+\n"
    "  | Streamlit MVP (legacy) |---------+--------|  FastAPI backend      |\n"
    "  | http://localhost:8501  |   HTTP / JSON    |  http://localhost:8000|\n"
    "  +------------------------+                  |   - /resume/upload    |\n"
    "                                              |   - /interview/*      |\n"
    "                                              |   - /audio/transcribe |\n"
    "                                              |   - /voice/tts        |\n"
    "                                              |   - /analytics/summary|\n"
    "                                              |   - /auth/*           |\n"
    "                                              +----------+------------+\n"
    "                                                         |\n"
    "                +----------------------------------------+\n"
    "                |                       |                     |\n"
    "          OpenAI APIs           sentence-transformers     SQLite\n"
    "      (chat, TTS, Whisper)     (embeddings: similarity)  (users.db)\n"
)
story.append(code_block(diagram))
story.append(Paragraph("Design principles", H3))
story += bullets([
    "<b>Separation of concerns</b> &mdash; each backend module has one job (route / service / model).",
    "<b>Composable, stateless endpoints</b> &mdash; the conversation loop is built in the client; servers just answer one question at a time.",
    "<b>Swappable adapters</b> &mdash; OpenAI can be replaced with any LLM/TTS provider by editing one file (<font face='Courier'>llm_service.py</font> or <font face='Courier'>tts_service.py</font>).",
    "<b>Theme-driven UI</b> &mdash; CSS variables drive colors so dark/light themes share one component tree.",
])
story.append(PageBreak())

# ===== 3. Tech Stack =====
story.append(Paragraph("3. Technology Stack", H1))
story.append(hr())

stack_rows = [
    ["Layer", "Technology", "Purpose"],
    ["Backend", "Python 3.13", "Runtime"],
    ["Backend", "FastAPI 0.115", "Web framework, OpenAPI docs"],
    ["Backend", "Uvicorn", "ASGI server (with --reload)"],
    ["Backend", "Pydantic v2 + Settings", "Schemas + env config"],
    ["Backend", "SQLAlchemy 2.0", "ORM (SQLite)"],
    ["Backend", "PyMuPDF 1.27", "PDF text extraction"],
    ["Backend", "OpenAI SDK 1.91", "GPT-4o-mini, TTS-1-HD, Whisper"],
    ["Backend", "sentence-transformers 5.3", "Embeddings (all-MiniLM-L6-v2)"],
    ["Backend", "python-jose, bcrypt", "JWT + password hashing"],
    ["Backend", "python-multipart", "File upload form support"],
    ["Database", "SQLite", "Local file at backend/data/hiresense.db"],
    ["Frontend", "Streamlit 1.56", "Legacy MVP UI"],
    ["Frontend", "React 18 + Vite 5", "Voice-app UI"],
    ["Frontend", "TypeScript 5.6", "Static types"],
    ["Frontend", "three 0.169 + R3F 8.17", "3D scene, custom shaders"],
    ["Frontend", "@react-three/drei", "Helpers"],
    ["Frontend", "@react-three/postprocessing", "Bloom effect for orb glow"],
    ["AI", "GPT-4o-mini", "Question generation, evaluation, ideal answers"],
    ["AI", "tts-1-hd", "High-quality text-to-speech"],
    ["AI", "whisper-1", "Speech-to-text"],
    ["AI", "all-MiniLM-L6-v2", "Local embeddings for similarity"],
]
story.append(make_table(
    stack_rows,
    col_widths=[2.5 * cm, 4.2 * cm, 9.8 * cm],
))
story.append(PageBreak())

# ===== 4. Project Structure =====
story.append(Paragraph("4. Project Structure", H1))
story.append(hr())
tree = """AI Interview simulator/
|
+-- backend/
|   +-- app/
|   |   +-- main.py                  # FastAPI entry, routers, table creation
|   |   +-- config.py                # Pydantic Settings (env, defaults)
|   |   +-- db.py                    # SQLAlchemy engine + session
|   |   +-- api/
|   |   |   +-- deps.py              # get_current_user JWT dependency
|   |   |   +-- routes/
|   |   |       +-- auth.py
|   |   |       +-- resume.py
|   |   |       +-- interview.py
|   |   |       +-- evaluation.py
|   |   |       +-- transcribe.py
|   |   |       +-- tts.py
|   |   |       +-- analytics.py
|   |   +-- services/
|   |   |   +-- pdf_parser.py
|   |   |   +-- llm_service.py
|   |   |   +-- embedding_service.py
|   |   |   +-- question_service.py
|   |   |   +-- evaluation_service.py
|   |   |   +-- transcription_service.py
|   |   |   +-- tts_service.py
|   |   |   +-- auth_service.py
|   |   |   +-- analytics_service.py
|   |   +-- models/
|   |   |   +-- orm.py               # SQLAlchemy User model
|   |   |   +-- schemas.py           # Pydantic request/response shapes
|   |   +-- utils/
|   |       +-- prompts.py           # System + user prompt templates
|   +-- data/
|       +-- hiresense.db             # SQLite (auto-created)
|
+-- frontend/                        # Streamlit MVP
|   +-- app.py                       # Single-file Streamlit UI
|   +-- api_client.py                # HTTP wrappers
|   +-- requirements.txt
|
+-- voice-app/                       # React + Vite voice UI
|   +-- index.html
|   +-- package.json
|   +-- tsconfig.json
|   +-- vite.config.ts
|   +-- src/
|       +-- main.tsx                 # React mount
|       +-- App.tsx                  # State machine, conversation loop
|       +-- Orb.tsx                  # 3D shader orb
|       +-- api.ts                   # Typed HTTP wrappers
|       +-- types.ts                 # Shared shapes
|       +-- theme.ts                 # Theme hook
|       +-- index.css                # Theme tokens + glassmorphism
|       +-- useAudioAmplitude.ts     # Web Audio analyser hook
|       +-- useMicCapture.ts         # MediaRecorder hook
|       +-- components/
|           +-- TopNav.tsx
|           +-- SettingsPanel.tsx
|           +-- Particles.tsx        # 3D background sparkles
|
+-- .env                             # Real secrets (gitignored)
+-- .env.example                     # Template
+-- .gitignore
"""
story.append(code_block(tree))
story.append(PageBreak())

# ===== 5. Backend Reference =====
story.append(Paragraph("5. Backend Reference", H1))
story.append(hr())

story.append(Paragraph("5.1 Configuration (config.py)", H2))
story.append(Paragraph(
    "All runtime config is driven by environment variables, with safe defaults. "
    "Pydantic Settings reads <font face='Courier'>.env</font> at the project root and "
    "real OS env vars take precedence.",
    BODY,
))
config_table = [
    ["Field", "Default", "Description"],
    ["app_name", "HireSense AI", "Display name"],
    ["openai_api_key", "(empty)", "Required for LLM/TTS/Whisper calls"],
    ["upload_dir", "data/uploads", "Optional PDF storage"],
    ["max_pdf_size_mb", "10", "Resume size cap"],
    ["database_url", "sqlite:///./data/hiresense.db", "SQLAlchemy URL"],
    ["jwt_secret", "dev-secret-change-me-in-production", "HMAC secret for JWT"],
    ["jwt_expire_minutes", "10080 (1 week)", "Token lifetime"],
]
story.append(make_table(config_table, col_widths=[4 * cm, 5 * cm, 7.5 * cm]))

story.append(Paragraph("5.2 Database (db.py + models/orm.py)", H2))
story.append(Paragraph(
    "SQLAlchemy 2.0 with SQLite. The DB file is created on first start; "
    "<font face='Courier'>Base.metadata.create_all()</font> auto-builds tables.",
    BODY,
))
story.append(Paragraph("Current tables", H3))
story += bullets([
    "<b>users</b> &mdash; id, username (unique), password_hash, created_at",
])
story.append(Paragraph(
    "Future migrations will add <i>interviews</i>, <i>questions</i>, and <i>answers</i> "
    "tables for persistence and history.",
    MUTED_S,
))

story.append(Paragraph("5.3 Authentication (auth_service.py + api/deps.py)", H2))
story.append(Paragraph(
    "Direct <font face='Courier'>bcrypt</font> hashing (we deliberately avoided "
    "<font face='Courier'>passlib</font> because of a known incompatibility with "
    "modern bcrypt). JWTs are signed with HS256 using <font face='Courier'>python-jose</font>.",
    BODY,
))
story += bullets([
    "<font face='Courier'>hash_password(plain) -&gt; str</font>",
    "<font face='Courier'>verify_password(plain, hashed) -&gt; bool</font>",
    "<font face='Courier'>create_access_token(user_id, username) -&gt; str</font>",
    "<font face='Courier'>decode_token(token) -&gt; dict</font>",
    "<font face='Courier'>get_current_user(token, db)</font> &mdash; FastAPI dependency",
])

story.append(Paragraph("5.4 Services", H2))
svc_rows = [
    ["Service", "Purpose"],
    ["pdf_parser", "Bytes &rarr; text via PyMuPDF (fitz.open(stream=..., filetype='pdf'))"],
    ["llm_service", "Generic chat-completion wrapper, JSON-mode by default"],
    ["embedding_service", "Lazy-loaded MiniLM model, RMS cosine similarity in [0..1]"],
    ["question_service", "Builds prompt + parses LLM JSON into Question[]"],
    ["evaluation_service", "Two-pass: generate ideal answer &rarr; compute similarity &rarr; LLM scores"],
    ["transcription_service", "Whisper API wrapper accepting raw audio bytes"],
    ["tts_service", "TTS-1-HD wrapper that returns MP3 bytes"],
    ["auth_service", "Bcrypt + JWT helpers (see 5.3)"],
    ["analytics_service", "Pure-Python text analysis (filler word counts, RMS, etc.)"],
]
story.append(make_table(svc_rows, col_widths=[4 * cm, 12.5 * cm]))

story.append(Paragraph("5.5 API Routes", H2))
story.append(Paragraph(
    "Every router lives under <font face='Courier'>app/api/routes/</font> and is "
    "registered in <font face='Courier'>main.py</font>. Routers are thin: validation + "
    "service call + Pydantic-shaped response.",
    BODY,
))
route_rows = [
    ["Method", "Path", "Purpose"],
    ["POST", "/resume/upload", "Multipart PDF in &rarr; extracted text out"],
    ["POST", "/interview/questions", "Resume text in &rarr; personalized questions out"],
    ["POST", "/interview/evaluate", "Question + answer + resume &rarr; score, strengths, tips"],
    ["POST", "/audio/transcribe", "Multipart audio &rarr; transcript text"],
    ["POST", "/voice/tts", "Text in &rarr; MP3 bytes (audio/mpeg)"],
    ["POST", "/analytics/summary", "Aggregated answers &rarr; dashboard JSON"],
    ["POST", "/auth/register", "Create new user"],
    ["POST", "/auth/login", "OAuth2-style form &rarr; JWT"],
    ["GET", "/auth/me", "Current user from Bearer token"],
    ["GET", "/health", "Liveness probe"],
]
story.append(make_table(route_rows, col_widths=[2 * cm, 5 * cm, 9.5 * cm]))
story.append(PageBreak())

# ===== 6. Streamlit Frontend =====
story.append(Paragraph("6. Frontend &mdash; Streamlit MVP", H1))
story.append(hr())
story.append(Paragraph(
    "The original UI built during Phases 1-4. Two files only: <font face='Courier'>app.py</font> "
    "(UI) and <font face='Courier'>api_client.py</font> (HTTP). Uses session state to persist "
    "resume text, questions, evaluations, and dashboard across reruns.",
    BODY,
))
story.append(Paragraph("Flow", H3))
story += bullets([
    "Sidebar holds backend URL, question count, and a Login/Register form.",
    "Main column: Upload PDF &rarr; Extract text &rarr; Generate questions &rarr; type-or-record answers &rarr; Evaluate &rarr; Generate dashboard.",
    "Each evaluated answer shows a colored score, strengths and improvements, and an expandable reference answer.",
    "Final dashboard surfaces overall score, per-category metrics, per-question table, and filler-word breakdown.",
])
story.append(Paragraph("Status", H3))
story.append(Paragraph(
    "The Streamlit app remains useful for typed-flow practice. The voice experience has graduated to the React app described next.",
    BODY,
))
story.append(PageBreak())

# ===== 7. Voice App =====
story.append(Paragraph("7. Frontend &mdash; Voice App (React)", H1))
story.append(hr())
story.append(Paragraph("Component map", H2))
comp_rows = [
    ["File", "Responsibility"],
    ["App.tsx", "Top-level state machine + conversation loop"],
    ["Orb.tsx", "Custom-shader iridescent 3D orb with idle / speaking / listening states"],
    ["components/TopNav.tsx", "Brand mark + theme toggle + settings button"],
    ["components/SettingsPanel.tsx", "Sliding drawer: theme, voice, # questions"],
    ["components/Particles.tsx", "GPU-cheap 3D point cloud around the orb"],
    ["useAudioAmplitude.ts", "Lazy AudioContext + AnalyserNode &rarr; amplitude ref"],
    ["useMicCapture.ts", "MediaRecorder lifecycle + permission handling"],
    ["theme.ts", "Persists theme to localStorage, sets data-theme on <html>"],
    ["api.ts", "Typed wrappers for every backend endpoint"],
    ["types.ts", "Shared shapes (Question, Answer, EvaluationResult, Settings)"],
    ["index.css", "CSS-variable theme tokens + glassmorphism + animations"],
]
story.append(make_table(comp_rows, col_widths=[5.5 * cm, 11 * cm]))

story.append(Paragraph("State machine", H2))
story.append(code_block(
    "Phase = 'setup' | 'loading' | 'speaking' | 'listening' | 'transcribing' | 'complete'\n\n"
    "Transitions:\n"
    "  setup       --upload PDF-->     setup (with resume loaded)\n"
    "  setup       --click Begin-->    speaking (intro)\n"
    "  speaking    --audio.onended-->  listening | speaking | complete\n"
    "  listening   --click Done-->     transcribing\n"
    "  transcribing-->                 speaking (next Q) | complete\n"
    "  complete    --click Reset-->    setup\n"
))

story.append(Paragraph("The orb shader", H2))
story.append(Paragraph(
    "An <font face='Courier'>IcosahedronGeometry(1, 64)</font> driven by a custom "
    "<font face='Courier'>ShaderMaterial</font>. The vertex shader displaces each vertex "
    "along its normal using two layers of 3D simplex noise; the fragment shader mixes three "
    "iridescent colors based on position and time, with a fresnel rim glow. State changes "
    "smoothly lerp <font face='Courier'>uNoiseAmp</font>, <font face='Courier'>uNoiseFreq</font>, "
    "and <font face='Courier'>uGlow</font> uniforms while the AnalyserNode adds an "
    "instant amplitude boost during speaking, so the orb literally pulses with the voice.",
    BODY,
))
story.append(Paragraph("Theme system", H2))
story.append(Paragraph(
    "Two themes share one set of components via CSS variables. <font face='Courier'>theme.ts</font> "
    "writes a <font face='Courier'>data-theme</font> attribute on <font face='Courier'>&lt;html&gt;</font>; "
    "selectors in <font face='Courier'>index.css</font> swap the entire palette in 0.35s.",
    BODY,
))
story.append(PageBreak())

# ===== 8. Voice Pipeline =====
story.append(Paragraph("8. Voice Interaction Pipeline", H1))
story.append(hr())
story.append(Paragraph("Outgoing (TTS &rarr; speaker &rarr; orb)", H2))
story.append(code_block(
    "speak(text)\n"
    "  await prepare(audioEl)         # lazy AudioContext, resume on user gesture\n"
    "  blob = await api.tts(text)     # POST /voice/tts -> audio/mpeg (MP3)\n"
    "  audioEl.src = URL.createObjectURL(blob)\n"
    "  await audioEl.play()           # MediaElementSource -> AnalyserNode -> destination\n"
    "  -- AnalyserNode reads amplitude every frame -> orb shader uniforms\n"
    "  audioEl.onended = () => transition to 'listening'\n"
))
story.append(Paragraph("Incoming (mic &rarr; Whisper &rarr; text)", H2))
story.append(code_block(
    "listening phase\n"
    "  mic.startRecording()\n"
    "    -- new MediaRecorder(stream, { mimeType: 'audio/webm' })\n"
    "    -- ondataavailable -> chunks[]\n"
    "  user clicks 'Done'\n"
    "  blob = await mic.stopRecording()\n"
    "  text = await api.transcribeAudio(blob)\n"
    "  evaluation fires in background (no await)\n"
    "  ask next question or finish\n"
))
story.append(PageBreak())

# ===== 9. API Reference =====
story.append(Paragraph("9. API Reference", H1))
story.append(hr())

def endpoint(title, method, path, body, resp):
    parts = [Paragraph(title, H3)]
    parts.append(Paragraph(f"<b>{method}</b> &nbsp; <font face='Courier'>{path}</font>", BODY))
    if body:
        parts.append(Paragraph("Request body", MUTED_S))
        parts.append(code_block(body))
    if resp:
        parts.append(Paragraph("Response", MUTED_S))
        parts.append(code_block(resp))
    return parts

story += endpoint(
    "Resume upload", "POST", "/resume/upload",
    "multipart/form-data\n  file: <PDF binary>",
    '{\n  "filename": "alice.pdf",\n  "text_length": 597,\n  "text_preview": "Alice Johnson...",\n  "extracted_text": "..."\n}',
)
story += endpoint(
    "Generate questions", "POST", "/interview/questions",
    '{\n  "resume_text": "...",\n  "num_questions": 5\n}',
    '{\n  "questions": [\n    {\n      "id": 1,\n      "category": "technical",\n      "question": "...",\n      "rationale": "..."\n    }\n  ]\n}',
)
story += endpoint(
    "Evaluate answer", "POST", "/interview/evaluate",
    '{\n  "question": "...",\n  "user_answer": "...",\n  "resume_text": "..."\n}',
    '{\n  "score": 8.0,\n  "similarity": 0.66,\n  "strengths": ["..."],\n  "improvements": ["..."],\n  "summary": "...",\n  "ideal_answer_preview": "..."\n}',
)
story += endpoint(
    "Transcribe audio", "POST", "/audio/transcribe",
    "multipart/form-data\n  file: <audio: webm|mp4|wav|mp3|...>",
    '{\n  "text": "transcribed answer...",\n  "filename": "answer.webm"\n}',
)
story += endpoint(
    "Text to speech", "POST", "/voice/tts",
    '{\n  "text": "Hello, let\'s begin.",\n  "voice": "nova"\n}',
    "(binary)\n  Content-Type: audio/mpeg\n  Body: MP3 audio bytes",
)
story += endpoint(
    "Dashboard summary", "POST", "/analytics/summary",
    '{\n  "answers": [\n    {\n      "question_id": 1,\n      "category": "technical",\n      "question": "...",\n      "answer": "...",\n      "score": 8.0,\n      "similarity": 0.66\n    }\n  ]\n}',
    '{\n  "total_answers": 5,\n  "average_score": 7.6,\n  "highest_score": 9.0,\n  "lowest_score": 6.0,\n  "total_filler_words": 3,\n  "category_breakdown": [...],\n  "per_answer": [...]\n}',
)
story += endpoint(
    "Register", "POST", "/auth/register",
    '{\n  "username": "alice",\n  "password": "test1234"\n}',
    '{\n  "id": 1,\n  "username": "alice",\n  "created_at": "..."\n}',
)
story += endpoint(
    "Login", "POST", "/auth/login",
    "application/x-www-form-urlencoded\n  username=alice&password=test1234",
    '{\n  "access_token": "eyJ...",\n  "token_type": "bearer"\n}',
)
story += endpoint(
    "Me", "GET", "/auth/me",
    "Header: Authorization: Bearer <token>",
    '{\n  "id": 1,\n  "username": "alice",\n  "created_at": "..."\n}',
)
story.append(PageBreak())

# ===== 10. Setup =====
story.append(Paragraph("10. Setup &amp; Installation", H1))
story.append(hr())
story.append(Paragraph("Prerequisites", H3))
story += bullets([
    "Python 3.10+ (tested on 3.13)",
    "Node.js 18+ (tested on 22)",
    "An OpenAI API key with credits",
])
story.append(Paragraph("Backend", H3))
story.append(code_block(
    "cd backend\n"
    "python -m pip install -r requirements.txt   # or install per-package\n"
    "# (one-time deps if missing:)\n"
    "python -m pip install fastapi uvicorn python-multipart pydantic pydantic-settings\n"
    "python -m pip install pymupdf openai sentence-transformers httpx\n"
    "python -m pip install sqlalchemy bcrypt 'python-jose[cryptography]'\n"
    "\n"
    "python -m uvicorn app.main:app --reload --port 8000\n"
))
story.append(Paragraph("Streamlit MVP", H3))
story.append(code_block(
    "cd frontend\n"
    "python -m pip install -r requirements.txt   # streamlit, requests\n"
    "python -m streamlit run app.py              # opens http://localhost:8501\n"
))
story.append(Paragraph("Voice app", H3))
story.append(code_block(
    "cd voice-app\n"
    "npm install\n"
    "npm run dev                                 # opens http://localhost:5173\n"
))
story.append(Paragraph("First-time .env", H3))
story.append(code_block(
    "# Project root: .env\n"
    "OPENAI_API_KEY=sk-...\n"
    "JWT_SECRET=<generate with: python -c \"import secrets;print(secrets.token_urlsafe(48))\">\n"
    "JWT_EXPIRE_MINUTES=10080\n"
    "DATABASE_URL=sqlite:///./data/hiresense.db\n"
))
story.append(PageBreak())

# ===== 11. Env Vars =====
story.append(Paragraph("11. Environment Variables", H1))
story.append(hr())
env_rows = [
    ["Name", "Required", "Purpose"],
    ["OPENAI_API_KEY", "yes", "Used for chat, TTS, and Whisper"],
    ["JWT_SECRET", "yes (in prod)", "HMAC key for JWT signing"],
    ["JWT_EXPIRE_MINUTES", "no", "Token lifetime (default: 10080 = 1 week)"],
    ["DATABASE_URL", "no", "SQLAlchemy URL (default: SQLite file)"],
    ["APP_NAME", "no", "Display name in /docs and root response"],
    ["UPLOAD_DIR", "no", "Optional disk path for resume uploads"],
    ["MAX_PDF_SIZE_MB", "no", "Resume size cap (default 10)"],
    ["VITE_BACKEND_URL", "no", "Voice-app override (default http://127.0.0.1:8000)"],
]
story.append(make_table(env_rows, col_widths=[4.5 * cm, 3 * cm, 9 * cm]))
story.append(PageBreak())

# ===== 12. Project Journey =====
story.append(Paragraph("12. Project Journey (Phases 1-6)", H1))
story.append(hr())
story.append(Paragraph(
    "The product was built incrementally; each phase shipped a working end-to-end slice.",
    BODY,
))
phases = [
    ("Phase 1 &mdash; Working MVP",
     "PDF upload, text extraction, personalized question generation. Streamlit UI displays a list of questions with category badges and rationale tooltips."),
    ("Phase 2 &mdash; Answer Evaluation",
     "Per-answer scoring via two LLM calls (ideal-answer generation + scored review) plus sentence-transformer cosine similarity. Strengths and tips are surfaced inline; an overall average appears at the bottom."),
    ("Phase 3 &mdash; Voice Input",
     "OpenAI Whisper integration. Streamlit audio_input widget records, sends to /audio/transcribe, populates the answer textarea. Reuses the existing evaluation pipeline."),
    ("Phase 4 &mdash; Feedback Dashboard",
     "Aggregate analytics endpoint computes overall score, category breakdown, filler-word counts, and per-question stats. Streamlit shows polished metrics, color-coded per-category cards, and an expandable filler-word breakdown."),
    ("Phase 5 &mdash; Persistence + Auth (foundation)",
     "SQLAlchemy + SQLite + User model. Bcrypt + JWT auth (we replaced the abandoned passlib library with bcrypt-direct calls after a 4.x compatibility issue). Streamlit and FastAPI both gain login/register flows."),
    ("Phase 6 &mdash; Voice-First Conversational UX",
     "Brand-new React + Vite app with a Three.js shader orb. AnalyserNode-driven shader pulses with the voice. The orb introduces itself, asks each personalized question via TTS, listens via the browser mic, transcribes, evaluates in the background, and shows a polished summary at the end. Light/dark theme toggle, settings drawer, bloom post-processing, particle field."),
]
for title, body in phases:
    story.append(Paragraph(title, H3))
    story.append(Paragraph(body, BODY))
story.append(PageBreak())

# ===== 13. Troubleshooting =====
story.append(Paragraph("13. Troubleshooting Notes", H1))
story.append(hr())
trouble = [
    ["Symptom", "Root cause + fix"],
    ["bcrypt password length error at startup",
     "passlib 1.7.4 is unmaintained and breaks with bcrypt &ge; 4.0. Use bcrypt directly (already in auth_service.py) and uninstall passlib."],
    ["ModuleNotFoundError: fitz",
     "Install with `pip install pymupdf` (the import name is `fitz`)."],
    ["AttributeError: streamlit has no attribute audio_input",
     "Upgrade Streamlit to >= 1.31."],
    ["preview_screenshot times out on WebGL",
     "Known with heavy 3D pages; verify rendering with preview_eval/inspect instead."],
    ["AudioContext suspended / no sound on click",
     "Browsers require a user gesture; call ctx.resume() inside the click handler (already done in useAudioAmplitude.ts)."],
    ["createMediaElementSource called twice",
     "Only call once per audio element; the hook caches the source on the ref."],
    ["OPENAI_API_KEY ignored from .env",
     "Pydantic Settings prefers OS env vars over .env. If your shell exports the key, the .env value is overridden."],
    ["CORS errors from voice-app to backend",
     "Backend allows all origins by default. Tighten before production."],
]
story.append(make_table(trouble, col_widths=[5.5 * cm, 11 * cm]))
story.append(PageBreak())

# ===== 14. Future =====
story.append(Paragraph("14. Future Improvements", H1))
story.append(hr())
story += bullets([
    "<b>Persist interviews</b> to the existing DB (interviews / questions / answers tables) so users can revisit past sessions.",
    "<b>History page</b> in the React voice-app: list past interviews with score, date, top tip.",
    "<b>Progress charts</b>: line chart of overall score over time, radar of category breakdown.",
    "<b>Conversational verbal feedback</b>: orb verbally summarizes between questions instead of (or alongside) the text card.",
    "<b>Re-record button</b>: while listening, allow scrap-and-restart of the current answer.",
    "<b>Streaming TTS / Whisper</b>: WebSockets for sub-second response feel (and amplitude that follows partial audio).",
    "<b>ElevenLabs adapter</b>: drop-in TTS provider with premium voices.",
    "<b>RAG over a job description</b>: pre-load a JD and have the interviewer ask role-specific questions.",
    "<b>Vector store of past answers</b>: catch repeat phrases or recycled stories across sessions.",
    "<b>Tighten CORS, add rate limiting, deploy</b>: production hardening before public exposure.",
])
story.append(PageBreak())

# ===== 15. File Inventory =====
story.append(Paragraph("15. File Inventory", H1))
story.append(hr())
story.append(Paragraph(
    "Roughly 35 source files across three apps. Backend ~14 Python modules. "
    "React voice-app ~12 .ts/.tsx files (App, Orb, three components, two hooks, theme, "
    "api, types, css). Streamlit MVP is two files. Plus configuration "
    "(.env, .gitignore, package.json, tsconfig.json, vite.config.ts) and this documentation.",
    BODY,
))
story.append(Paragraph(
    "All source is meant to be readable end-to-end &mdash; no autogenerated mountains. "
    "Each file has one job, and the boundaries between layers (route &rarr; service &rarr; "
    "model) are kept clean. Voice-app components are small enough to review in a single sitting.",
    BODY,
))

story.append(Spacer(1, 1.5 * cm))
story.append(Paragraph(
    "<i>End of documentation.</i>",
    ParagraphStyle("End", parent=BODY, alignment=TA_CENTER, textColor=MUTED, fontSize=10),
))


# ---------- Build ----------
doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    leftMargin=2 * cm,
    rightMargin=2 * cm,
    topMargin=1.7 * cm,
    bottomMargin=2 * cm,
    title="HireSense AI — Documentation",
    author="HireSense AI",
    subject="Complete A-Z documentation of the HireSense AI Intelligent Interview Simulator project",
)


def first_page(canv, doc):
    cover_decor(canv, doc)
    page_decor(canv, doc)


def later_pages(canv, doc):
    page_decor(canv, doc)


doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)
print(f"Wrote: {OUTPUT}")
