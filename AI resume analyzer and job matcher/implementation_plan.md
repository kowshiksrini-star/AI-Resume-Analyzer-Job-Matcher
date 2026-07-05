# AI Resume Analyzer & Job Matcher - Final Production Implementation Plan

This updated implementation plan expands the scope of the "AI Resume Analyzer & Job Matcher" to a full-fledged enterprise-grade product. It includes user authentication, multiple resumes comparison, AI-generated content (cover letters and categorized interview questions), visual dashboard overlays, admin reports, and Docker configurations.

---

## 1. Directory Structure

We will structure the project to separate backend business logic, database configurations, and UI components cleanly.

```
AI Resume Analyzer & Job Matcher/
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI workflow
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI App configuration & routing setup
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # Login, Signup, Token management
│   │   │   ├── endpoints.py     # Analyze, History, Stats, Details, Deletion
│   │   │   └── deps.py         # Dependency injections (get_db, get_current_user)
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py        # Settings (JWT Secrets, DB URI, etc.) via pydantic-settings
│   │   │   ├── constants.py     # Skill lists, action verbs, checklist rules
│   │   │   ├── security.py      # Password hashing (bcrypt) and JWT encode/decode
│   │   │   └── exceptions.py    # Global HTTP exception handlers
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── session.py       # SQLAlchemy engine and local session creator
│   │   │   └── base.py          # SQLAlchemy base class
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py          # User DB model
│   │   │   ├── resume.py        # Resume DB model
│   │   │   ├── job.py           # Job Description DB model
│   │   │   └── analysis.py      # Analysis History DB model
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py          # Token & User Pydantic models
│   │   │   ├── resume.py        # Analysis schemas and responses
│   │   │   └── stats.py         # Aggregated stats schemas
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── parser_service.py # Text parsing (PyPDF2, python-docx)
│   │   │   ├── matcher_service.py# Vector similarity, skill parsing, and scorecard metrics
│   │   │   ├── generator_service.py # AI Interview Questions & Cover Letter builder
│   │   │   └── stats_service.py  # Admin statistics generator
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── text_utils.py    # Standardizing texts, extracting Name/Email/Phone
│   │       └── export_utils.py  # Exporters for CSV, JSON, and PDF (ReportLab)
│   └── tests/
│       ├── __init__.py
│       ├── test_auth.py
│       ├── test_parser.py
│       ├── test_matcher.py
│       └── test_api.py
├── frontend/
│   ├── streamlit_app.py         # Streamlit entry point (handles session state routing)
│   ├── components/
│   │   ├── __init__.py
│   │   ├── cards.py             # Custom metrics and glassmorphic UI container
│   │   ├── charts.py            # Plotly chart generators (Gauge, Radar, Bar, Pie)
│   │   └── sidebar.py           # Navigation pane, logout, and quick info
│   ├── pages/
│   │   ├── __init__.py
│   │   ├── auth_page.py         # Login & Signup screen
│   │   ├── dashboard_page.py    # Analyze single/multiple resumes, check completeness
│   │   ├── history_page.py      # Search, filter, inspect, delete history
│   │   └── admin_page.py        # Admin stats visual layout
│   └── assets/
│       └── style.css            # Custom CSS styles (blur, shadows, badges)
├── sample_data/
│   ├── generate_samples.py      # Script to create 3 sample resumes and 3 JDs
│   ├── sample_resume_backend.docx
│   ├── sample_resume_frontend.docx
│   ├── sample_resume_data_science.docx
│   ├── sample_jd_backend.txt
│   ├── sample_jd_frontend.txt
│   └── sample_jd_data_science.txt
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml      # Formatting & lint pre-commit hook configs
├── Dockerfile                   # Single multi-stage or simple service Dockerfile
├── docker-compose.yml           # Runs backend (FastAPI) and frontend (Streamlit)
├── LICENSE                      # MIT License
├── README.md                    # Comprehensive documentation
├── CHANGELOG.md                 # Versions and releases log
├── CONTRIBUTING.md              # Guidelines for contributing
├── requirements.txt             # Required Python libraries
└── verify_system.py             # Auto-verification CLI testing script
```

---

## 2. Updated Database Schema

The database relationships are extended to map analyses to specific users. This supports multi-user privacy while maintaining historical records.

