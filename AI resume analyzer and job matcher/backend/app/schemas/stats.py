from typing import Dict, List
from pydantic import BaseModel


class DailyCount(BaseModel):
    date: str
    count: int


class SkillFrequency(BaseModel):
    skill: str
    count: int


class AdminStatsResponse(BaseModel):
    total_resumes: int
    total_jobs: int
    total_analyses: int
    average_ats_score: float
    average_match_score: float
    top_skills: List[SkillFrequency]
    top_missing_skills: List[SkillFrequency]
    daily_analysis_count: List[DailyCount]
