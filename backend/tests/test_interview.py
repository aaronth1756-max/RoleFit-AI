from app.models.resume import Resume
from app.models.interview_session import InterviewSession
from app.schemas.resume import ResumeAnalysis
from app.schemas.interview import InterviewQuestionSet
def test_interview_questions_Are_generated_and_saved(client,db_session,monkeypatch):
    resume_analysis = ResumeAnalysis(
        full_name="Test Candidate",
        email="test@example.com",
        phone="123456789",
        professional_summary="A Python developer.",
        skills=["Python", "SQL", "FastAPI"],
        education=[],
        experience=[],
        projects=[]
    )
    resume=Resume(
        filename="test_resume.pdf",
        page_count=1,
        extracted_text="Test candidate is a python developer",
        analysis=resume_analysis.model_dump()
    )
    db_session.add(resume)
    db_session.commit()
    db_session.refresh(resume)
    def fake_generate_interview_questions(resume,job_description)->InterviewQuestionSet:
        return InterviewQuestionSet(
            technical_questions=[
                "Explain Python dictionaries.",
                "What is an API?"
            ],
            hr_questions=[
                "Tell me about yourself."
            ],
            project_questions=[
                "Explain your most recent project."
            ]
        )
        monkeypatch.setattr("app.main.generate_interview_questions",fake_generate_interview_questions)
        response=client.post(
            "/api/interview/questions",
            json={
                "resume_id":resume.id,
                "job_description": (
                    "Software Engineer role requiring Python, "
                    "REST APIs, SQL databases, problem-solving "
                    "and teamwork."
                )
            }
        )
        assert response.status_code==200
        data=response.json()
        assert data["session_id"]>0
        assert len(data["technical_questions"])==2
        assert len(data["hr_questions"])==1
        assert len(data["project_questions"])==1
        saved_session=db_session.get(InterviewSession,data["session_id"])
        assert saved_resume is not None
        assert saved_resume.resume_id==resume.id
        assert "Software Engineer" in saved_session.job_description
        assert len(saved_session.questions["technical_questions"])==2
def test_interview_questions_reject_nonexistent_resume(client):
    response = client.post(
        "/api/interview/questions",
        json={
            "resume_id": 999999,
            "job_description": (
                "Software Engineer requiring Python, SQL, "
                "REST APIs and problem-solving skills."
            )
        }
    )
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert data["detail"] == "Resume not found in the database"
