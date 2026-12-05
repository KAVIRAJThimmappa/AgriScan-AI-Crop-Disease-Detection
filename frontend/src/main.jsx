import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Sprout, ScanLine, ShieldCheck, CloudSun, History, Upload, Leaf, Menu } from "lucide-react";
import "./style.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

function App() {
  const [health, setHealth] = useState(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [history, setHistory] = useState([]);

  async function refresh() {
    try {
      const h = await fetch(`${API}/api/health`).then(r => r.json());
      setHealth(h);
      const rows = await fetch(`${API}/api/history`).then(r => r.json());
      setHistory(rows);
    } catch {
      setHealth({status:"offline", ai_model_ready:false, message:"Cannot reach backend. Start Flask on port 5000."});
    }
  }
  useEffect(() => { refresh(); }, []);

  function chooseImage(f) {
    setResult(null); setError("");
    if (!f) return;
    if (!["image/jpeg","image/png","image/webp"].includes(f.type)) {
      setError("Please select a JPG, PNG, or WEBP image."); return;
    }
    if (f.size > 8 * 1024 * 1024) { setError("Image must be smaller than 8 MB."); return; }
    setFile(f); setPreview(URL.createObjectURL(f));
  }

  async function scan() {
    if (!file) { setError("Choose a leaf image first."); return; }
    setBusy(true); setError(""); setResult(null);
    const body = new FormData(); body.append("image", file);
    try {
      const response = await fetch(`${API}/api/predict`, {method:"POST", body});
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || data.error || "Prediction could not be completed.");
      setResult(data); await refresh();
    } catch (e) { setError(e.message); await refresh(); }
    finally { setBusy(false); }
  }

  return <div className="app">
    <aside className="sidebar">
      <div className="brand"><span className="brand-icon"><Sprout size={23}/></span><span>Agri<span>Scan</span><small>SMART CROP HEALTH</small></span></div>
      <div className="nav-label">WORKSPACE</div>
      <a className="nav active"><ScanLine size={18}/> Disease Detection</a>
      <a className="nav" href="#history"><History size={18}/> Scan History</a>
      <div className="side-note"><div className="note-icon"><ShieldCheck size={19}/></div><b>Grow with confidence</b><p>AI-assisted crop health screening for informed next steps.</p></div>
      <div className="sidebar-bottom"><span className="dot"></span> System status: {health?.status === "ok" ? "Connected" : "Offline"}</div>
    </aside>

    <main className="main">
      <header className="topbar"><div><span className="eyebrow">CROP INTELLIGENCE PLATFORM</span><h1>Crop Health Dashboard</h1></div><div className="top-right"><span className="status"><i className={health?.ai_model_ready ? "dot" : "dot amber"}></i>{health?.ai_model_ready ? "AI model ready" : "AI setup pending"}</span><div className="avatar">F</div></div></header>
      <section className="welcome"><div><div className="eyebrow light">WELCOME TO AGRISCAN</div><h2>Healthy crops. Better decisions.</h2><p>Upload a clear leaf photo to begin an AI-assisted crop health check.</p></div><div className="welcome-art"><Leaf size={86} strokeWidth={1}/></div></section>

      <section className="stats">
        <div className="stat"><div className="stat-icon green"><ScanLine/></div><div><small>TOTAL SCANS</small><strong>{history.length}</strong><span>Recent records</span></div></div>
        <div className="stat"><div className="stat-icon blue"><ShieldCheck/></div><div><small>AI MODEL</small><strong>{health?.ai_model_ready ? "Ready" : "Pending"}</strong><span>{health?.ai_model_ready ? "Inference enabled" : "Training required"}</span></div></div>
        <div className="stat"><div className="stat-icon gold"><CloudSun/></div><div><small>WEATHER SUPPORT</small><strong>Coming soon</strong><span>Cloud decision support</span></div></div>
      </section>

      <div className="section-heading"><div><span className="eyebrow">ANALYSIS TOOL</span><h3>Detect crop disease</h3><p>For best results, use a well-lit photo focused on one leaf.</p></div><span className="step-pill">STEP 01 / UPLOAD</span></div>
      <section className="workspace">
        <div className="upload-card">
          <div className="card-title"><div className="mini-icon"><Upload size={18}/></div><div><b>Upload leaf image</b><small>JPG, PNG or WEBP · Max 8 MB</small></div></div>
          <label className="dropzone">
            {preview ? <img src={preview} alt="Selected leaf preview"/> : <div className="upload-prompt"><div className="upload-icon"><Upload size={25}/></div><b>Drop your image here</b><span>or <u>browse files</u></span><small>Use a clear, close-up leaf photo</small></div>}
            <input type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>chooseImage(e.target.files?.[0])}/>
          </label>
          {file && <div className="file-row"><span>{file.name}</span><button className="text-button" onClick={()=>{setFile(null);setPreview("");setResult(null)}}>Remove</button></div>}
          <button className="primary" disabled={!file || busy} onClick={scan}>{busy ? "Analyzing..." : "Analyze crop image"} <span>→</span></button>
          {error && <div className="alert error">{error}</div>}
          
