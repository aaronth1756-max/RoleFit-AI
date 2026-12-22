from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

#create fast api app
app=FastAPI(title="RoleFit AI API",
description="AI powered resume analysis and interview preparation",
version="0.1.0")

#allows communication with our react frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
#root endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to RoleFit AI backend!"
    }
#health check endpoint
@app.get("/api/health")
def health_check():
    return {
        "status":"healthy",
        "application":"RoleFit AI"
    }