from fastapi import FastAPI,File,UploadFile,HTTPException,Depends
from app.services.resume_analyzer import analyze_resume
from starlette.concurrency import run_in_threadpool
import pymupdf 
from fastapi.middleware.cors import CORSMiddleware
from app.schemas.job_match import JobMatchDescription,JobMatchAnalysis
from app.services.job_matcher import match_resume_to_job
import os
from app.schemas.interview import(
    InterviewPreparationRequest,
    InterviewPreperationResponse,
    InterviewQuestionSet,
    AnswerEvaluationRequest,
    AnswerEvaluation,
    AnswerEvaluationResponse
)
from app.services.interview_generator import generate_interview_question
from app.services.interview_evaluator import evaluate_interview_answer
from app.models.resume import Resume
from app.models.interview_session import InterviewSession
from app.models.answer_evaluation import AnswerEvaluationRecord
from app.database import Base,engine,get_db
from sqlalchemy.orm import Session
from app.schemas.resume import ResumeAnalysis
Base.metadata.create_all(bind=engine)
app=FastAPI(
    title="RoleFitAI",
    description="AI powered resume analysis and interview preparation",
    version="0.1.0"
)
FRONTEND_ORIGINS=os.getenv("FRONTEND_ORIGINS","http://localhost:5173,http://127.0.0.1:5173")
allowed_origins=[
    origin.strip()
    for origin in FRONTEND_ORIGINS.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_headers=["*"],
    allow_methods=["*"],
    allow_origins=allowed_origins,
    allow_credentials=True
)
@app.get("/")
def home():
    return {
        "message":"Welcome to RoleFit AI backend!"
    }
@app.get("/api/health")
def health():
    return {
        "status":"Healthy",
        "application":"RoleFit AI"
    }
MAX_FILE_SIZE=5*1024*1024
@app.post("/api/resume/upload")
async def resume_upload(file:UploadFile=File(...),db:Session=Depends(get_db)):
    file_name=file.filename or "resume.pdf"
    try:
        if not file_name.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )
        file_content=await file.read(MAX_FILE_SIZE+1)
        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded PDF is empty"
            )
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="PDF size must not exceed 5 MB"
            )
        if b"%PDF-" not in file_content[:1024]:
            raise HTTPException(
                status_code=400,
                detail="Not a valid PDF format"
            )
        try:
            with pymupdf.open(stream=file_content,filetype="pdf") as document:
                page_text=[]
                page_count=len(document)
                for page in document:
                    text=page.get_text("text")
                    page_text.append(text)
                extracted_text="\n".join(page_text).strip()
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail="Unable to read PDF. It may be damaged or password-protected"
            ) from exc
        if not extracted_text:
            return{
                "filename":file_name,
                "page_count":page_count,
                "extractedtext":"",
                "message":"No selectable text found this pdf may require OCR"
            }
        try:
            analysis=await run_in_threadpool(analyze_resume,extracted_text)
        except Exception as exc:
            print("Resume analysis error:",repr(exc))
            raise HTTPException(
                status_code=502,
                detail="Resume text was extracted but AI Analysis failed"
            )from exc

        resume_record=Resume(
            filename=file_name,
            page_count=page_count,
            extracted_text=extracted_text,
            analysis=analysis.model_dump()
        )
        try:
            db.add(resume_record)
            db.commit()
            db.refresh(resume_record)
        except Exception as exc:
            db.rollback()
            print("RESUME DATABASE ERROR",repr(exc))
            raise HTTPException(
                status_code=500,
                detail="Resume analysis succeeded,but saving to the database failed"
            )from exc
        return{
                "resume_id":resume_record.id,
                "filename":file_name,
                "page_count":page_count,
                "extractedtext":extracted_text,
                "message":"Resume uploaded and analyzed successfully",
                "analysis":analysis.model_dump()
            }
    finally:
        await file.close()
@app.post("/api/job/match",response_model=JobMatchAnalysis)
async def match_job(request:JobMatchDescription):
    try:
        result=await run_in_threadpool(match_resume_to_job,
        request.resume,request.job_description)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )from exc
    except Exception as exc:
        print("JOB MATCHING ERROR:",repr(exc))
        raise HTTPException(
            status_code=502,
            detail="Job Matching failed.Please try again"
        )from exc
    return result
@app.post("/api/interview/questions",
response_model=InterviewPreperationResponse)
async def generate_questions(request:InterviewPreparationRequest,db:Session=Depends(get_db)):
    resume_record=db.get(Resume,request.resume_id)
    if resume_record is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found in the database"
        )
    resume_data=ResumeAnalysis.model_validate(resume_record.analysis)
    try:
        result=await run_in_threadpool(
            generate_interview_question,
            resume_data,
            request.job_description
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc
    except Exception as exc:
        print("Interview generationerror",repr(exc))
        raise HTTPException(
            status_code=502,
            detail="Inteview question generation failed.Please try again"
        )from exc
    session_record=InterviewSession(resume_id=request.resume_id,job_description=request.job_description,questions=result.model_dump())
    try:
        db.add(session_record)
        db.commit()
        db.refresh(session_record)
    except Exception as exc:
        db.rollback()
        print("INTERVIEW SESSION DATABASE ERROR",repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Questions were generated,but saving the session failed"
        )from exc
    return InterviewPreperationResponse(session_id=session_record.id,**result.model_dump())
@app.post("/api/interview/evaluate",
response_model=AnswerEvaluationResponse)
async def evaluate_answer(request:AnswerEvaluationRequest,db:Session=Depends(get_db)):
    session_record=db.get(InterviewSession,request.session_id)
    if session_record is None:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found"
        )
    resume_data=ResumeAnalysis.model_validate(session_record.resume.analysis)
    try:
        result=await run_in_threadpool(
            evaluate_interview_answer,
            resume_data,
            session_record.job_description,
            request.question,
            request.answer
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )from exc
    except Exception as exc:
        print("ANSWER EVALUATION ERROR",repr(exc))
        raise HTTPException(
            status_code=502,
            detail="Interview answer evaluation failed.Please try again"
        )from exc
    evaluation_record=AnswerEvaluationRecord(
        session_id=session_record.id,
        question=request.question,
        answer=request.answer,
        evaluation=result.model_dump()
    )
    try:
        db.add(evaluation_record)
        db.commit()
        db.refresh(evaluation_record)
    except Exception as exc:
        db.rollback()
        print("ANSWER EVALUATION DATABASE ERROR",repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Answer was evaluated but saving the evaluation failed"
        )from exc
    return AnswerEvaluationResponse(evaluation_id=evaluation_record.id,**result.model_dump())
