# ClassPulse — Real-Time YouTube Live Classroom Polling & Analytics

ClassPulse is a full-stack real-time engagement platform built for teachers conducting live classes on YouTube. It connects to YouTube Live Chat via the **YouTube Data API v3**, extracts valid poll votes from student comments using a modular detection engine, and broadcasts live vote analytics and leaderboards to the teacher dashboard over **WebSockets**.

**Live Demo:** [class-pulse-flame.vercel.app](https://class-pulse-flame.vercel.app)

---

## Problem Statement

Teachers running live classes on YouTube often have dozens or hundreds of students replying to questions in a fast-moving chat feed. Manually counting answers, tracking participation, and running quick comprehension checks during a stream is slow and disrupts teaching flow.

## Solution

ClassPulse automates live classroom polling directly on top of YouTube Live Chat:

1. **Stream Ingestion:** Accepts a YouTube Live URL or video ID, resolves the active `liveChatId`, and polls incoming messages via YouTube Data API v3.
2. **Comment Vote Parsing:** A modular `BaseVoteDetector` (`RegexVoteDetector` with an extensible `AIVoteDetector` hook) filters noise and extracts votes from both concise (`A`, `2)`, `aaa`) and natural-language (`"Option B"`, `"I choose C"`, `"Answer is D"`) student replies while preventing duplicate votes per student.
3. **Real-Time Broadcasting:** FastAPI WebSockets push live vote counts, engagement metrics, leaderboards, and chat feeds to a React + TypeScript dashboard without page refreshes.

---

## Features

- **YouTube Live Chat Integration:** Connects via YouTube Data API v3 (`liveStreamingDetails` & `/liveChat/messages`) using video URLs or IDs.
- **Interactive Poll Lifecycle:** Create, edit, start, pause, resume, reset, and end polls with 2–6 options, optional correct answers, and configurable countdown timers.
- **Natural-Language Vote Detection:** Recognizes single letters/numbers (`A`, `B`, `1`, `2)`), repeated letters (`aaa`, `BBB`), prefixed answers (`Option A`, `Ans: C`), and conversational responses (`I choose B`, `I think C is correct`).
- **Real-Time Analytics & Charts:** Live Chart.js Bar and Doughnut visualizations, active participant tracking, attendance (`#present`), and leaderboard scoring (participation credit for opinion polls; correctness scoring for graded polls).
- **CSV Reporting:** Export poll results, attendance records, leaderboards, and quiz summaries as CSV files.
- **Dual Database Support:** Async SQLAlchemy supporting SQLite for local development and PostgreSQL (`asyncpg`) for production.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.10+, FastAPI, Async SQLAlchemy, Pydantic, WebSockets, `httpx`, Uvicorn, Pytest |
| **Frontend** | React, TypeScript, Vite, Tailwind CSS, Chart.js (`react-chartjs-2`), Zustand, TanStack React Query |
| **Database** | SQLite (`aiosqlite`) locally; PostgreSQL (`asyncpg`) in production |
| **External API** | YouTube Data API v3 |
| **Deployment & CI** | Vercel (Frontend), Render / Procfile (Backend), GitHub Actions |

---

## Architecture

```mermaid
flowchart TD
    YT["YouTube Live Stream Chat"] --> API["YouTube Data API v3"]
    API --> Poller["FastAPI Chat Poller (backend/app/connectors/youtube.py)"]
    Poller --> Detector["Vote Detection Engine (backend/app/services/vote_detector.py)"]
    Detector --> DB["Async SQLAlchemy (SQLite / PostgreSQL)"]
    Detector --> WS["WebSocket Connection Manager (backend/app/websocket/manager.py)"]
    WS --> UI["Teacher Dashboard (React + TypeScript + Chart.js)"]
```

---

## Project Structure

```text
ClassPulse/
├── .github/workflows/
│   └── ci.yml                        # Automated backend pytest workflow
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI entrypoint, routers, SPA static serving
│   │   ├── database.py               # Async SQLAlchemy engine & session setup
│   │   ├── connectors/
│   │   │   ├── base.py               # Abstract chat connector interface
│   │   │   └── youtube.py            # YouTube Data API v3 live chat connector
│   │   ├── models/models.py          # ORM models (sessions, polls, votes, attendance)
│   │   ├── schemas/schemas.py        # Pydantic request/response schemas
│   │   ├── routers/                  # REST endpoints (sessions, polls, quiz, attendance, leaderboard, analytics, reports, settings, activity)
│   │   ├── services/
│   │   │   ├── chat_processor.py     # Incoming message pipeline
│   │   │   ├── polling.py            # Background live chat polling service
│   │   │   └── vote_detector.py      # BaseVoteDetector, RegexVoteDetector, AIVoteDetector
│   │   └── websocket/manager.py      # WebSocket room & broadcast manager
│   ├── tests/
│   │   └── test_vote_detector.py     # Pytest unit tests for vote detection
│   ├── .env.example
│   ├── pytest.ini
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/               # Header, Layout, Sidebar, LiveChatFeed, PollChart
│   │   ├── hooks/useWebSocket.ts
│   │   ├── pages/                    # Dashboard, PollsPage, ReportsPage
│   │   ├── services/                 # REST API & WebSocket clients
│   │   ├── store/                    # Zustand state management
│   │   └── types/
│   ├── package.json
│   └── vite.config.ts
├── .env.example
├── LICENSE
├── Procfile
├── render.yaml
├── vercel.json
├── start.bat
└── start.sh
```

---

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- A YouTube Data API v3 key from [Google Cloud Console](https://console.cloud.google.com/)

### 1. Backend Setup

```bash
cd backend
python -m venv venv
# Windows: .\venv\Scripts\activate
# Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
cd frontend
npm install
```

---

## Configuration

Copy `.env.example` to `.env` (in the repo root or `backend/.env`) and set your values:

| Variable | Default | Description |
|---|---|---|
| `PORT` | `8000` | Backend HTTP/WebSocket port |
| `DATABASE_URL` | `sqlite+aiosqlite:///./classpulse.db` | Async SQLAlchemy database URL (SQLite or `postgresql+asyncpg://...`) |
| `YOUTUBE_API_KEY` | *(required for live streams)* | YouTube Data API v3 key (can also be configured in the dashboard Settings UI) |
| `VITE_API_URL` | `http://localhost:8000` | Backend API base URL used by the Vite frontend |

---

## Usage

### Run Locally

```bash
# Terminal 1 — Backend (http://localhost:8000)
cd backend
python run.py

# Terminal 2 — Frontend (http://localhost:5173)
cd frontend
npm run dev
```

Or use the convenience scripts: `start.bat` (Windows) or `./start.sh` (Linux/macOS).

### Run Automated Tests

```bash
cd backend
python -m pytest
```

### Health Check

```bash
curl http://localhost:8000/api/health
```

```json
{"status": "healthy", "service": "ClassPulse API"}
```

---

## Deployment & Demo

- **Live Frontend:** [https://class-pulse-flame.vercel.app](https://class-pulse-flame.vercel.app)
- **Unified Production Build (Render):** Configured via `render.yaml`, which builds `frontend/dist` and serves both the API and SPA through FastAPI (`backend/app/main.py`).

---

## Current Project Status

- **Live & Functional:** Core YouTube Live Chat polling, regex vote detection, live WebSocket poll broadcasting, leaderboard scoring, and CSV export are implemented and deployed.
- **Automated Testing:** Unit tests for the vote detection engine run via `pytest` and GitHub Actions CI.

---

## Future Improvements

- Add integration tests for FastAPI poll/session endpoints and WebSocket broadcasting using an in-memory SQLite test database.
- Implement an optional LLM-backed classifier inside `AIVoteDetector` for free-form open-ended student responses.
- Add teacher authentication / multi-tenant session isolation for public multi-instructor deployments.
- Add dashboard screenshots and a short live stream walkthrough GIF.

---

## Contributing

Issues and pull requests are welcome. Please run `python -m pytest` inside `backend/` before submitting changes.

---

## License

This project is licensed under the [MIT License](LICENSE).
