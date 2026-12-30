from datetime import datetime,timezone
from sqlalchemy import DateTime,Integer,String,Text,JSON
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.database import Base
class Resume(Base):
    __tablename__="resumes"
    id:Mapped[int]=mapped_column(
        Integer,
        primary_key=True
    )
    filename:Mapped[str]=mapped_column(String(255),nullable=False)
    page_count:Mapped[int]=mapped_column(Integer,nullable=False)
    extracted_text:Mapped[str]=mapped_column(Text,nullable=False)
    analysis:Mapped[dict]=mapped_column(JSON,nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)
    interview_sessions:Mapped[list["InterviewSession"]]=relationship("InterviewSession",back_populates="resume",cascade="all,delete-orphan")