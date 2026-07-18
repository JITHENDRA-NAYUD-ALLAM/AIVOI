# AI-First CRM — HCP Module

A production-ready **Log HCP Interaction** application for pharmaceutical field representatives. Built with React, Redux Toolkit, Material UI, FastAPI, MySQL, and **LangGraph** with Groq LLM integration.

![Tech Stack](https://img.shields.io/badge/React-18-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green) ![LangGraph](https://img.shields.io/badge/LangGraph-0.2-purple) ![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)

## Features

- **Structured Form** — Log HCP interactions with full detail (HCP, type, date/time, attendees, topics, materials, samples, sentiment, outcomes)
- **AI Chat Panel** — Log interactions via natural language conversation
- **LangGraph Agent** — Autonomous tool selection across 6 AI tools:
  1. **Log Interaction** — Extract and save interaction from natural language
  2. **Edit Interaction** — Modify existing interactions via chat
  3. **Search HCP** — Find healthcare professionals and past interactions
  4. **Summarize Voice Notes** — Extract fields from voice transcripts
  5. **Generate Follow-up Actions** — AI-suggested next steps
  6. **Analyze Sentiment** — Detect Positive/Neutral/Negative sentiment
- **CRUD APIs** — Full REST API for HCPs and Interactions
- **Responsive UI** — Material UI design matching assignment specifications

## Project Structure

```
AIVOI/
├── frontend/                 # React + Redux + MUI
│   ├── src/
│   │   ├── api/              # Axios API client
│   │   ├── components/       # UI components
│   │   ├── pages/            # Page views
│   │   ├── store/            # Redux Toolkit slices
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── theme.js
│   ├── package.json
│   └── vite.config.js
├── backend/                  # FastAPI + LangGraph
│   ├── app/
│   │   ├── agent/            # LangGraph agent & tools
│   │   ├── routers/          # API route handlers
│   │   ├── config.py
│   │   ├── crud.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── requirements.txt
│   └── seed.py
├── schema.sql                # MySQL schema + seed data
├── docker-compose.yml        # MySQL container
├── .env.example
└── README.md
```

## Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **MySQL** 8.0+ (or Docker)
- **Groq API Key** — Get one at [console.groq.com](https://console.groq.com)

## Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd AIVOI
```

### 2. Start MySQL

**Option A — Docker (recommended):**

```bash
docker-compose up -d
```

**Option B — Local MySQL:**

```bash
mysql -u root -p < schema.sql
```

### 3. Configure environment

```bash
cp .env.example backend/.env
```

Edit `backend/.env` and set your Groq API key:

```env
GROQ_API_KEY=gsk_your_actual_key_here
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/hcp_crm
```

### 4. Set up the backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python seed.py
```

### 5. Set up the frontend

```bash
cd ../frontend
npm install
cp .env.example .env
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd backend
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
uvicorn app.main:app --reload --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

App: [http://localhost:5173](http://localhost:5173)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/hcps` | List/search HCPs |
| POST | `/api/hcps` | Create HCP |
| GET | `/api/interactions` | List/search interactions |
| POST | `/api/interactions` | Create interaction |
| PUT | `/api/interactions/{id}` | Update interaction |
| DELETE | `/api/interactions/{id}` | Delete interaction |
| POST | `/api/chat` | AI chat with LangGraph agent |
| POST | `/api/voice/summarize` | Summarize voice note |

## AI Chat Examples

Try these in the AI Assistant panel:

```
Met Dr. Sharma today, discussed Omniboost Phase III trial results, 
shared the product brochure, positive sentiment, agreed to follow up in 2 weeks
```

```
Search for Dr. Priya Mehta
```

```
Analyze sentiment: The doctor was very enthusiastic about the new treatment protocol
```

```
Generate follow-up actions for this interaction
```

```
Summarize this voice note: Had a great meeting with Dr Kumar about the neurology portfolio...
```

## LangGraph Architecture

The AI agent uses a **StateGraph** with:

- **Agent Node** — Groq LLM (`llama-3.3-70b-versatile`) decides which tool to invoke
- **Tool Node** — Executes the selected tool and returns results
- **Conditional Edge** — Loops back to agent if more tools needed, otherwise ends

```
User Message → Agent (LLM) → Tool Selection → Tool Execution → Agent Response → User
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Redux Toolkit, Material UI, Axios, Vite |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | MySQL 8.0 |
| AI | LangGraph, LangChain, Groq (llama-3.3-70b-versatile) |
| Font | Google Inter |

## Video Demo Checklist

For your submission video (10–15 min), demonstrate:

1. Frontend walkthrough — form fields, HCP search, sentiment, materials
2. All 6 LangGraph tools working via AI chat
3. Voice note summarization
4. Save/update interaction to MySQL
5. Code structure and folder walkthrough
6. Brief summary of architecture decisions

## Submission

- **GitHub**: Push frontend + backend to a single repo with this README
- **Form**: [Submit here](https://forms.gle/XdvLNBJkbdVDGADM8)

## License

MIT
