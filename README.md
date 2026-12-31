# RoleFit AI

**AI-Powered Resume Analysis, Job Matching and Interview Preparation**

RoleFit AI is a full-stack AI-powered application that helps candidates analyse their resumes, evaluate their alignment with job descriptions, prepare for interviews and receive feedback on their answers.

## Features

### 1. AI Resume Analysis
- Upload resumes in PDF format.
- Extract text using PyMuPDF.
- Extract structured candidate information using Google's Gemini API.
- Identify personal information, skills, education, work experience and projects.
- Supports PDF files up to 5 MB.

### 2. Job Description Matching
- Compare a candidate's resume against a job description.
- Generate an estimated match score from 0–100.
- Identify matched and missing skills.
- Provide practical improvement suggestions.

### 3. AI Interview Preparation
- Generate personalized technical interview questions.
- Generate HR interview questions.
- Generate project-specific questions based on the candidate's resume.
- Tailor questions to the selected job description.

### 4. AI Answer Evaluation
- Submit answers to generated interview questions.
- Receive an indicative score from 0–100.
- Identify strengths and improvement areas.
- Receive suggested answers for improvement.

### 5. Database Persistence
- Store uploaded resume analyses.
- Save interview preparation sessions.
- Store candidate answers and evaluation results.
- Support SQLite for local development and PostgreSQL for production configuration.

## Screenshots

### Home
![RoleFit AI Home](screenshots/home.png)

### Resume Analysis
![Resume Analysis](screenshots/resume-analysis.png)

### Job Matching
![Job Matching](screenshots/job-matching.png)

### Interview Preparation
![Interview Preparation](screenshots/interview-preparation.png)

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Backend | Python, FastAPI |
| AI Integration | Google Gemini API, Google Gen AI SDK |
| Data Validation | Pydantic |
| PDF Processing | PyMuPDF |
| Database | SQLite, PostgreSQL |
| ORM | SQLAlchemy |
| Testing | Pytest, FastAPI TestClient |
| Version Control | Git, GitHub |

## Architecture

```text
                React Frontend
                      |
                      | HTTP Requests
                      v
                FastAPI Backend
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
      Resume      Job Matching   Interview
      Analysis                   Services
          |           |           |
          +-----------+-----------+
                      |
                      v
                 Gemini API
                      |
                      v
               SQLAlchemy ORM
                      |
                      v
              SQLite / PostgreSQL
```

## Project Structure

```text
RoleFit-AI/
|
|-- backend/
|   |-- app/
|   |   |-- models/
|   |   |-- schemas/
|   |   |-- services/
|   |   |-- database.py
|   |   |-- main.py
|   |
|   |-- tests/
|   |-- .env.example
|   |-- requirements.txt
|
|-- frontend/
|   |-- src/
|   |-- .env.example
|   |-- package.json
|
|-- .gitignore
|-- README.md
```

## Local Installation and Setup

### Prerequisites

- Python 3.12 or compatible version
- Node.js and npm
- A Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/aaronth1756-max/RoleFit-AI.git
cd RoleFit-AI
```

### 2. Set up the backend

```bash
cd backend

python3 -m venv .venv

source .venv/bin/activate

python -m pip install -r requirements.txt
```

Create the backend environment file:

```bash
cp .env.example .env
```

Configure the following variables in `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Start the backend:

```bash
uvicorn app.main:app --reload --port 8000
```

The backend will be available at:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

### 3. Set up the frontend

Open a new terminal:

```bash
cd RoleFit-AI/frontend

npm install
```

Create the frontend environment file:

```bash
cp .env.example .env
```

Configure:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Start the frontend:

```bash
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/api/health` | Backend health check |
| POST | `/api/resume/upload` | Upload and analyse a PDF resume |
| POST | `/api/job/match` | Match a resume against a job description |
| POST | `/api/interview/questions` | Generate interview questions |
| POST | `/api/interview/evaluate` | Evaluate a candidate's answer |

## Database Design

RoleFit AI uses three primary database models:

- **Resume:** Stores uploaded resume information, extracted text and AI analysis.
- **InterviewSession:** Stores interview questions and the associated job description.
- **AnswerEvaluationRecord:** Stores candidate answers and their evaluation results.

The models are connected using SQLAlchemy relationships and foreign keys.

SQLite is used by default during local development. A PostgreSQL connection can be configured using the `DATABASE_URL` environment variable.

## Automated Testing

The backend includes automated tests using Pytest and FastAPI TestClient.

Run the test suite from the backend directory:

```bash
python -m pytest -v
```

The tests cover:

- Backend health checks.
- Resume upload and database persistence.
- Interview question generation and session persistence.
- Answer evaluation and persistence.
- Invalid PDF rejection.
- Missing resume handling.
- Missing interview session handling.

## Important Notes

- The resume processor extracts selectable PDF text. Scanned image-only PDFs may require OCR, which is not currently included.
- AI-generated scores and feedback are estimates and should be reviewed rather than treated as definitive assessments.
- Keep API keys and database credentials in environment variables. Never commit actual `.env` files or secrets to GitHub.

## 🚀 Live Demo

**Try RoleFit AI:** [https://rolefit-ai-frontend.onrender.com](https://rolefit-ai-frontend.onrender.com)

The application is deployed and supports the complete resume-to-interview workflow.

**Backend API:** [https://rolefit-ai-78kb.onrender.com](https://rolefit-ai-78kb.onrender.com)

**API Documentation:** [https://rolefit-ai-78kb.onrender.com/docs](https://rolefit-ai-78kb.onrender.com/docs)

## ☁️ Deployment Architecture

RoleFit AI is deployed using the following services:

| Component | Platform | Purpose |
|---|---|---|
| Frontend | Render Static Site | Hosts the React application |
| Backend | Render Web Service | Runs the FastAPI application |
| Database | Neon PostgreSQL | Stores resumes, interview sessions and answer evaluations |
| AI Services | Google Gemini API | Powers resume analysis, job matching and interview feedback |

### Production Workflow

1. Users access the React frontend through the deployed Render Static Site.
2. The frontend communicates with the FastAPI backend through HTTP requests.
3. The backend processes requests and communicates with Google Gemini for AI-powered functionality.
4. SQLAlchemy manages database operations with Neon PostgreSQL.
5. Results are returned to the frontend and displayed to the user.

**Deployment Configuration:** Environment variables are used to configure API URLs, database connections, CORS origins and AI credentials. Sensitive credentials are not stored in the repository.

## Author

Developed as a full-stack AI project integrating React, FastAPI, Gemini and SQLAlchemy.

**GitHub Repository:**
https://github.com/aaronth1756-max/RoleFit-AI