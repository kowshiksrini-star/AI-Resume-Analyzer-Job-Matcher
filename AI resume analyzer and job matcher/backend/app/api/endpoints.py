import json
from typing import List, Optional
from fastapi import APIRouter, Depends, Form, HTTPException, Query, UploadFile, status, Response
from sqlalchemy.orm import Session
from backend.app.api.deps import get_current_user, get_db
from backend.app.models.user import User
from backend.app.models.resume import Resume
from backend.app.models.job import Job
from backend.app.models.analysis import Analysis
from backend.app.schemas.resume import AnalysisResponse, HistorySummaryResponse
from backend.app.schemas.stats import AdminStatsResponse
from backend.app.services.parser_service import parse_resume
from backend.app.services.matcher_service import get_matcher, perform_analysis
from backend.app.services.generator_service import generate_cover_letter, generate_interview_questions
from backend.app.services.stats_service import get_admin_statistics
from backend.app.utils.export_utils import generate_json_report, generate_csv_report, generate_pdf_report

router = APIRouter()


@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_resume_endpoint(
    resume: UploadFile,
    job_title: str = Form(...),
    company: str = Form(...),
    job_description: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    matcher=Depends(get_matcher)
):
    """Upload resume document, extract fields, run ATS similarity calculations, and save metrics."""
    # 1. Read file bytes
    try:
        file_bytes = await resume.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read file: {str(e)}"
        )
        
    # 2. Parse text content
    parsed_res = parse_resume(file_bytes, resume.filename)
    raw_text = parsed_res["raw_text"]
    parsed_profile = parsed_res["parsed_profile"]
    
    # 3. Perform TF-IDF evaluation
    analysis_res = perform_analysis(raw_text, parsed_profile, job_description, matcher)
    match_score = analysis_res["match_score"]
    ats_score = analysis_res["ats_score"]
    analysis_results = analysis_res["analysis_results"]
    
    # 4. Generate AI details
    cover_letter = generate_cover_letter(
        candidate_name=parsed_profile.get("name"),
        email=parsed_profile.get("email"),
        phone=parsed_profile.get("phone"),
        matching_skills=analysis_results.get("matching_skills", []),
        job_title=job_title,
        company=company
    )
    
    interview_questions = generate_interview_questions(
        skills=parsed_profile.get("skills", []),
        missing_skills=analysis_results.get("missing_skills", []),
        job_title=job_title
    )
    
    # 5. Persist to DB
    # Create Resume DB entity
    resume_model = Resume(
        user_id=current_user.id,
        filename=resume.filename,
        raw_text=raw_text,
        parsed_data=json.dumps(parsed_profile)
    )
    db.add(resume_model)
    
    # Create Job DB entity
    job_model = Job(
        title=job_title,
        company=company,
        description=job_description
    )
    db.add(job_model)
    db.commit()
    db.refresh(resume_model)
    db.refresh(job_model)
    
    # Create Analysis DB entity
    analysis_model = Analysis(
        user_id=current_user.id,
        resume_id=resume_model.id,
        job_id=job_model.id,
        match_score=match_score,
        ats_score=ats_score,
        analysis_results=json.dumps(analysis_results),
        interview_questions=json.dumps(interview_questions),
        cover_letter=cover_letter
    )
    db.add(analysis_model)
    db.commit()
    db.refresh(analysis_model)
    
    # Structure return dict matching response model
    # Wait, SQLAlchemy relationships are evaluated correctly. We construct helper mappings
    return {
        "id": analysis_model.id,
        "user_id": analysis_model.user_id,
        "resume_id": analysis_model.resume_id,
        "job_id": analysis_model.job_id,
        "match_score": analysis_model.match_score,
        "ats_score": analysis_model.ats_score,
        "analysis_results": analysis_results,
        "interview_questions": interview_questions,
        "cover_letter": analysis_model.cover_letter,
        "created_at": analysis_model.created_at,
        "resume": {
            "id": resume_model.id,
            "filename": resume_model.filename,
            "parsed_data": parsed_profile,
            "created_at": resume_model.created_at
        },
        "job": {
            "id": job_model.id,
            "title": job_model.title,
            "company": job_model.company,
            "description": job_model.description,
            "created_at": job_model.created_at
        }
    }


