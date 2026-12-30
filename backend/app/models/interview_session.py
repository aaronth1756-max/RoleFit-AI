from datetime import datetime,timezone
from sqlalchemy import DateTime,ForeignKey,Integer,JSON,Text
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.database import Base
class InterviewSession(Base):
    __tablename__="interview_sessions"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    resume_id:Mapped[int]=mapped_column(ForeignKey("resumes.id"),nullable=False)
    job_description:Mapped[int]=mapped_column(Text,nullable=False)
    questions:Mapped[dict]=mapped_column(JSON,nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)
    resume:Mapped["Resume"]=relationship("Resume",back_populates="interview_sessions")
    answer_evaluations:Mapped[list["AnswerEvaluationRecord"]]=relationship("AnswerEvaluationRecord",back_populates="interview_session",cascade="all,delete-orphan")