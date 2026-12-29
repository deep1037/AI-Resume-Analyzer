import json
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pypdf import PdfReader
from docx import Document

from .database import init_db, list_analyses, save_analysis
from .models import AnalysisRequest
from .scoring import analyze_resume


app = FastAPI(
    title="AI Resume Analyzer",
    description="Explainable ATS scoring and job-description matching",
    version="1.0.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "ai-resume-analyzer"}


@app.post("/api/analyze")
def analyze(request: AnalysisRequest) -> dict:
    result = analyze_resume(request.resume_text, request.job_description)
    save_analysis("pasted-text", request.resume_text, request.job_description, json.dumps(result))
    return result


def extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_docx(path: Path) -> str:
    document = Document(str(path))
    paragraphs = [p.text for p in document.paragraphs]
    for table in document.tables:
        paragraphs.extend(" ".join(cell.text for cell in row.cells) for row in table.rows)
    return "\n".join(paragraphs)


@app.post("/api/upload")
async def upload_resume(
    file: UploadFile = File(...),
    job_description: Optional[str] = None,
) -> dict:
    filename = Path(file.filename or "").name
    suffix = Path(filename).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise HTTPException(status_code=415, detail="Only PDF and DOCX resumes are supported.")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Resume exceeds the 5 MB upload limit.")

    temporary_path = UPLOAD_DIR / f"{os.urandom(8).hex()}{suffix}"
    temporary_path.write_bytes(content)

    try:
        text = extract_pdf(temporary_path) if suffix == ".pdf" else extract_docx(temporary_path)
        if len(text.strip()) < 20:
            raise HTTPException(status_code=422, detail="No readable text was found in the resume.")
        result = analyze_resume(text, job_description or "")
        save_analysis(filename, text, job_description or "", json.dumps(result))
        return {"source_name": filename, **result}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=422, detail="The resume could not be parsed.") from exc
    finally:
        temporary_path.unlink(missing_ok=True)


@app.get("/api/history")
def history(limit: int = 20) -> JSONResponse:
    limit = max(1, min(limit, 100))
    rows = list_analyses(limit)
    for row in rows:
        row["result"] = json.loads(row.pop("result_json"))
    return JSONResponse(content={"analyses": rows})
