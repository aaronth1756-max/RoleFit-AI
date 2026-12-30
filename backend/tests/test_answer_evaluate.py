from app.models.resume import Resume
from app.models.interview_session import InterviewSession
from app.models.answer_evaluation import AnswerEvaluationRecord
from app.schemas.resume import ResumeAnalysis
from app.schemas.interview import AnswerEvaluation
def test_answer_evaluation_is_generated_and_Saved(client,db_session,monkeypatch):
    resume_analysis = ResumeAnalysis(
        full_name="Test Candidate",
        email="test@example.com",
        phone="123456789",
        professional_summary="A Python developer.",
        skills=["Python", "SQL"],
        education=[],
        experience=[],
        projects=[]
    )
    resume = Resume(
        filename="test_resume.pdf",
        page_count=1,
        extracted_text="Test Candidate is a Python developer.",
        analysis=resume_analysis.model_dump()
    )
    db_session.add(resume)
    db_session.commit()
    db_session.refresh(resume)
    session = InterviewSession(
        resume_id=resume.id,
        job_description="Python Developer requiring Python and SQL.",
        questions={
            "technical_questions": ["Explain Python dictionaries."],
            "hr_questions": ["Tell me about yourself."],
            "project_questions": ["Explain your recent project."]
        }
    )
    db_session.add(session)
    db_session.commit()
    db_session.refresh(session)
    def fake_evaluate_interview_answer(
        resume, job_description, question, answer
    ) -> AnswerEvaluation:

        return AnswerEvaluation(
            score=8,
            overall_feedback="Good understanding of the concept.",
            strengths=["Correct explanation", "Clear communication"],
            improvement_areas=["Include a practical example"],
            suggested_answer=(
                "A Python dictionary stores data as key-value pairs."
            )
        )
        monkeypatch.setattr(
            "app.main.evaluate_interview_answer",fake_evaluate_interview_answer
        )
        response=client.post(
            "/api/interview/evaluate",
            json={
                "session_id":session.id,
                "question":"Explain Python dictionaries",
                "answer":"A dictionary stores information in key-value pairs"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["evaluation_id"] > 0
        assert data["score"] == 8
        assert data["overall_feedback"] == "Good understanding of the concept."
        assert len(data["strengths"]) == 2
        saved_evaluation = db_session.get(
            AnswerEvaluationRecord,
            data["evaluation_id"]
        )
        assert saved_evaluation is not None
        assert saved_evaluation.session_id == session.id
        assert saved_evaluation.question == "Explain Python dictionaries."
        assert "key-value pairs" in saved_evaluation.answer
        assert saved_evaluation.evaluation["score"] == 8
def test_answer_evaluation_rejects_nonexistent_session(client):
    response = client.post(
        "/api/interview/evaluate",
        json={
            "session_id": 999999,
            "question": "Explain Python dictionaries.",
            "answer": "A dictionary stores data in key-value pairs."
        }
    )
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
