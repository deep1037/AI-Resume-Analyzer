import re
from typing import Iterable, List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILL_TERMS = [
    "python", "fastapi", "flask", "django", "rest api", "sql", "postgresql",
    "mongodb", "pandas", "numpy", "scikit-learn", "machine learning",
    "deep learning", "tensorflow", "pytorch", "nlp", "docker", "kubernetes",
    "git", "github", "linux", "aws", "azure", "gcp", "react", "javascript",
    "typescript", "tailwind", "streamlit", "langchain", "hugging face",
]

SECTION_PATTERNS = {
    "summary": r"\b(summary|profile|objective)\b",
    "experience": r"\b(experience|employment|work history)\b",
    "education": r"\b(education|academic|qualification)\b",
    "projects": r"\b(projects?|portfolio)\b",
    "skills": r"\b(skills?|technologies|technical stack)\b",
    "certifications": r"\b(certifications?|licenses?)\b",
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def detect_skills(text: str) -> List[str]:
    normalized = normalize(text)
    found = []
    for term in SKILL_TERMS:
        if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", normalized):
            found.append(term)
    return found


def detect_sections(text: str) -> List[str]:
    normalized = normalize(text)
    return [name for name, pattern in SECTION_PATTERNS.items() if re.search(pattern, normalized)]


def similarity(resume_text: str, job_description: str) -> int:
    if not job_description.strip():
        return 0
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    vectors = vectorizer.fit_transform([resume_text, job_description])
    score = cosine_similarity(vectors[0], vectors[1])[0][0]
    return int(round(float(score) * 100))


def analyze_resume(resume_text: str, job_description: str = "") -> dict:
    resume = resume_text.strip()
    resume_skills = set(detect_skills(resume))
    job_skills = set(detect_skills(job_description)) if job_description else set()
    matched = sorted(resume_skills & job_skills) if job_skills else sorted(resume_skills)
    missing = sorted(job_skills - resume_skills)

    sections = detect_sections(resume)
    keyword_score = similarity(resume, job_description)
    words = re.findall(r"\b[\w+#.-]+\b", resume)

    ats_score = 0
    ats_score += min(25, len(resume_skills) * 3)
    ats_score += 20 if "education" in sections else 0
    ats_score += 20 if "experience" in sections else 0
    ats_score += 15 if "projects" in sections else 0
    ats_score += 10 if "skills" in sections else 0
    ats_score += 10 if 350 <= len(words) <= 1200 else 5
    ats_score = min(100, ats_score)

    strengths = []
    weaknesses = []
    recommendations = []

    if resume_skills:
        strengths.append(f"Detected {len(resume_skills)} relevant technical skill terms.")
    if "projects" in sections:
        strengths.append("A dedicated projects section improves ATS interpretation.")
    if "education" in sections:
        strengths.append("Education details are explicitly structured.")
    if keyword_score >= 60:
        strengths.append("Strong keyword overlap with the supplied job description.")

    if not resume_skills:
        weaknesses.append("Few recognized technical skills were found.")
    if len(words) < 350:
        weaknesses.append("Resume appears brief and may omit measurable impact.")
    if missing:
        weaknesses.append(f"{len(missing)} job-description skills are absent.")
    if "experience" not in sections:
        weaknesses.append("No recognizable experience/work-history section was detected.")
    if "projects" not in sections:
        weaknesses.append("No recognizable projects section was detected.")

    if missing:
        recommendations.append("Add genuine examples of missing skills; do not keyword-stuff.")
    if "projects" not in sections:
        recommendations.append("Add a projects section with problem, approach, stack, and measurable result.")
    recommendations.append("Use a single-column layout and standard section headings.")
    recommendations.append("Quantify achievements with metrics such as performance, users, revenue, or time saved.")

    return {
        "ats_score": ats_score,
        "keyword_similarity": keyword_score,
        "word_count": len(words),
        "matched_skills": matched,
        "missing_skills": missing,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations,
        "detected_sections": sections,
    }
