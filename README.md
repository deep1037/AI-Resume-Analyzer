<div align="center">

# 🧠 AI Resume Analyzer

### Turn resume text into actionable, explainable job-fit feedback.

A full-stack portfolio project for local resume parsing, heuristic ATS scoring, job-description comparison and skill-gap analysis. The repository includes a React/Express/MongoDB application and a separate Python FastAPI/SQLite analysis service.

[![CI](https://github.com/deep1037/AI-Resume-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/deep1037/AI-Resume-Analyzer/actions) · React · TypeScript · FastAPI · scikit-learn

**[💻 Source code](https://github.com/deep1037/AI-Resume-Analyzer)** · [🧪 CI checks](https://github.com/deep1037/AI-Resume-Analyzer/actions)

</div>

## 🎯 The problem

Job seekers spend time manually comparing resumes with different job descriptions. This project experiments with structured text extraction, rule-based scoring and keyword comparison to make that review more transparent.

**Important:** ATS and job-match values are project-specific heuristics, not employer ATS scores, hiring probabilities or guarantees. Add only skills and achievements that genuinely reflect your experience.

## 🏗️ Two implementations

| Implementation | What it supports |
| --- | --- |
| 🖥️ React client + Express API (`client/`, `server/`) | JWT accounts, PDF/DOCX uploads, resume analysis/history, job matching and optional Gemini summary |
| 🐍 Python analysis API (`backend/`) | Pydantic validation, deterministic section/skill scoring, TF-IDF cosine job similarity, PDF/DOCX extraction and SQLite analysis history |

These are **different API contracts**. The existing React client is wired to the Express API by default. The Python API is usable independently via Swagger or HTTP requests; adapting the React client to it is future work.

```mermaid
flowchart LR
 A[PDF DOCX or resume text] --> B[React client]
 B --> C[Express API]
 C --> D[(MongoDB)]
 C --> E[Heuristic feedback]
 E --> F[Optional Gemini summary]
 A --> G[FastAPI service]
 G --> H[Text extraction and skill/section rules]
 H --> I[TF-IDF job similarity]
 I --> J[(SQLite analysis history)]
```

## ✨ Key engineering features

- 📄 PDF/DOCX extraction, technical skill detection and standard resume sections.
- 🎯 Resume vs. job description comparison with missing-skill feedback.
- 🧮 Python ATS score using recognized skills, education, experience, projects, skills section and resume word count. TF-IDF cosine job similarity is reported separately.
- 🔑 Express JWT registration/login, protected resume routes and MongoDB history.
- 🤖 Optional Gemini API summary in Express. Most feedback fields use its local heuristic fallback; the OpenAI provider is a placeholder that also uses fallback logic. No paid API key is required for deterministic Python scoring.
- 🧪 Backend validation and scoring tests plus a frontend build workflow.

## 🚀 Run the Python analysis service

Prerequisites: Python 3.11+ and Git.

```bash
git clone https://github.com/deep1037/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer/backend
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open **http://localhost:8000/docs**. The backend can also be started using the repository's Docker Compose configuration.

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Health |
| POST | `/api/analyze` | Analyze pasted text and optional JD |
| POST | `/api/upload` | PDF/DOCX file (5 MB maximum) and optional JD |
| GET | `/api/history` | Recent analyses |

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"resume_text":"Education: BCA. Projects: Python and FastAPI. Skills: Python, SQL.", "job_description":"Junior Python Developer with SQL"}'
```

The Python backend does not authenticate requests. It stores extracted resume text and job descriptions in local SQLite, so use sample or anonymized resumes and do not expose the API publicly.

## 🖥️ Run the React + Express implementation

Prerequisites: Node.js 20+, npm, and access to a MongoDB instance.

From the repository root:

```bash
npm ci
```

Copy `server/.env.example` to `server/.env` and configure your own `MONGODB_URI`, strong `JWT_SECRET`, and `CLIENT_URL=http://localhost:5173`. An optional `GEMINI_API_KEY` enables Gemini summaries. Keep credentials on the server and never commit them.

In two terminals, from the root:

```bash
npm run dev --workspace server
```

```bash
npm run dev --workspace client
```

The frontend defaults to `http://localhost:5000/api`. Open the Vite URL printed by npm (usually http://localhost:5173).

| Express prefix | Routes |
| --- | --- |
| `/api/auth` | Registration, login, get/update profile |
| `/api/resume` | Upload, analyze, job-match, history, delete by ID |
| `/api/health` | Service status |

To build: `npm run build` (client); `npm run build --workspace server` (server). Start Express's compiled server using `npm run start --workspace server`.

## 📐 Explainable scoring: Python

| Rule | Maximum points |
| --- | --- |
| Recognized technical skills | 25 |
| Education section | 20 |
| Experience section | 20 |
| Projects section | 15 |
| Skills section | 10 |
| Word count between 350 and 1,200 | 10 |

The Python score is capped at 100. JD similarity is a separate percentage derived from unigram/bigram TF-IDF cosine similarity. These weights are educational design choices.

## 🧪 Test and build

```bash
# From backend/
python -m pytest -q
# From repository root
npm run build
```

The Python suite contains five API/scoring tests. The CI workflow includes Python tests and a React/TypeScript build. Review the [current run history](https://github.com/deep1037/AI-Resume-Analyzer/actions) rather than assuming a successful deployment.

## 📁 Repository map

- `client/` — React, Vite, TypeScript, Tailwind CSS.
- `server/` — Express, TypeScript, Mongoose, JWT, PDF/DOCX utilities and optional Gemini summary.
- `backend/` — FastAPI, Pydantic, pypdf, python-docx, SQLite, scikit-learn.
- `.github/workflows/ci.yml` — automated tests/build.
- `PROJECT_PROGRESS.md`, `TODO.md` — delivery status and open work.

## 🔐 Known limits & next steps

- Scores are heuristic, and parsing is limited by the document’s extractable text.
- The Express fallback uses fixed suggestions/heuristics; it is not a validated hiring model.
- Resume content sent to an optional external AI provider may contain personal information. Use synthetic examples or consented data; local scoring is available instead.
- Uploaded Express files are served from a static path. Access controls and deletion/retention need further review before hosting real resumes.
- [ ] Align the frontend with the Python API or choose a single production contract.
- [ ] Add semantic matching, evaluation on representative examples and stronger input/privacy safeguards.
- [ ] Verify deployment and document a real public demo using synthetic data only.

No standalone LICENSE file is present in this repository.

---

**[Deepak Kumar Sharma](https://github.com/deep1037)** · [LinkedIn](https://www.linkedin.com/in/deepaksharmaaiml/)
