import {useEffect,useState} from "react";
import "./App.css";

function App(){
  const [backendStatus,
    setBackendStatus
  ]=useState("Checking...");
  const [message,setMessage]=useState("");

  useEffect(()=>{
    async function checkBackend(){
      try{
        const response=await fetch(
          "http://localhost:8000/api/health"
        );
        if(!response.ok){
          throw new Error("Backend request failed");
        }
        const data=await response.json();
        setBackendStatus(data.status);
        setMessage(data.application);
      }
      catch(error){
        setBackendStatus("Disconnected");
        setMessage(error.message);
      }
    }
    checkBackend();
  },[]);
  return(
    <div className="app">
      <h1>RoleFIt AI</h1>
      <p>AI-Powered Resume Analysis and Interview Preparation</p>
      <div className="status-card">
        <h2>Backend Connection</h2>
        <h3>{backendStatus}</h3>
        <p>{message}</p>
      </div>
    </div>
  );
}
export default App;