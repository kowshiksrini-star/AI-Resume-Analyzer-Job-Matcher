import json
import logging
from collections import Counter
from typing import Dict, List, Any
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.app.models.user import User
from backend.app.models.resume import Resume
from backend.app.models.job import Job
from backend.app.models.analysis import Analysis

logger = logging.getLogger(__name__)


def get_admin_statistics(db: Session, user_id: int) -> Dict[str, Any]:
    """Compile aggregated statistics and metrics scoped to the logged-in user."""
    # Count totals
    total_resumes = db.query(Resume).filter(Resume.user_id == user_id).count()
    total_analyses = db.query(Analysis).filter(Analysis.user_id == user_id).count()
    
    # Get distinct jobs analyzed
    total_jobs = db.query(Job).join(Analysis).filter(Analysis.user_id == user_id).distinct().count()
    
    # Calculate averages
    avg_ats = db.query(func.avg(Analysis.ats_score)).filter(Analysis.user_id == user_id).scalar()
    avg_match = db.query(func.avg(Analysis.match_score)).filter(Analysis.user_id == user_id).scalar()
    
    average_ats_score = round(float(avg_ats), 1) if avg_ats else 0.0
    average_match_score = round(float(avg_match), 1) if avg_match else 0.0
    
    # Analyze Top Skills in Resumes
    all_resumes = db.query(Resume).filter(Resume.user_id == user_id).all()
    skills_counter = Counter()
    for res in all_resumes:
        try:
            parsed_dict = json.loads(res.parsed_data)
            resume_skills = parsed_dict.get("skills", [])
            for s in resume_skills:
                skills_counter[s] += 1
        except Exception as e:
            logger.error(f"Error parsing resume skills for stats: {str(e)}")
            
    top_skills = [{"skill": k, "count": v} for k, v in skills_counter.most_common(10)]
    
    # Analyze Top Missing Skills in Job Matches
    all_analyses = db.query(Analysis).filter(Analysis.user_id == user_id).all()
    missing_skills_counter = Counter()
    for ana in all_analyses:
        try:
            results_dict = json.loads(ana.analysis_results)
            missing = results_dict.get("missing_skills", [])
            for s in missing:
                missing_skills_counter[s] += 1
        except Exception as e:
            logger.error(f"Error parsing analysis missing skills: {str(e)}")
            
    top_missing_skills = [{"skill": k, "count": v} for k, v in missing_skills_counter.most_common(10)]
    
    # Daily Analysis Count (Database-agnostic Python grouping)
    daily_counter = Counter()
    for ana in all_analyses:
        if ana.created_at:
            date_str = ana.created_at.strftime("%Y-%m-%d")
            daily_counter[date_str] += 1
            
    # Sort chronologically by date string
    daily_analysis_count = [{"date": k, "count": v} for k, v in sorted(daily_counter.items())]
    
    return {
        "total_resumes": total_resumes,
        "total_jobs": total_jobs,
        "total_analyses": total_analyses,
        "average_ats_score": average_ats_score,
        "average_match_score": average_match_score,
        "top_skills": top_skills,
        "top_missing_skills": top_missing_skills,
        "daily_analysis_count": daily_analysis_count
    }
