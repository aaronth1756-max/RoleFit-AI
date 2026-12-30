from pydantic import BaseModel,Field
class EducationEntry(BaseModel):
    qualification:str=Field(
        description="Degree,course,or qualification"
    )
    institution:str=Field(
        description="Name of the educational institution"
    )
    graduation_year:str=Field(
        description="Graduation year,if available"
    )
class ExperienceEntry(BaseModel):
    job_title:str=Field(
        description="JOb title or professional role"
    )
    company:str=Field(
        description="Company or organization name"
    )
    duration:str=Field(
        description="Employment duration if available"
    )
    responsibilities:list[str]=Field(
        description="Responsibilities or achievements mentioned"
    )
class ProjectEntry(BaseModel):
    name:str=Field(
        description="Project name"
    )
    description:str=Field(
        description="DEscription of the project"
    )
    technologies:list[str]=Field(
        description="Technologies used in the project"
    )
class ResumeAnalysis(BaseModel):
    full_name:str=Field(
        description="Full name of the candidate"
    )
    email:str=Field(
        description="Email address."
    )
    phone:str=Field(
        description="Phone number"
    )
    professional_summary:str=Field(
        description="Professional summary if present"
    )
    skills:list[str]=Field(
        description="Technical and professional skills"
    )
    education:list[EducationEntry]
    experience:list[ExperienceEntry]
    projects:list[ProjectEntry]