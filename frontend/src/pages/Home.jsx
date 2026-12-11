import { useState,useEffect } from "react";
import API from "../services/api";

function Home(){
    const[backendstatus, setBackendStatus] = useState("Checking...");
    useEffect(()=>{
        API.get("health/").then((response)=>{
            setBackendStatus(response.data.message)
        })
        .catch((error)=>{
            console.error(error);
            setBackendStatus("Backend connection Failed!");
        });
    },[]);

    return(
        <div>
            <h1>Chatvocate</h1>
            <h2>The IPC Expert</h2>

            <p>Backend Status:</p>
            <p>{backendstatus}</p>
        </div>
    );
}

export default Home;