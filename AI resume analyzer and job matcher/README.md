# AI Resume Analyzer & Job Matcher

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B.svg?style=flat&logo=streamlit)](https://streamlit.io)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57.svg?style=flat&logo=sqlite)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python)](https://python.org)

An interview-quality, production-ready full-stack enterprise MVP that leverages Natural Language Processing (NLP) to parse candidate resumes, compare them against specific job description requirements, and offer actionable optimizations.

Built using **FastAPI** (asynchronous backend router), **Streamlit** (custom dark-themed glassmorphism interface), and **SQLite** (relational data store via SQLAlchemy).

---

## Technical Architecture

The system utilizes a decoupled backend-frontend structure. Data persistence is managed via SQLAlchemy ORM mapping to a local SQLite schema.

```
                  +-----------------------------------+
                  |        Streamlit Frontend         |
                  |  - Glassmorphic Score Cards       |
                  |  - Plotly Interactive Visuals     |
                  |  - Multi-Resume Comparisons       |
                  +-----------------+-----------------+
                                    |
                                    | HTTP Requests (JWT Bearer Auth)
                                    v
                  +-----------------+-----------------+
                  |          FastAPI Backend          |
                  |  - User Credentials Management    |
                  |  - File Parsers (PDF / DOCX)      |
                  |  - TF-IDF NLP Similarity Matcher  |
                  +-----------------+-----------------+
                                    |
                                    | SQLAlchemy ORM
                                    v
                           +--------+--------+
                           | SQLite Database |
                           | - users         |
                           | - resumes       |
                           | - jobs          |
                           | - analyses      |
                           +-----------------+
```

---

## Key Features

1. **Secure JWT Authentication**: Account creation (`/signup`) and token flow (`/token`) to preserve session-state privacy across multi-user environments.
2. **Robust Multi-format Document Parser**: Extract structural and raw stream texts from PDF (via `PyPDF2`) and Word formats (via `python-docx`).
3. **NLP Match Engine (Strategy Pattern)**: TF-IDF vector similarity and Cosine calculations evaluate compatibility. Abstract base classes support future plug-in upgrades to Transformers or local LLMs.
4. **Interactive Dashboard**: Custom glassmorphic cards, colored badges for matching and missing skills, and detailed checklists.
5. **Plotly Graphics Suite**: Renders real-time Gauge charts (for ATS Score), Polar Radar charts (for resume completeness metrics), Pie charts (for skill gaps distributions), and Horizontal Bar charts (for keyword density).
6. **Multi-Resume Comparative Matrix**: Upload multiple documents at once to build comparison charts and pandas DataFrame ranking metrics.
7. **Actionable Suggestions & Checklist**: Verifies presence of contact information, scans experience fields for impact-driven action verbs (e.g. Led, Optimized, Spearheaded), and checks for metric-based accomplishments (e.g. %, $, numbers).
8. **AI-driven Interview simulator**: Formulates Easy, Medium, and Hard technical interview questions targeted to the candidate's skills and missing requirements.
9. **Dynamic Cover Letter Generator**: Custom cover letter compiled dynamically using the candidate's matching skills, target role, and company.
10. **Multi-Format Reports Export**: Download reports directly as styled executive PDFs (compiled via `ReportLab`), CSV tables, or raw JSON payloads.
11. **History Searches & Filters**: Look up past runs using company names, dates, or ATS score filters.
12. **Aggregated Admin Reports**: Track daily matching volume trends and top missing/present skills in the database.

---

## Project Structure

```
├── .github/workflows/ci.yml    # Continuous Integration pipeline
├── backend/
│   ├── app/
│   │   ├── api/                # Authentication and core endpoint routers
│   │   ├── core/               # Configuration settings, custom exceptions, and constants
│   │   ├── database/           # SQLite SQLAlchemy session manager
│   │   ├── models/             # User, Resume, Job, and Analysis database schemas
│   │   ├── schemas/            # Pydantic JSON validation shapes
│   │   ├── services/           # PDF/DOCX parsing, TF-IDF matching, stats, and text generators
│   │   ├── utils/              # Regex helpers and ReportLab PDF exporters
│   │   └── main.py             # FastAPI bootstrap application
│   └── tests/                  # Pytest unit and integration test suite
├── frontend/
│   ├── assets/                 # Custom glassmorphic stylesheet (style.css)
│   ├── components/             # Re-usable layout components (charts, cards, sidebar)
│   ├── pages/                  # Auth page, dashboard workspace, history, and admin stats
│   └── streamlit_app.py        # Streamlit master entrypoint
├── sample_data/                # Auto-generated resumes and Job Descriptions
├── Dockerfile                  # Production container definition
├── docker-compose.yml          # Backend and Frontend multi-container orchestrator
├── requirements.txt            # Locked requirements
└── verify_system.py            # Local automated end-to-end walkthrough verification script
```

---

## Database Schema

```
 +------------------------------------------------------------------------------------------------------------------------+
 |                                                       DATABASE SCHEMA                                                  |
 +-----------------------+    +-----------------------+    +-----------------------+    +---------------------------------+
 |         users         |    |        resumes        |    |         jobs          |    |            analyses             |
 +-----------------------+    +-----------------------+    +-----------------------+    +---------------------------------+
 | [PK] id (INT)         |<---+ [PK] id (INT)         |    | [PK] id (INT)         |    | [PK] id (INT)                   |
 | username (VARCHAR)    |    | [FK] user_id (INT)    |    | title (VARCHAR)       |<---+ [FK] user_id (INT) -> users(id) |
 | email (VARCHAR)       |    | filename (VARCHAR)    |    | company (VARCHAR)     |    | [FK] resume_id (INT)            |
 | hashed_pwd (VARCHAR)  |    | raw_text (TEXT)       |    | description (TEXT)    |    | [FK] job_id (INT)               |
 | created_at (DATETIME) |    | parsed_data (TEXT-JSON)    | created_at (DATETIME) |    | match_score (FLOAT)             |
 +-----------------------+    | created_at (DATETIME) |    +-----------+-----------+    | ats_score (FLOAT)               |
             |                +-----------+-----------+                |                | analysis_results (TEXT-JSON)    |
             |                            |                            |                | interview_questions (TEXT-JSON) |
             +----------------------------(----------------------------(--------------->| cover_letter (TEXT)             |
                                          +----------------------------+                | created_at (DATETIME)           |
                                                                                        +---------------------------------+
```

---

## API Endpoints

- **Authentication (`/api/v1/auth`)**:
  - `POST /signup`: Create a new user account.
  - `POST /token`: Retrieve JWT access token (OAuth2 standard form login).
- **Core Operations (`/api/v1`)**:
  - `POST /analyze`: Multipart form upload (takes `resume` file and metadata fields). Runs analysis, persists records, and returns metrics.
  - `GET /history`: Lists past match logs for the logged-in user. Supports search and score filter parameters.
  - `GET /analysis/{id}`: Returns the complete detailed JSON analysis for a specific record.
  - `DELETE /analysis/{id}`: Deletes an analysis.
  - `GET /analysis/{id}/export`: Streams printable report download (accepts `format=pdf|csv|json`).
  - `GET /stats`: Compiles running averages, activity timelines, and database skills distributions.
- **System Metrics**:
  - `GET /health` / `GET /api/v1/health`: Basic database and API check.

---

## Installation & Setup

### Prerequisites
- Python 3.10 or higher installed.

### 1. Local Setup (Virtual Environment)

Clone the repository and navigate to the project directory:

```bash
# 1. Create a virtual environment
python -m venv venv

# 2. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 3. Install locked dependencies
pip install -r requirements.txt

# 4. Copy environment settings
copy .env.example .env
```

### 2. Generate Sample Data
Run the mock generator script to write 3 candidate resumes (`.docx` formats) and 3 job descriptions (`.txt` formats) to test the parsing pipelines:

```bash
python sample_data/generate_samples.py
```

### 3. Run Automated System Verification
Ensure all endpoints, database triggers, and NLP similarity parsers are functioning correctly:

```bash
python verify_system.py
```

### 4. Running the Applications

Open two terminals (with active virtual environment) and execute:

**Terminal 1: Start FastAPI Backend Router**
```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```
Swagger UI will be active at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

**Terminal 2: Launch Streamlit Frontend Dashboard**
```bash
streamlit run frontend/streamlit_app.py
```
The dashboard will open automatically in your browser at [http://localhost:8501](http://localhost:8501).

---

## Run with Docker Compose (Production Ready)

To boot up the entire stack inside containers without local python setup, run:

```bash
# Start backend and frontend services
docker-compose up --build
```
- FastAPI Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)
- Streamlit Front-End Dashboard: [http://localhost:8501](http://localhost:8501)

---

## Test Suite Coverage
Execute the backend unit and integration tests using pytest:

```bash
python -m pytest backend/tests/
```
