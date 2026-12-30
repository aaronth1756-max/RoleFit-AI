from datetime import datetime,timezone
from sqlalchemy import DateTime,ForeignKey,Integer,JSON,Text
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.database import Base
class AnswerEvaluationRecord(Base):
    __tablename__="answer_evaluations"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    session_id:Mapped[int]=mapped_column(ForeignKey("interview_sessions.id"),nullable=False)
    question:Mapped[str]=mapped_column(Text,nullable=False)
    answer:Mapped[str]=mapped_column(Text,nullable=False)
    evaluation:Mapped[dict]=mapped_column(JSON,nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)
    interview_session:Mapped["InterviewSession"]=relationship("InterviewSession",back_populates="answer_evaluations")
