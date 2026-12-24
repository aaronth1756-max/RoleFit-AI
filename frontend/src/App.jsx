import {useState,useEffect} from "react";
import "./App.css";

function App(){
  const [backendState,setBackendState]=useState("Checking...");
  const [message,setMessage]=useState("");

  const [selectedFile,setSelectedFile]=useState(null);
  const [uploadError,setUploadError]=useState("");
  const [uploadResult,setUploadResult]=useState(null);
  const [isUploading,setIsUploading]=useState(false);
  useEffect(()=>{
    async function checkBackend(){
      try{
        const response=await fetch("http://localhost:8000/api/health");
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
      const response=await fetch("http://localhost:8000/api/resume/upload",{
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
  return(
    <main className="app">
      <header className="app-header">
        <h1>RoleFi AI</h1>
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
            <h3>Extracted Resume Text</h3>
            <pre className="extracted-text">
              {uploadResult.extracted_text || "No selectable text found"}
            </pre>
          </div>
        )}
      </section>
    </main>
  );
}
export default App;