{result && (
  <>
    <div className="alert success">
      <b>Prediction: {result.prediction}</b>
      <br />
      Model score: {(result.confidence * 100).toFixed(1)}%
      <small>{result.note}</small>
    </div>

    {result.recommendations && (
      <div className="recommendations">
        <h3>🌱 Smart Crop Recommendations</h3>

        <div className="recommendation-section">
          <h4>🔍 Symptoms</h4>
          <p>{result.recommendations.symptoms}</p>
        </div>

        <div className="recommendation-section">
          <h4>🌿 Fertilizer Recommendations</h4>
          <ul>
            {result.recommendations.fertilizer?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>

        <div className="recommendation-section">
          <h4>🩺 Treatment & Management</h4>
          <ul>
            {result.recommendations.treatment?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>

        <div className="recommendation-section">
          <h4>🛡️ Prevention</h4>
          <ul>
            {result.recommendations.prevention?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>

        <p className="recommendation-warning">
          These are educational recommendations. Confirm fertilizer
          requirements through soil testing and consult an agricultural expert.
        </p>
      </div>
    )}
  </>
)}

          {!health?.ai_model_ready && <div className="alert info"><b>AI model setup required</b><small>{health?.message || "Start the backend and train the model using the README instructions."}</small></div>}
        </div>
        <div className="guide-card"><span className="eyebrow">PHOTO GUIDELINES</span><h3>Get a clearer result</h3><div className="guide-item"><span>01</span><div><b>Good lighting</b><p>Take the photo in natural daylight without harsh shadows.</p></div></div><div className="guide-item"><span>02</span><div><b>Focus on one leaf</b><p>Keep the affected area visible and avoid a busy background.</p></div></div><div className="guide-item"><span>03</span><div><b>Use a sharp image</b><p>Hold the camera steady and make sure the leaf is in focus.</p></div></div><div className="disclaimer">AI results are educational screening support, not a confirmed diagnosis or pesticide instruction.</div></div>
      </section>

      <section className="history" id="history"><div className="section-heading compact"><div><span className="eyebrow">YOUR ACTIVITY</span><h3>Recent scan history</h3></div><button className="refresh" onClick={refresh}>Refresh ↻</button></div>
        {history.length ? <div className="history-list">{history.map(row=><div className="history-row" key={row.id}><span className="history-symbol"><Leaf size={17}/></span><div><b>{row.result || "Image received — model not ready"}</b><small>{new Date(row.created_at).toLocaleString()}</small></div><span className={`tag ${row.status==="complete"?"ok":"pending"}`}>{row.status==="complete"?"Analyzed":"Pending"}</span></div>)}</div> : <div className="empty">No scans yet. Your submitted images will appear here.</div>}
      </section>
      <footer>AgriScan · College project prototype · AI outputs require field validation</footer>
    </main>
  </div>;
}
createRoot(document.getElementById("root")).render(<App/>);
