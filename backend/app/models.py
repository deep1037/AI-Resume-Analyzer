from typing import List
from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    resume_text: str = Field(min_length=20, max_length=100_000)
    job_description: str = Field(default="", max_length=100_000)


class SkillResult(BaseModel):
    matched: List[str]
    missing: List[str]


class AnalysisResult(BaseModel):
    ats_score: int
    keyword_similarity: int
    word_count: int
    matched_skills: List[str]
    missing_skills: List[str]
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    detected_sections: List[str]
