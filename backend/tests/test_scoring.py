from app.scoring import analyze_resume


def test_analysis_identifies_matched_and_missing_skills():
    resume = """
    Python developer with FastAPI and PostgreSQL experience.
    Education: MCA.
    Projects: Built an API for inventory management.
    Experience: Developed REST APIs and automated tests.
    Skills: Python, FastAPI, SQL, Docker.
    """
    job = "Looking for Python, FastAPI, Docker, AWS, and PostgreSQL experience."
    result = analyze_resume(resume, job)

    assert "python" in result["matched_skills"]
    assert "aws" in result["missing_skills"]
    assert 0 <= result["ats_score"] <= 100
    assert 0 <= result["keyword_similarity"] <= 100


def test_short_resume_is_flagged():
    result = analyze_resume("Python developer.")

    assert "Resume appears brief" in " ".join(result["weaknesses"])
    assert result["word_count"] < 350
