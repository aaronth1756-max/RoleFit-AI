import {useState,useEffect} from "react";
import "./App.css";
const API_BASE_URL=import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
function App(){
  const [interviewSessionId,setInterviewSessionId]=useState(null);
  const [backendState,setBackendState]=useState("Checking...");
  const [message,setMessage]=useState("");
  const [selectedFile,setSelectedFile]=useState(null);
  const [uploadError,setUploadError]=useState("");
  const [uploadResult,setUploadResult]=useState(null);
  const [isUploading,setIsUploading]=useState(false);
  const [jobDescription,setJobDescription]=useState("");
  const [jobMatchResult,setJobMatchResult]=useState(null);
  const [jobMatchError,setJobMatchError]=useState("");
  const [isMatching,setIsMatching]=useState(false);
  const [interviewQuestions,setInterviewQuestions]=useState(null);
  const [interviewError,setInterviewError]=useState("");
  const [isGeneratingQuestions,setIsGeneratingQuestions]=useState(false);
  const [selectedQuestion,setSelectedQuestion]=useState("");
  const [candidateAnswer,setCandidateAnswer]=useState("");
  const [answerEvaluation,setAnswerEvaluation]=useState(null);
  const [evaluationError,setEvaluationError]=useState("");
  const [isEvaluating,setIsEvaluating]=useState(false);
  useEffect(()=>{
    async function checkBackend(){
      try{
        const response=await fetch(`${API_BASE_URL}/api/health`);
        if(!response.ok){
          throw new Error("Backend connection failed");
        }
        const data=await response.json();
        setBackendState(data.status);
        setMessage(data.application);
      }
      catch(error){
        setBackendState("Disconnected");
        setMessage(error.message);
      }
    }
    checkBackend();
  },[]);
  function handleInput(event){
    const file=event.target.files[0];
    setSelectedFile(file || null);
    setUploadError("");
    setUploadResult(null);
  }
  async function handleUpload(){
    if(!selectedFile){
      setUploadError("Please select a PDF first");
      return;
    }
    if(!selectedFile.name.toLowerCase().endsWith(".pdf")){
      setUploadError("Only PDF files are allowed");
      return;
    }
    if(selectedFile.size > 5*1024*1024){
      setUploadError("PDF size must not exceed 5 MB");
      return;
    }
    const formdata=new FormData();
    formdata.append("file",selectedFile);
    setIsUploading(true);
    setUploadError("");
    setUploadResult(null);
    try{
      const response=await fetch(`${API_BASE_URL}/api/resume/upload`,{
        method:"POST",
        body:formdata
      });
      const data=await response.json();
      if(!response.ok){
        throw new Error(data.detail || "Resume Upload Failed");
      }
      setUploadResult(data);
    }
    catch(error){
      setUploadError(error.message);
    }
    finally{
      setIsUploading(false);
    }
  }
  async function handleJobMatch(){
    if(!uploadResult?.analysis){
      setJobMatchError("Please upload and analyze your resume first");
      return;
    }
    if(jobDescription.trim().length<30){
      setJobMatchError("Please enter a job secription containing at least 30 characters");
      return;
    }
    setIsMatching(true);
    setJobMatchError("");
    setJobMatchResult(null);
    try{
      const response=await fetch(
        `${API_BASE_URL}/api/job/match`,
        {
          method:"POST",
          headers:{
            "Content-Type":"application/json"
          },
          body:JSON.stringify({
            resume:uploadResult.analysis,
            job_description:jobDescription
          })
        }
      );
      const data=await response.json();
      if(!response.ok){
        throw new Error(data.detail || "Job Matching failed");
      }
      setJobMatchResult(data);
    }
    catch(error){
      setJobMatchError(error.message);
    }
    finally{
      setIsMatching(false);
    }
  }
  async function handleGenerateQuestions(){
    if(!uploadResult?.analysis){
      setInterviewError("Please upload and analyze your resume first");
      return;
    }
    if(jobDescription.trim().length<30){
      setInterviewError("Please enter a valid job description first");
      return;
    }
    setIsGeneratingQuestions(true);
    setInterviewError("");
    setInterviewQuestions(null);
    setInterviewSessionId(null);
    setSelectedQuestion("");
    setCandidateAnswer("");
    setAnswerEvaluation(null);
    setEvaluationError("");
    try{
      const response=await fetch(
        `${API_BASE_URL}/api/interview/questions`,
        {
          method:"POST",
          headers:{
            "Content-Type":"application/json"
          },
          body:JSON.stringify({
            resume_id:uploadResult.resume_id,
            job_description:jobDescription
          })
        }
      );
      const data=await response.json();
      if(!response.ok){
        throw new Error(data.detail || "Question generation failed");
      }
      setInterviewQuestions(data);
      setInterviewSessionId(data.session_id);
    }
    catch(error){
      setInterviewError(error.message);
    }
    finally{
      setIsGeneratingQuestions(false);
    }
  }
  async function handleEvaluateAnswer(){
    if(!interviewSessionId){
      setEvaluationError("Please generate interview questions first");
      return;
    }
    if(!selectedQuestion){
      setEvaluationError("Please select a question first");
      return;
    }
    if(!candidateAnswer.trim()){
      setEvaluationError("Please enter your answer");
      return;
    }
    setIsEvaluating(true);
    setEvaluationError("");
    setAnswerEvaluation(null);
    try{
      const response=await fetch(
        `${API_BASE_URL}/api/interview/evaluate`,
        {
          method:"POST",
          body:JSON.stringify({
            session_id:interviewSessionId,
            question:selectedQuestion,
            answer:candidateAnswer
          }
          ),
          headers:{
            "Content-Type":"application/json"
          }
        }
      );
      const data=await response.json();
      if(!response.ok){
        throw new Error(data.detail || "Answer Evaluation failed");
      }
      setAnswerEvaluation(data);
    }
    catch(error){
      setEvaluationError(error.message);
    }
    finally{
      setIsEvaluating(false);
    }
  }
  const analysis=uploadResult?.analysis;
  return(
    <main className="app">
      <header className="app-header">
        <h1>RoleFit AI</h1>
        <p>AI-Powered Resume Analysis and Interview Preparation</p>
      </header>
      <section className="status-card">
        <h2>Backend Connection</h2>
        <h3 className={backendState === "Healthy" ? "success" : "error"}>{backendState}</h3>
        <p>{message}</p>
      </section>
      <section className="upload-card">
        <h2>Upload Your Resume</h2>
        <p>Select your resume in PDF format (Maximum 5 MB)</p>
        <input type="file" accept=".pdf,application/pdf" onChange={handleInput}/>
        {selectedFile && (
          <p className="selected-file">Selected:{selectedFile.name}</p>
        )}
        <button type="button" onClick={handleUpload} disabled={!selectedFile || isUploading ? true : false}>
          {isUploading ? "Uploading..." : "Upload and Extract text"}
        </button>
        {uploadError && (
          <p className="error-message" role="alert">
            {uploadError}
          </p>
        )}
        {uploadResult && (
          <div className="results">
            <h3>Resume Processed</h3>
            <p>
              <strong>Filename:</strong>
              {uploadResult.filename}
            </p>
            <p>
              <strong>Pages:</strong>
              {uploadResult.page_count}
            </p>
            <p>{uploadResult.message}</p>
            {analysis?(
              <div className="analysis-section">
                <h2>AI Resume Analysis</h2>
                <div className="analysis-card">
                  <h3>Personal Information</h3>
                  <p><strong>Name:</strong>{analysis.full_name || "Not provided"}</p>
                  <p><strong>Email</strong>{analysis.email || "Not provided"}</p>
                  <p><strong>Phone</strong>{analysis.phone || "Not provided"}</p>
                </div>

                <div className="analysis-card">
                  <h3>Professional Summary</h3>
                  <p>{analysis.professional_summary || "Not provided"}</p>
                </div>

                <div className="analysis-card">
                  <h3>Skills</h3>
                  {analysis.skills?.length>0?(
                    <div className="skills-list">
                      {analysis.skills.map((skill,index)=>(
                        <span className="skill-tag" key={`${skill}-${index}`}>
                          {skill}
                        </span>
                      ))}
                    </div>
                  ):(
                    <p>No skills identified</p>
                  )}
                </div>

                <div className="analysis-card">
                  <h3>Education</h3>
                  {analysis.education?.length>0?(
                    analysis.education.map((entry,index)=>(
                      <div key={index} className="entry">
                        <p><strong>Qualification: </strong>{entry.qualification}</p>
                        <p><strong>Institution: </strong>{entry.institution}</p>
                        <p><strong>Graduation: </strong>{entry.graduation_year}</p>
                      </div>
                    ))
                  ):(
                    <p>No education details identified</p>
                  )}
                </div>

                <div className="analysis-card">
                  <h3>Work Experience</h3>
                  {analysis.experience?.length>0?(
                    analysis.experience.map((entry,index)=>(
                      <div key={index} className="entry">
                        <h4>{entry.job_title}</h4>
                        <p><strong>{entry.company || "Not identified"}</strong></p>
                        <p><strong>{entry.duration || "Not identified"}</strong></p>
                        <strong>Responsibilities:</strong>
                        {entry.responsibilities?.length>0?(
                          <ul>
                            {entry.responsibilities.map((item,i)=>(
                              <li key={i}>{item}</li>
                            ))}
                          </ul>
                        ):(
                          <p>No responsibilities identified</p>
                        )}
                      </div>
                    ))
                  ):(
                    <p>No work experience identified</p>
                  )}
                </div>

                <div className="analysis-card">
                  <h3>Projects</h3>
                  {analysis.projects?.length>0?(
                    analysis.projects.map((project,index)=>(
                      <div key={index} className="entry">
                        <h4>{project.name}</h4>
                        <p>{project.description}</p>
                        <strong>Technologies</strong>
                        <div className="skills-list">
                          {project.technologies?.map((tech,i)=>(
                            <span className="skill-tag" key={i}>
                              {tech}
                            </span>
                          ))}
                        </div>
                      </div>
                    ))
                  ):(
                    <p>No projects identified</p>
                  )}
                </div>
              </div>
            ):(
              <p className="info-message">AI Analysis is unavailable. The PDF may contain no selectable text.</p>
            )}

            {analysis && (
              <div className="job-match-section">
                <h2>Match Your Resume With a Job</h2>
                <p>Paste the job description below to see how well your resume matches the role</p>
                <textarea value={jobDescription} onChange={(event)=>{
                  setJobDescription(event.target.value);
                  setJobMatchResult(null);
                  setJobMatchError("");
                }} placeholder="Paste the complete job description here..."
                rows={8}/>
                <button type="button" onClick={handleJobMatch} disabled={isMatching || jobDescription.trim().length<30}>
                  {isMatching ? "Analyzing Job Match.." : "Analyze Job Match"}
                </button>
                {jobMatchError && (
                  <p className="error-message" role="alert">
                    {jobMatchError}
                  </p>
                )}

                {jobMatchResult && (
                  <div className="job-match-results">
                    <h2>Job Match Results</h2>
                    <div className="analysis-card">
                      <h3>Estimated Match Score</h3>
                      <p className="match-score">
                        {jobMatchResult.match_score} %
                      </p>
                      <p>{jobMatchResult.match_summary}</p>
                    </div>

                    <div className="analysis-card">
                      <h3>Matched Skills</h3>
                      {jobMatchResult.matched_skills.length > 0 ?(
                        <ul>
                          {jobMatchResult.matched_skills.map((skill,index)=>(
                            <li key={index}>{skill}</li>
                          ))}
                        </ul>
                      ):(
                        <p>No matching skills identified</p>
                      )}
                    </div>

                    <div className="analysis-card">
                      <h3>Missing Skills</h3>
                      {jobMatchResult.missing_skills.length>0?(
                        <ul>
                          {jobMatchResult.missing_skills.map((skill,index)=>(
                            <li key={index}>{skill}</li>
                          ))}
                        </ul>
                      ):(
                        <p>No missing skills identified</p>
                      )}
                    </div>

                    <div className="analysis-card">
                      <h3>Improvement Suggestions</h3>
                      {jobMatchResult.improvement_suggestions.length>0 ? (
                        <ul>
                          {jobMatchResult.improvement_suggestions.map((sug,index)=>(
                            <li key={index}>{sug}</li>
                          ))}
                        </ul>
                      ):(
                        <p>No suggestions available</p>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )}

            {analysis && (
              <div className="interview-section">
                <h2>AI Interview Preparation</h2>
                <p>Generate Personalised interview questions based on your resume and the job description</p>
                <button type="button" onClick={handleGenerateQuestions} disabled={isGeneratingQuestions || jobDescription.trim().length<30}>
                  {isGeneratingQuestions ? "Generating questions..." : "Generate Interview questions"}
                </button>
                {interviewError && (
                  <p className="error-message" role="alert">
                    {interviewError}
                  </p>
                )}
{console.log(interviewQuestions)}
                {interviewQuestions && (
                  <div className="interview-results">
                    <h2>Generated Interview Questions</h2>
                    <div className="analysis-card">
                      <h3>Technical Questions</h3>
                      <ol>
                        {interviewQuestions.technical_questions.map((question,index)=>(
                          <li key={index}>
                            <button type="button" className="question-button" onClick={()=>{
                              setSelectedQuestion(question);
                              setCandidateAnswer("");
                              setAnswerEvaluation(null);
                              setEvaluationError("");
                            }}>
                              {question}
                            </button>
                            </li>
                        ))}
                      </ol>
                    </div>

                    <div className="analysis-card">
                      <h3>HR Questions</h3>
                      <ol>
                        {interviewQuestions.hr_questions.map((question,index)=>(
                          <li key={index}>
                            <button type="button" className="question-button" onClick={()=>{
                              setSelectedQuestion(question);
                              setCandidateAnswer("");
                              setAnswerEvaluation(null);
                              setEvaluationError("");
                            }}>
                              {question}
                            </button>
                            </li>
                        ))}
                      </ol>
                    </div>

                    <div className="analysis-card">
                      <h3>Project Questions</h3>
                      {interviewQuestions.project_questions.length>0 ? (
                        <ol>
                        {interviewQuestions.project_questions?.map((question,index)=>(
                          <li key={index}>
                            <button type="button" className="question-button" onClick={()=>{
                              setSelectedQuestion(question);
                              setCandidateAnswer("");
                              setAnswerEvaluation(null);
                              setEvaluationError("");
                            }}>
                              {question}
                            </button>
                            </li>
                        ))}
                      </ol>
                      ):(
                        <p>No project questions were generated</p>
                      )}
                    </div>

                    <div className="analysis-card">
                      <h3>Practise your Answers</h3>
                      {selectedQuestion ? (
                        <>
                        <p><strong>Selected Question</strong></p>
                        <p>{selectedQuestion}</p>
                        <textarea
                        value={candidateAnswer}
                        onChange={(event)=>{
                          setCandidateAnswer(event.target.value);
                          setAnswerEvaluation(null);
                          setEvaluationError("");
                        }}
                        placeholder="Type your answer here..."
                        rows={6}
                        />
                        <button
                        type="button"
                        onClick={handleEvaluateAnswer}
                        disabled={isEvaluating || !candidateAnswer.trim()}>
                          {isEvaluating ? "Evaluating Your Answer" : "Evaluate My Answer"}</button>

                        </>
                      ):(
                        <p>Select any question to start practising</p>
                      )}
                      {evaluationError && (
                        <p className="error-message" role="alert">{evaluationError}</p>
                      )}
                    </div>
                  {answerEvaluation && (
                    <div className="evaluation-results">
                      <h2>AI Answer Evaluation</h2>
                      <div className="analysis-card">
                        <h3>Answer Score</h3>
                        <p className="evaluation-score">{answerEvaluation.score}/100</p>
                        <p>{answerEvaluation.overall_feedback}</p>
                      </div>
                      <div className="analysis-card">
                        <h3>Strengths</h3>
                        <ul>
                          {answerEvaluation.strengths.map((item,index)=>(
                            <li key={index}>{item}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="analysis-card">
                        <h3>Areas for improvement</h3>
                        <ul>
                          {answerEvaluation.improvement_areas.map((item,index)=>(
                            <li key={index}>{item}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="analysis-card">
                        <h3>Suggested Answer</h3>
                        <p>{answerEvaluation.suggested_answer}</p>
                      </div>
                    </div>
                  )}
                  </div>
                )}
              </div>
            )}
            <details className="extracted-text-section">
              <summary>View extracted Resume Text</summary>
              <pre className="extracted-text">
                {uploadResult.extractedtext || "No selectable text found"}
              </pre>
            </details>
          </div>
        )}
      </section>
    </main>
  );
}
export default App;