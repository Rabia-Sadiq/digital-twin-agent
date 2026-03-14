# 🏭 Digital Twin Maintenance Agent
### AI-Powered Industrial IoT Monitoring System

## 📌 Table of Contents

- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [How It Works](#-how-it-works)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Configuration](#-configuration)
- [Running the System](#-running-the-system)
- [API Endpoints](#-api-endpoints)
- [Dashboard](#-dashboard)
- [Results](#-results)
- [Future Roadmap](#-future-roadmap)

---

## 🚨 The Problem

Modern factories and smart buildings have **thousands of sensors** generating **millions of data points** every day. Traditional monitoring systems rely on static threshold rules:

```
if temperature > 100°C → send alert
if vibration > 0.9 mm/s → send alert
```

**This approach fails because:**

- ❌ Every machine has different "normal" behavior
- ❌ Too many false alarms — engineers start ignoring them
- ❌ Alerts say "machine broken" but not WHY or HOW to fix it
- ❌ Reactive maintenance = expensive unplanned downtime
- ❌ Technicians waste hours reading manuals to find repair steps
- ❌ No learning — same false alarms repeat forever

**The result?** A critical bearing failure goes unnoticed until the machine breaks down completely — costing thousands in repairs and lost production time.

---

## 💡 The Solution

A **Digital Twin Maintenance Agent** — an AI system that thinks like an experienced maintenance engineer, not just a dumb alarm system.

Instead of:
> ⚠️ `ALERT: High Vibration Detected`

The system says:
> 🤖 *"Fan Motor 4 (MOTOR-04) is vibrating at 0.91 mm/s — that's 23.8% above its personal 30-day baseline of 0.735 mm/s. According to Section 4.3 of the machine manual, this pattern indicates early bearing wear on the Drive End Bearing (SKF 6205-2RS). I've created Work Order #WO-0001 with 10 step-by-step repair instructions. Estimated repair time: 4 hours. Parts needed: SKF 6205-2RS bearing, Shell Alvania EP2 grease."*

---

## 🔄 How It Works

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│   IoT Sensor                                            │
│   (vibration, temp, pressure)                           │
│        │                                                │
│        ▼                                                │
│   FastAPI Server  ──────────────────────────────────    │
│        │                                                │
│        ▼                                                │
│   LangGraph Orchestrator                                │
│        │                                                │
│        ▼                                                │
│   ┌─── Agent 1: Pattern Matcher ───────────────────┐   │
│   │   • Fetch 30-day historical data               │   │
│   │   • Calculate statistical baseline             │   │
│   │   • Groq AI (Llama 3.1) analysis               │   │
│   │   • Anomaly? YES / NO                          │   │
│   └────────────────────────────────────────────────┘   │
│        │ (if anomaly detected)                          │
│        ▼                                                │
│   ┌─── Agent 2: Troubleshooter (RAG) ─────────────┐   │
│   │   • Embed query with sentence-transformers     │   │
│   │   • Vector search in PDF manual chunks         │   │
│   │   • Groq AI generates repair steps             │   │
│   │   • Create Work Order in Supabase              │   │
│   └────────────────────────────────────────────────┘   │
│        │                                                │
│        ▼                                                │
│   ┌─── Notifier ───────────────────────────────────┐   │
│   │   • Slack alert with full diagnosis             │   │
│   │   • Real-time dashboard update                 │   │
│   └────────────────────────────────────────────────┘   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🏗️ System Architecture

### Agent 1 — Pattern Matcher
The "detective" agent that decides if something is wrong.

1. Receives real-time sensor reading (e.g., vibration = 0.91 mm/s)
2. Fetches last 30 days of historical readings for that specific machine
3. Calculates statistical baseline (mean, standard deviation)
4. Sends data to **Groq Llama 3.1** for intelligent analysis
5. Returns: `is_anomaly`, `severity`, `confidence`, `possible_causes`

**Why this is better than static rules:**
- Machine A normally runs at 0.73 mm/s
- Machine B normally runs at 0.85 mm/s
- The agent knows the difference — same reading is normal for B but anomalous for A

### Agent 2 — Troubleshooter (RAG System)
The "engineer" agent that knows how to fix things.

1. Receives anomaly data from Agent 1
2. Converts the problem description to a vector embedding (locally, no API)
3. Searches the machine's PDF manual using **pgvector similarity search**
4. Sends relevant manual sections + anomaly data to **Groq Llama 3.1**
5. Returns: `diagnosis`, `repair_steps`, `required_parts`, `estimated_time`
6. Creates a structured Work Order in Supabase

### LangGraph Orchestrator
Manages the flow between agents using a state machine:

```
sensor_data → pattern_matcher → [anomaly?] → troubleshooter → notifier → END
                                    │
                                    └── [no anomaly] → END
```

---

## ⚙️ Tech Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| **API Server** | FastAPI | Fast, async, auto-docs |
| **Agent Framework** | LangGraph | State machine for agents |
| **LLM** | Groq — Llama 3.1 8B | Free, fast (500 tokens/sec) |
| **Vector Database** | Supabase + pgvector | Free tier, SQL + vectors |
| **Embeddings** | sentence-transformers | Local, no API needed |
| **PDF Processing** | LlamaIndex | Best-in-class RAG |
| **Notifications** | Slack SDK | Real-time team alerts |
| **Dashboard** | Next.js 15 + Tailwind | Real-time, beautiful UI |
| **Charts** | Recharts | Sensor data visualization |
| **Database** | Supabase (PostgreSQL) | Free tier, realtime |

### 💰 Total Cost: $0
Everything runs on free tiers. No OpenAI. No paid tools.

---

## ✨ Features

### Core Features
- ✅ **Real-time anomaly detection** — processes sensor data in under 2 seconds
- ✅ **AI-powered diagnosis** — not just "something is wrong" but exactly what and why
- ✅ **PDF Manual RAG** — reads actual machine documentation to find repair steps
- ✅ **Auto work order generation** — structured repair tasks created automatically
- ✅ **Slack alerts** — rich notifications with full diagnosis sent to team
- ✅ **Historical baseline** — learns each machine's personal "normal" behavior

### Dashboard Features
- ✅ **Live machine health grid** — green/red status for all machines
- ✅ **Real-time vibration charts** — see the anomaly spike live
- ✅ **Anomaly feed** — all detected issues with AI reasoning
- ✅ **Work order panel** — repair tasks with steps and priority
- ✅ **Auto-refresh** — Supabase realtime subscriptions
- ✅ **Browser notifications** — instant alerts even when tab is minimized

### Technical Features
- ✅ **Vector similarity search** — finds relevant manual sections, not keyword matching
- ✅ **LangGraph state machine** — clean agent orchestration
- ✅ **Fallback handling** — works even without PDF manual (uses AI knowledge)
- ✅ **JSON structured outputs** — reliable parsing from LLM responses
- ✅ **8GB RAM compatible** — runs on normal laptop

---

## 📁 Project Structure

```
digital-twin-agent/
│
├── 🐍 Backend (main branch)
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── pattern_matcher.py    # Agent 1 — Anomaly Detection
│   │   ├── troubleshooter.py     # Agent 2 — RAG Diagnosis
│   │   └── orchestrator.py       # LangGraph State Machine
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   └── server.py             # FastAPI endpoints
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── ingest.py             # PDF → chunks → embeddings
│   │   └── retriever.py          # Vector similarity search
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── database.py           # Supabase client
│   │   ├── slack_notify.py       # Slack alerts
│   │   └── simulator.py          # IoT sensor simulator
│   │
│   ├── data/
│   │   └── manuals/              # Machine PDF manuals
│   │
│   ├── main.py                   # Entry point
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
│
└── 🖥️ Frontend (master branch)
    ├── app/
    │   └── page.js               # Main dashboard
    ├── lib/
    │   └── supabase.js           # Supabase client
    ├── .env.example
    └── package.json
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git

### Accounts Needed (All Free)

| Service | Purpose | Link |
|---------|---------|------|
| Groq | Free LLM API | console.groq.com |
| Supabase | Database + Vector store | supabase.com |
| Slack | Notifications | slack.com |

---

## ⚙️ Configuration

### 1. Clone the Repository

```bash
# Backend
git clone -b main https://github.com/Rabia-Sadia/digital-twin-agent.git
cd digital-twin-agent

# Frontend
git clone -b master https://github.com/Rabia-Sadia/digital-twin-agent.git digital-twin-dashboard
```

### 2. Backend Setup

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
GROQ_API_KEY=gsk_your_key_here
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_SERVICE_KEY=eyJ_your_service_key
SLACK_BOT_TOKEN=xoxb_your_token
SLACK_CHANNEL=#maintenance-alerts
```

### 4. Supabase Database Setup

Run this SQL in your Supabase SQL Editor:

```sql
-- Enable pgvector
create extension if not exists vector;

-- Sensor readings
create table sensor_readings (
  id bigserial primary key,
  machine_id text not null,
  machine_name text not null,
  sensor_type text not null,
  value float not null,
  unit text not null,
  timestamp timestamptz default now(),
  location text
);

-- Anomalies
create table anomalies (
  id bigserial primary key,
  machine_id text not null,
  machine_name text not null,
  sensor_type text not null,
  detected_value float,
  normal_avg float,
  deviation_percent float,
  severity text,
  ai_reasoning text,
  status text default 'open',
  created_at timestamptz default now()
);

-- Work orders
create table work_orders (
  id bigserial primary key,
  anomaly_id bigint references anomalies(id),
  machine_id text not null,
  title text not null,
  diagnosis text,
  repair_steps jsonb,
  required_parts jsonb,
  estimated_time text,
  urgency text,
  manual_reference text,
  status text default 'pending',
  created_at timestamptz default now()
);

-- Manual chunks (RAG)
create table manual_chunks (
  id bigserial primary key,
  machine_id text not null,
  content text not null,
  page_number int,
  section_title text,
  embedding vector(384)
);

-- Vector search function
create or replace function match_manual_chunks(
  query_embedding vector(384),
  match_machine_id text,
  match_threshold float,
  match_count int
)
returns table (
  id bigint,
  content text,
  page_number int,
  section_title text,
  similarity float
)
language sql stable as $$
  select id, content, page_number, section_title,
    1 - (embedding <=> query_embedding) as similarity
  from manual_chunks
  where machine_id = match_machine_id
    and 1 - (embedding <=> query_embedding) > match_threshold
  order by embedding <=> query_embedding
  limit match_count;
$$;
```

### 5. Ingest Machine Manual (PDF)

```bash
python -c "
from rag.ingest import ingest_pdf_manual
ingest_pdf_manual('data/manuals/fan_motor.pdf', 'MOTOR-04', 'Fan Motor 4')
"
```

### 6. Frontend Setup

```bash
cd digital-twin-dashboard
npm install
cp .env.example .env.local
# Fill in your Supabase credentials
npm run dev
```

---

## ▶️ Running the System

### Start Backend Server

```bash
# Terminal 1
cd digital-twin-agent
venv\Scripts\activate
python main.py
```

Expected output:
```
🚀 Digital Twin Agent starting...
📡 API: http://localhost:8000
📖 Docs: http://localhost:8000/docs
INFO: Uvicorn running on http://0.0.0.0:8000
```

### Start Dashboard

```bash
# Terminal 2
cd digital-twin-dashboard
npm run dev
# Open: http://localhost:3000
```

### Run Sensor Simulator

```bash
# Terminal 3
cd digital-twin-agent
venv\Scripts\activate
python utils/simulator.py
```

### Trigger Test Anomaly

```bash
python trigger_anomaly.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| `POST` | `/sensor-data` | Receive IoT sensor reading |
| `GET` | `/dashboard` | Get all anomalies + work orders |
| `GET` | `/health` | Server health check |
| `GET` | `/docs` | Interactive API documentation |

### Example Request

```bash
curl -X POST http://localhost:8000/sensor-data \
  -H "Content-Type: application/json" \
  -d '{
    "machine_id": "MOTOR-04",
    "machine_name": "Fan Motor 4",
    "sensor_type": "vibration",
    "value": 0.91,
    "unit": "mm/s",
    "location": "Building B, Floor 3"
  }'
```

### Example Response

```json
{
  "status": "processed",
  "is_anomaly": true,
  "severity": "medium",
  "work_order": "WO-0001"
}
```

---

## 🖥️ Dashboard

The Next.js dashboard (master branch) provides:

### Stats Overview
- Total anomalies detected
- Open issues count
- Resolved issues
- Critical alerts

### Machine Health Grid
- Real-time green/red status per machine
- Instant visual of which machines need attention

### Vibration Chart
- 20-point rolling history
- Clear spike visualization when anomaly occurs
- Normal range reference lines

### Anomaly Feed
- Live updates via Supabase Realtime
- AI reasoning displayed per anomaly
- Severity badges (LOW / MEDIUM / HIGH / CRITICAL)
- Deviation percentage from baseline

### Work Orders Panel
- Auto-generated repair tasks
- Step-by-step instructions from PDF manual
- Required parts list
- Time estimates and urgency levels

---

## 📊 Results

After building and testing this system:

| Metric | Result |
|--------|--------|
| Anomaly detection time | < 2 seconds |
| AI diagnosis confidence | 85%+ |
| False alarm rate | Near zero (baseline-aware) |
| Manual lookup time | Automated (was 30+ mins) |
| RAM usage | ~2GB (8GB laptop compatible) |
| API cost | $0 (Groq free tier) |
| Setup time | ~2 hours from scratch |

---

## 🗺️ Future Roadmap

### Short Term
- [ ] Add more sensor types (pressure, current, humidity)
- [ ] Support multiple machines simultaneously
- [ ] Email alerts alongside Slack
- [ ] Work order status updates (pending → in progress → resolved)
- [ ] Technician assignment system

### Medium Term
- [ ] MQTT protocol support for real IoT sensors
- [ ] Predictive maintenance (failure probability scoring)
- [ ] Mobile-responsive dashboard improvements
- [ ] Multi-language support (Urdu, Arabic)

### Long Term
- [ ] Docker containerization
- [ ] Cloud deployment (Railway + Vercel)
- [ ] Multi-tenant support (multiple factories)
- [ ] Integration with CMMS systems (SAP, Maximo)
- [ ] Computer vision for visual inspection

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 👩‍💻 Author

**Rabia Sadia**
- LinkedIn: [linkedin.com/in/rabia-sadiq]([https://linkedin.com/in/rabia-sadia](https://www.linkedin.com/in/rabia-sadiq-73656a270?))
- GitHub: [github.com/Rabia-Sadiq](https://github.com/Rabia-Sadiq)

---

## 🙏 Acknowledgments
- **Groq** — For providing free, blazing-fast LLM inference
- **Supabase** — For free PostgreSQL + pgvector hosting
- **LangChain/LangGraph** — For the agent orchestration framework
- **sentence-transformers** — For local embedding models

---

<div align="center">

**⭐ If this project helped you, give it a star! ⭐**

*Built with ❤️ in Lahore, Pakistan 🇵🇰*

</div>