```mermaid
erDiagram
    users {
        int id PK
        string username UNIQUE
        string email
        string hashed_password
        datetime created_at
    }
    resumes {
        int id PK
        int user_id FK
        string filename
        string raw_text
        string parsed_data "JSON: name, email, phone, education, experience, projects, skills"
        datetime created_at
    }
    jobs {
        int id PK
        string title
        string company
        string description
        datetime created_at
    }
    analyses {
        int id PK
        int user_id FK
        int resume_id FK
        int job_id FK
        float match_score
        float ats_score
        string analysis_results "JSON: missing_skills, matching_skills, strengths, weaknesses, suggestions, metrics"
        string interview_questions "JSON: easy, medium, hard categorized questions"
        string cover_letter "TEXT"
        datetime created_at
    }
    users ||--o{ resumes : "uploads"
    users ||--o{ analyses : "runs"
    resumes ||--o{ analyses : "evaluated"
    jobs ||--o{ analyses : "linked"
```

---

## 3. JWT Authentication & Authorization Flow

- **Backend security**:
  - `POST /api/v1/auth/signup`: Registers a new user.
  - `POST /api/v1/auth/token` (or `/login`): Authenticants user and returns JWT access token.
  - Endpoints (`/analyze`, `/history`, etc.) verify JWT in Authorization headers (`Bearer <token>`).
  - Active SQL tables filters queries using the authenticated `user_id` to prevent cross-tenant data leaks.
- **Frontend session state**:
  - Store token and user details in Streamlit's `st.session_state`.
  - Redirect unauthenticated users to the Login/Signup page.
  - Auto-append bearer token to all outgoing API calls.

---

## 4. Multi-Resume Comparison Logic

- The file upload field in the Streamlit Dashboard allows multiple files (PDF/DOCX).
- The frontend loops over selected files and sends parallel (or sequential) requests to `POST /api/v1/analyze`.
- Extracted scores (ATS, Match, Completeness) are aggregated into a pandas DataFrame.
- Shows a side-by-side comparison table (Candidate, Filename, Match %, ATS Score, Skill Gap Count, Common Skills).
- Displays a comparative Plotly bar chart comparing ATS Score and Job Match Score side-by-side for each candidate.

---

## 5. Cover Letter & AI Interview Question Generation

- **Cover Letter Builder**:
  - A utility class that extracts matching skills, experience details, candidate name, job title, and company name to generate a highly tailored, formal, and persuasive cover letter using structured template blocks.
- **AI Interview Questions**:
  - Evaluates matching and missing skills to formulate technical questions.
  - **Easy**: Direct definition and concept questions ("Can you explain the basic usage of Python's FastAPI?").
  - **Medium**: Implementation and design questions ("How would you integrate SQLite DB connection using SQLAlchemy sessions inside a FastAPI router?").
  - **Hard**: Troubleshooting, scaling, and architectural questions ("If your PyPDF2 extractor experiences performance bottlenecks when parsing concurrent large files, how would you redesign the service using background queues?").

---

## 6. Detailed Improvement Checklist Rules

The system will check:
- **Contact Info**: Checks if name, email, and phone are parsed successfully.
- **Skills Coverage**: Checks if matching skills count > 5.
- **Project Structure**: Evaluates whether the projects description length exceeds 50 characters and contains action words.
- **Experience Strength**: Scans experience text for action verbs (e.g., "Led", "Created", "Managed", "Designed", "Built", "Developed") and metric indicators (e.g., "%", "$", "USD", "numbers").
- **Grammar & Styling Guidelines**: Suggestions on bullet points, page margins, and font choices.

---

## 7. Export Configurations

- **JSON**: Raw analysis payload.
- **CSV**: Key summary metadata (Candidate name, score, matching/missing skills count).
- **PDF**: Uses `reportlab` to construct a clean, styled page layout containing:
  - Header: Resume Analysis Report
  - Sections: Candidate Details, Match Scores, Matching Skills list, Missing Skills list, Actionable Recommendations.

---

## 8. Verification Plan

### Automated Test Suite
- Run `pytest backend/tests/` to verify token generation, parsing libraries, similarity calculations, and API routes.
- Execute `python verify_system.py` to assert database commits, CRUD operations, health check verification, and API robustness.

### Manual Verification
- Verify PDF, CSV, and JSON downloads.
- Use history filters (Company, Job Title, ATS Score, date range) to filter records.
- Check Admin Analytics (aggregate average scores and skills frequency chart).
