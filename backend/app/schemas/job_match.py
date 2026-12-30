from pydantic import BaseModel,Field
from app.schemas.resume import ResumeAnalysis
class JobMatchDescription(BaseModel):
    resume:ResumeAnalysis
    job_description:str=Field(
        min_length=30,
        max_length=12000,
        description="The job desription provided by the user"
    )
class JobMatchAnalysis(BaseModel):
    match_score:int=Field(
        ge=0,
        le=100,
        description="Estimated resume to job match score from 0 to 100"
    )
    match_summary:str=Field(
        description="A brief explanatio of how well the resume matches the job"
    )
    matched_skills:list[str]=Field(
        description="Skills present in the resume that matches the job requirements"
    )
    missing_skills:list[str]=Field(
        description="Important job requirements not identifies in the resume"
    )
    improvement_suggestions:list[str]=Field(
        description="Practical suggestions to improve alignment with the job"
    )