@router.get("/history", response_model=List[HistorySummaryResponse])
def get_analysis_history(
    search: Optional[str] = Query(None),
    company: Optional[str] = Query(None),
    job_title: Optional[str] = Query(None),
    ats_score_min: Optional[float] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve historical analysis records with text search and parameters filters."""
    query = db.query(Analysis).join(Job).join(Resume).filter(Analysis.user_id == current_user.id)
    
    if search:
        query = query.filter(
            (Job.company.ilike(f"%{search}%")) |
            (Job.title.ilike(f"%{search}%")) |
            (Resume.filename.ilike(f"%{search}%"))
        )
    if company:
        query = query.filter(Job.company.ilike(f"%{company}%"))
    if job_title:
        query = query.filter(Job.title.ilike(f"%{job_title}%"))
    if ats_score_min is not None:
        query = query.filter(Analysis.ats_score >= ats_score_min)
        
    analyses = query.order_by(Analysis.created_at.desc()).all()
    
    summary_list = []
    for a in analyses:
        parsed_resume = json.loads(a.resume.parsed_data)
        summary_list.append({
            "id": a.id,
            "candidate_name": parsed_resume.get("name"),
            "filename": a.resume.filename,
            "job_title": a.job.title,
            "company": a.job.company,
            "match_score": a.match_score,
            "ats_score": a.ats_score,
            "created_at": a.created_at
        })
    return summary_list


@router.get("/analysis/{id}", response_model=AnalysisResponse)
def get_analysis_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve full analysis detail by unique identifier."""
    a = db.query(Analysis).filter(Analysis.id == id, Analysis.user_id == current_user.id).first()
    if not a:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis record not found or access denied."
        )
        
    return {
        "id": a.id,
        "user_id": a.user_id,
        "resume_id": a.resume_id,
        "job_id": a.job_id,
        "match_score": a.match_score,
        "ats_score": a.ats_score,
        "analysis_results": json.loads(a.analysis_results),
        "interview_questions": json.loads(a.interview_questions),
        "cover_letter": a.cover_letter,
        "created_at": a.created_at,
        "resume": {
            "id": a.resume.id,
            "filename": a.resume.filename,
            "parsed_data": json.loads(a.resume.parsed_data),
            "created_at": a.resume.created_at
        },
        "job": {
            "id": a.job.id,
            "title": a.job.title,
            "company": a.job.company,
            "description": a.job.description,
            "created_at": a.job.created_at
        }
    }


@router.delete("/analysis/{id}", status_code=status.HTTP_200_OK)
def delete_analysis_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove individual analysis history record from the system."""
    a = db.query(Analysis).filter(Analysis.id == id, Analysis.user_id == current_user.id).first()
    if not a:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis record not found or access denied."
        )
        
    db.delete(a)
    db.commit()
    return {"success": True, "message": "Analysis deleted successfully."}


@router.get("/stats", response_model=AdminStatsResponse)
def get_user_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve administrative metrics and aggregates scoped to current session user."""
    stats = get_admin_statistics(db, current_user.id)
    return stats


@router.get("/analysis/{id}/export")
def export_analysis_report(
    id: int,
    format: str = Query(..., pattern="^(pdf|csv|json)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Download analysis report formatted in PDF, CSV or raw JSON."""
    a = db.query(Analysis).filter(Analysis.id == id, Analysis.user_id == current_user.id).first()
    if not a:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis record not found or access denied."
        )
        
    results = json.loads(a.analysis_results)
    questions = json.loads(a.interview_questions)
    parsed_resume = json.loads(a.resume.parsed_data)
    
    filename_base = f"analysis_{id}"
    
    if format == "json":
        data = {
            "candidate_name": parsed_resume.get("name"),
            "email": parsed_resume.get("email"),
            "phone": parsed_resume.get("phone"),
            "job_title": a.job.title,
            "company": a.job.company,
            "match_score": a.match_score,
            "ats_score": a.ats_score,
            "analysis_results": results,
            "interview_questions": questions,
            "cover_letter": a.cover_letter
        }
        content = generate_json_report(data)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename={filename_base}.json"}
        )
        
    elif format == "csv":
        content = generate_csv_report(
            candidate_name=parsed_resume.get("name"),
            email=parsed_resume.get("email"),
            phone=parsed_resume.get("phone"),
            job_title=a.job.title,
            company=a.job.company,
            match_score=a.match_score,
            ats_score=a.ats_score,
            matching_skills=results.get("matching_skills", []),
            missing_skills=results.get("missing_skills", [])
        )
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename_base}.csv"}
        )
        
    elif format == "pdf":
        pdf_bytes = generate_pdf_report(
            candidate_name=parsed_resume.get("name"),
            email=parsed_resume.get("email"),
            phone=parsed_resume.get("phone"),
            job_title=a.job.title,
            company=a.job.company,
            match_score=a.match_score,
            ats_score=a.ats_score,
            matching_skills=results.get("matching_skills", []),
            missing_skills=results.get("missing_skills", []),
            strengths=results.get("strengths", []),
            weaknesses=results.get("weaknesses", []),
            suggestions=results.get("suggestions", [])
        )
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename_base}.pdf"}
        )
