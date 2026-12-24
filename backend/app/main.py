from fastapi import FastAPI,File,UploadFile,HTTPException
import pymupdf 
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(
    title="RoleFitAI",
    description="AI powered resume analysis and interview preparation",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_headers=["*"],
    allow_methods=["*"],
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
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
async def resume_upload(file:UploadFile=File(...)):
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
        return{
            "filename":file_name,
            "page_count":page_count,
            "extracted_text":extracted_text,
            "message":"Resume text extracted successfully"
        }
        
    finally:
        await file.close()
    
