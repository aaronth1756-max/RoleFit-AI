from pydantic import BaseModel,Field
class InterviewPreparationRequest(BaseModel):
    resume_id:int=Field(gt=0)
    job_description:str=Field(
        min_length=30,
        max_length=12000,
        description="The job description for interview preparation"
    )
class InterviewQuestionSet(BaseModel):
    technical_questions:list[str]=Field(
        description="Technical interview questions based on the candidates skills and job requirements"
    )
    hr_questions:list[str]=Field(
        description="HR interview questions relevant to the candidate and role"
    )
    project_questions:list[str]=Field(
        description="Interview questions based on the candidates actual resume analysis"
    )
class InterviewPreperationResponse(BaseModel):
    session_id:int
    technical_questions:list[str]
    hr_questions:list[str]
    project_questions:list[str]
class AnswerEvaluationRequest(BaseModel):
    session_id:int=Field(gt=0)
    question:str=Field(
        min_length=1,
        max_length=2000
    )
    answer:str=Field(
        min_length=1,
        max_length=5000
    )
class AnswerEvaluationResponse(BaseModel):
    evaluation_id:int
    score:int
    overall_feedback:str
    strengths:list[str]
    improvement_areas:list[str]
    suggested_answer:list[str]
class AnswerEvaluation(BaseModel):
    score:int=Field(
        ge=0,
        le=100,
        description="An indicative score for the candidates answer"
    )
    overall_feedback:str=Field(
        description="Overall evaluation of the candidates answer"
    )
    strengths:list[str]=Field(
        description="What the candidate did well in the answer"
    )
    improvement_areas:list[str]=Field(
        description="Areas where the candidate can improve"
    )
    suggested_answer:list[str]=Field(
        description="An example of a stronger answer to the question"
    )