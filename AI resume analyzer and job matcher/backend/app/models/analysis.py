from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, Float, Text
from sqlalchemy.orm import relationship
from backend.app.database.base import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    match_score = Column(Float, nullable=False)
    ats_score = Column(Float, nullable=False)
    analysis_results = Column(Text, nullable=False)  # JSON serialized dict
    interview_questions = Column(Text, nullable=False)  # JSON serialized dict
    cover_letter = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="analyses")
    resume = relationship("Resume", back_populates="analyses")
    job = relationship("Job", back_populates="analyses")
