# HirePilot AI – Agentic Job Discovery & Intelligent Matching Platform

[![CI](https://github.com/hirepilot-ai/hirepilot/actions/workflows/ci.yml/badge.svg)](https://github.com/hirepilot-ai/hirepilot/actions)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB.svg?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg?style=flat&logo=fastapi&logoColor=white)
![Next.js 15](https://img.shields.io/badge/Next.js-15-000000.svg?style=flat&logo=next.js&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%20%2B%20pgvector-336791.svg?style=flat&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D.svg?style=flat&logo=redis&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Google%20Gemini-3.8%20Flash-4285F4.svg?style=flat&logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**HirePilot AI** is a production-grade, AI-first career discovery and intelligent job matching platform designed for students, engineering graduates, and technical professionals.

Rather than relying on naive keyword matching or superficial chatbot wrappers, HirePilot AI demonstrates genuine AI systems engineering: high-dimensional sentence embeddings, PostgreSQL `pgvector` cosine similarity retrieval, hybrid score fusion, deterministic multi-factor ranking, autonomous tool-calling career agents, structured Pydantic resume parsing, and empirical retrieval evaluation (Precision@K, Recall@K, NDCG@K).

---

## 🏗️ System Architecture

```
                                      +------------------------------------+
                                      |          Next.js Frontend          |
                                      |   (React 19, TypeScript, Tailwind) |
                                      +-----------------+------------------+
                                                        |
                                                 REST / JSON
                                                        |
                                                        v
                                      +------------------------------------+
                                      |          FastAPI Backend           |
                                      |   (Async SQLAlchemy 2, Pydantic v2)|
                                      +----+-----------+------------+------+
                                           |           |            |
                     +---------------------+           |            +-----------------------+
                     |                                 |                                    |
                     v                                 v                                    v
     +-------------------------------+   +-----------------------------+   +-----------------------------+
     |     AI / LLM Orchestration    |   |     Vector & DB Storage     |   |    Queue & Background Jobs  |
     |  - Gemini 3.8 Flash (LLM)     |   |  - PostgreSQL 16            |   |  - Redis 7 (Broker & Cache) |
     |  - Sentence Transformers      |   |  - pgvector (Cosine Search) |   |  - Celery 5 Workers         |
     |    (all-MiniLM-L6-v2)         |   |  - FTS tsvector             |   |  - Asynchronous Embeddings  |
     |  - Tool Registry & Execution  |   |  - Conversations & Memory   |   +-----------------------------+
     +-------------------------------+   +-----------------------------+
```

---

## ✨ Core Engineering Highlights

### 1. Resume Intelligence Pipeline
- **Extraction**: PyMuPDF (`fitz`) parses text directly from uploaded PDF streams without loss.
- **Structured Parsing**: Gemini 3.8 Flash extracts education, work experience, projects, skills, and certifications into strict Pydantic models.
- **Hallucination Prevention**: Strict prompt constraints guarantee no candidate skills, GPA, or employment records are fabricated if missing from the source resume.

### 2. High-Dimensional Vector Search & Hybrid Retrieval
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` generating 384-dimensional dense vectors.
- **Vector Storage**: Stored in PostgreSQL with the `pgvector` extension using the cosine distance operator (`<=>`).
- **Hybrid Retrieval**: Combines semantic cosine similarity ($0.70$) with PostgreSQL full-text search `ts_rank` ($0.30$) for robust term and intent coverage.

### 3. Multi-Factor Weighted Ranking Formula
Match scores are computed transparently via a configurable formula:

$$\text{Final Score} = 0.60 \times \text{Semantic Similarity} + 0.25 \times \text{Skill Compatibility} + 0.15 \times \text{Preference Compatibility}$$

- **Semantic Similarity**: Cosine proximity between candidate profile embedding and job description embedding.
- **Skill Compatibility**: Jaccard similarity between candidate skills and job requirements.
- **Preference Compatibility**: Fuzzy location match and employment type alignment.

### 4. Autonomous Tool-Calling Career Agent
The career assistant operates as a stateful agent with structured tool declarations:
- `search_jobs(query, location, job_type, limit)`: Runs hybrid vector search.
- `get_candidate_profile()`: Reads authenticated candidate profile.
- `rank_jobs(job_ids)`: Scores specific jobs against candidate qualifications.
- `save_job(job_id, notes)`: Saves bookmarks directly to PostgreSQL.
- `update_preferences(preferred_location, job_type, desired_roles)`: Updates candidate preferences.
- `analyze_skill_gap(job_id)`: Pinpoints missing skills and generates learning roadmaps.

### 5. Empirical Evaluation Dashboard
Includes automated benchmarking tools measuring:
- **Precision@5**: Proportion of relevant jobs in the top 5 results.
- **Recall@10**: Coverage of ground-truth relevant opportunities in the top 10 results.
- **NDCG@10**: Normalized Discounted Cumulative Gain accounting for rank positions.
- **Schema Validity**: 100% adherence to Pydantic models.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, shadcn/ui, Lucide Icons, Recharts, Sonner |
| **Backend** | Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.0 (Async), Alembic, PyMuPDF |
| **AI / NLP** | Google Gemini 3.8 Flash (google-genai), Sentence Transformers (`all-MiniLM-L6-v2`) |
| **Database** | PostgreSQL 16 with `pgvector` extension |
| **Cache & Queue** | Redis 7, Celery 5 |
| **Infrastructure** | Docker, Docker Compose, GitHub Actions |

---

## 🚀 Quick Start (Local Setup)

### Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL with `pgvector` or Docker

### Option A: Running with Docker Compose (Recommended)

1. **Clone and Configure**:
   ```bash
   git clone https://github.com/hirepilot-ai/hirepilot.git
   cd hirepilot
   cp backend/.env.example backend/.env
   ```

2. **Add Gemini API Key** in `backend/.env`:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. **Start All Services**:
   ```bash
   docker compose up -d
   ```

4. **Seed Sample Data (100 Jobs + Demo Account)**:
   ```bash
   docker compose exec backend python scripts/seed_database.py
   ```

5. **Open Applications**:
   - Frontend Dashboard: [http://localhost:3000](http://localhost:3000)
   - Interactive OpenAPI Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
   - Demo Credentials: `demo@hirepilot.ai` / `DemoPass123!`

---

### Option B: Running Locally (Native)

#### 1. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt

# Run migrations and seed data
alembic upgrade head
python scripts/seed_database.py

# Launch FastAPI server
uvicorn app.main:app --reload --port 8000
```

#### 2. Frontend Setup
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000) in your browser.

---

## 🧪 Testing

Run backend unit and integration tests with `pytest`:

```bash
cd backend
pytest tests/ -v
```

Tests cover:
- Authentication & JWT issuance (`test_auth.py`)
- Resume extraction schemas & empty input handling (`test_resume_parser.py`)
- Embedding preprocessing (`test_embedding.py`)
- Job listing & public endpoints (`test_jobs.py`)
- Multi-factor ranking calculations & Jaccard overlap (`test_ranking.py`)
- Evaluation metrics: P@K, R@K, NDCG@K (`test_evaluation.py`)
- Agent tool definitions & registry mapping (`test_agent.py`)

---

## 📊 Database Schema

```mermaid
erDiagram
    users ||--o| candidate_profiles : owns
    users ||--o| user_preferences : configures
    users ||--o{ saved_jobs : bookmarks
    users ||--o| conversations : conducts
    jobs ||--o{ saved_jobs : referenced_by

    users {
        uuid id PK
        string email UK
        string hashed_password
        string full_name
        boolean is_active
        timestamp created_at
    }

    candidate_profiles {
        uuid id PK
        uuid user_id FK
        jsonb skills
        jsonb education
        jsonb experience
        jsonb projects
        text summary
        string location
        string preferred_role
        boolean profile_complete
    }

    jobs {
        uuid id PK
        string external_id UK
        string title
        string company
        text description
        string location
        string employment_type
        jsonb required_skills
        vector embedding
        boolean is_demo
    }

    saved_jobs {
        uuid id PK
        uuid user_id FK
        uuid job_id FK
        string status
        text notes
        timestamp saved_at
    }

    conversations {
        uuid id PK
        uuid user_id FK
        jsonb messages
        string last_interaction_id
    }
```

---

## 🔒 Security & Best Practices

- **Zero API Key Leakage**: API keys and secrets exist only server-side.
- **Argon2/Bcrypt Password Hashing**: Passwords are securely hashed with bcrypt using passlib.
- **Resource Ownership Authorization**: Users can only read, modify, and delete their own profiles and bookmarks.
- **Input Validation**: Strict Pydantic models validate all JSON bodies, queries, and tool arguments before execution.

---

## 📄 License

MIT License. Designed and engineered for AI Product Engineering and technical interviews.
