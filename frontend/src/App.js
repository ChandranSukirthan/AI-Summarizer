import React,{useState} from "react";
import axios from 'axios'
import './App.css';

function App() {
  const [text,setText]=useState("")
  const [summary,setSummary]=useState("")
  const [file,setFile]=useState(null)
  const [youTubeURL,setyoutubeURL]=useState("")
  const [mode,setMode]=useState('text')
  const [loading,setLoading]=useState(false)


  const handleSummarize=async()=>{
    setLoading(true)
    setSummary("")
    try{
      let res;
      if(mode==="text"){
        if(!text.trim()) return alert("Please Enter some Text")
           res=await axios.post("http://localhost:5000/summarize/text",{text})
      }
      else if(mode==="pdf"){
        if(!file) return alert("Please Upload a PDF file")
        const formData = new FormData()
        formData.append("file",file)
        res=await axios.post("http://localhost:5000/summarize/pdf",formData,{headers:{"Content-Type":"multipart/form-data"}})
      }

      else if(mode==='youtube'){
        if(!youTubeURL.trim()) return alert("Please Enter a Youtube URL")
        res=await axios.post("http://localhost:5000/summarize/youtube",{url:youTubeURL})
      }
      
      setSummary(res.data.summary)

    }catch(err){
      console.error(err)
      alert("Somethings went wrong")
    }
    
    setLoading(false)
  }
  

  return (
    <div className="App">
      <h1>🧠 AI Summarizer(Text,PDF,Youtube)</h1>
      <div className="mode-buttons">
        <button className={mode==="text"?"active":""}
        onClick={()=>setMode("text")}> Text </button>

        <button className={mode==="pdf"?"active":""}
        onClick={()=>setMode("pdf")}> PDF </button>

        <button className={mode==="youtube"?"active":""}
        onClick={()=>setMode("youtube")}> Youtube </button>

      </div>

    {mode==='text' &&(
      <textarea placeholder="Paste your text here..."
      rows="10" 
      value={text}
       onChange={(e)=>setText(e.target.value)}></textarea>
    )}


     {mode==='pdf' &&(
      <input type="file"
      accept="application/pdf"
      onChange={(e)=>setFile(e.target.files[0])}></input> 
    )}
    
     {mode==='youtube' &&(
  <input
    type="text"
    placeholder="Paste your youtube video url here..."
    value={youTubeURL}
    onChange={(e)=>setyoutubeURL(e.target.value)}
  />
  )}
   
  <button onClick={handleSummarize} disabled={loading}>
    {loading ? "Summarizing..." : "Summarize"}
  </button>

  
  {summary &&
  (
    <div className="summary">
    <h2> 📝Summary</h2>
    <p>{summary}</p>
    </div>
  )

  }


    </div>
  );
}

export default App;