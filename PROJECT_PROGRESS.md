# Project Progress

## AI Resume Analyzer

### Completed
- FastAPI backend with health, analyze, upload, and history endpoints
- Explainable ATS score based on section coverage, resume length, and detected skills
- TF-IDF cosine-similarity matching for target job descriptions
- PDF and DOCX text extraction
- SQLite analysis history
- React/Tailwind responsive interface
- Pydantic validation and 5 MB upload limit
- Pytest API and scoring tests
- Docker and Docker Compose configuration
- GitHub Actions CI workflow
- `.env.example` and `.gitignore`

### Pending / deployment
- Recruiter may add a production PostgreSQL database
- Generative AI is omitted to avoid nondeterministic or unsupported claims
- Live screenshots and public deployment require explicit approval

### Known limitations
- ATS scoring is explainable and rule-based, not a trained hiring classifier
- PDF extraction quality depends on text extraction and document layout
- The service is not a substitute for employer ATS systems
