from app.models.resume import Resume
from app.schemas.resume import ResumeAnalysis
import pymupdf
def test_resume_upload_saves_resume(client,db_session,monkeypatch):
    def fake_analyze_resume(resume_text:str)->ResumeAnalysis:
        return ResumeAnalysis(
            full_name="Test",
            email="test@gmail.com",
            phone="12345678",
            professional_summary="A test is being conducted do not panic",
            skills=["No skills"],
            education=[],
            experience=[],
            projects=[]
        )
    monkeypatch.setattr("app.main.analyze_resume",fake_analyze_resume)
    pdf_document=pymupdf.open()
    page=pdf_document.new_page()
    page.insert_text(
        (72,72),
        "Test Candidate\nTest1\nDo not panic"
    )
    pdf_bytes=pdf_document.tobytes()
    pdf_document.close()
    response=client.post(
        "/api/resume/upload",
        files={
            "file":(
                "test_resume.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )
    assert response.status_code==200
    data=response.json()
    assert data["filename"]=="test_resume.pdf"
    assert data["page_count"]==1
    assert data["resume_id"] > 0
    assert data["analysis"]["full_name"]=="Test"
    saved_resume=db_session.get(Resume,data["resume_id"])
    assert saved_resume is not None
    assert saved_resume.filename=="test_resume.pdf"
    assert "Test Candidate" in saved_resume.extracted_text
    assert saved_resume.analysis["full_name"]=="Test"
def test_resume_upload_rejects_non_pdf_file(client):
    response = client.post(
        "/api/resume/upload",
        files={
            "file": (
                "notes.txt",
                b"This is not a PDF file.",
                "text/plain"
            )
        }
    )
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data