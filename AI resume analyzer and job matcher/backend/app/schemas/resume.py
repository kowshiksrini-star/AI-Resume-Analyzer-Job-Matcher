from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel


class ParsedData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = []
    education: List[str] = []
    experience: List[str] = []
    projects: List[str] = []


class ResumeResponse(BaseModel):
    id: int
    filename: str
    parsed_data: ParsedData
    created_at: datetime

    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisMetrics(BaseModel):
    completeness_score: float
    skill_coverage: float
    word_count: int
    sentence_count: int
    keyword_density: Dict[str, float]


class AnalysisResults(BaseModel):
    missing_skills: List[str]
    matching_skills: List[str]
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    checklist: Dict[str, bool]
    metrics: AnalysisMetrics


class InterviewQuestions(BaseModel):
    easy: List[str]
    medium: List[str]
    hard: List[str]


class AnalysisResponse(BaseModel):
    id: int
    user_id: int
    resume_id: int
    job_id: int
    match_score: float
    ats_score: float
    analysis_results: AnalysisResults
    interview_questions: InterviewQuestions
    cover_letter: str
    created_at: datetime
    resume: ResumeResponse
    job: JobResponse

    class Config:
        from_attributes = True


class HistorySummaryResponse(BaseModel):
    id: int
    candidate_name: Optional[str] = None
    filename: str
    job_title: str
    company: str
    match_score: float
    ats_score: float
    created_at: datetime

    class Config:
        from_attributes = True
