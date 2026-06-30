import React, { useState, useRef } from "react";
import ScoreDial from "./components/ScoreDial.jsx";
import KeywordList from "./components/KeywordList.jsx";
import BulletRewrites from "./components/BulletRewrites.jsx";
import "./App.css";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

export default function App() {
  const [tab, setTab] = useState("file"); // 'file' | 'paste'
  const [file, setFile] = useState(null);
  const [resumeText, setResumeText] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null); // { mode, analysis, filename }
  const fileInputRef = useRef(null);
  const [dragActive, setDragActive] = useState(false);

  const handleFileChange = (f) => {
    if (!f) return;
    const okTypes = [".pdf", ".docx", ".txt"];
    if (!okTypes.some((ext) => f.name.toLowerCase().endsWith(ext))) {
      setError("Please upload a .pdf, .docx, or .txt file.");
      return;
    }
    setError("");
    setFile(f);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    handleFileChange(e.dataTransfer.files?.[0]);
  };

  const canSubmit = tab === "file" ? !!file : resumeText.trim().length > 20;

  async function handleAnalyze() {
    setError("");
    setResult(null);
    if (!canSubmit) {
      setError(
        tab === "file"
          ? "Please choose a resume file first."
          : "Please paste at least a few lines of resume text."
      );
      return;
    }
    setLoading(true);
    try {
      let res;
      if (tab === "file") {
        const formData = new FormData();
        formData.append("file", file);
        formData.append("job_description", jobDescription);
        res = await fetch(`${API_BASE}/analyze`, { method: "POST", body: formData });
      } else {
        res = await fetch(`${API_BASE}/analyze-text`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ resume_text: resumeText, job_description: jobDescription }),
        });
      }
      if (!res.ok) {
        const errBody = await res.json().catch(() => ({}));
        throw new Error(errBody.detail || `Request failed (${res.status})`);
      }
      const data = await res.json();
      setResult(data);
    } catch (e) {
      setError(e.message || "Something went wrong while analyzing your resume.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <header className="masthead">
        <div className="masthead-inner">
          <div className="brand">
            <span className="brand-mark">✎</span>
            <span className="brand-name">Resumatic</span>
          </div>
          <p className="brand-tag">AI margin notes for your resume — open-source LLM, zero gatekeeping.</p>
        </div>
      </header>

      <main className="layout">
        <section className="desk-card intake">
          <div className="card-eyebrow">Draft №1</div>
          <h1 className="headline">Get your resume marked up like an editor would.</h1>
          <p className="subhead">
            Upload a resume and (optionally) a job description. We'll score it for ATS
            compatibility, flag missing keywords, and rewrite weak bullet points —
            powered by a self-hosted open-source LLM.
          </p>

          <div className="tabs">
            <button className={`tab ${tab === "file" ? "tab-active" : ""}`} onClick={() => setTab("file")}>
              Upload file
            </button>
            <button className={`tab ${tab === "paste" ? "tab-active" : ""}`} onClick={() => setTab("paste")}>
              Paste text
            </button>
          </div>

          {tab === "file" ? (
            <div
              className={`dropzone ${dragActive ? "dropzone-active" : ""}`}
              onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
              onDragLeave={() => setDragActive(false)}
              onDrop={onDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,.txt"
                hidden
                onChange={(e) => handleFileChange(e.target.files?.[0])}
              />
              {file ? (
                <>
                  <div className="dropzone-file">📄 {file.name}</div>
                  <span className="muted small">Click or drop a new file to replace it</span>
                </>
              ) : (
                <>
                  <div className="dropzone-icon">↥</div>
                  <p>Drop your resume here, or click to browse</p>
                  <span className="muted small">.pdf · .docx · .txt — up to 5MB</span>
                </>
              )}
            </div>
          ) : (
            <textarea
              className="textarea"
              placeholder="Paste your resume text here…"
              rows={10}
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
            />
          )}

          <label className="field-label" htmlFor="jd">
            Job description <span className="muted small">(optional, improves accuracy)</span>
          </label>
          <textarea
            id="jd"
            className="textarea"
            placeholder="Paste the job posting here for keyword matching…"
            rows={6}
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
          />

          {error && <div className="error-banner">⚠ {error}</div>}

          <button className="btn-primary" onClick={handleAnalyze} disabled={loading}>
            {loading ? "Marking up your resume…" : "Analyze my resume"}
          </button>
        </section>

        <section className="desk-card results">
          {!result && !loading && (
            <div className="empty-state">
              <div className="empty-icon">𝍌</div>
              <p>Your editor's notes will appear here once you submit a resume.</p>
            </div>
          )}

          {loading && (
            <div className="empty-state">
              <div className="pen-loader" aria-hidden="true" />
              <p>Reading line by line and drafting feedback…</p>
            </div>
          )}

          {result && (
            <div className="results-inner">
              <div className="results-top">
                <ScoreDial score={result.analysis.ats_score} />
                <div className="results-meta">
                  <div className={`mode-pill ${result.mode === "llm" ? "mode-live" : "mode-demo"}`}>
                    {result.mode === "llm" ? "● Live LLM analysis" : "○ Offline demo mode"}
                  </div>
                  <p className="summary-text">{result.analysis.summary}</p>
                </div>
              </div>

              <div className="results-grid">
                <div className="margin-block">
                  <h3 className="block-title">Strengths</h3>
                  <ul className="note-list note-list-green">
                    {result.analysis.strengths.map((s, i) => <li key={i}>{s}</li>)}
                  </ul>
                </div>
                <div className="margin-block">
                  <h3 className="block-title">Needs work</h3>
                  <ul className="note-list note-list-red">
                    {result.analysis.weaknesses.map((s, i) => <li key={i}>{s}</li>)}
                  </ul>
                </div>
              </div>

              <div className="margin-block">
                <h3 className="block-title">Keyword match</h3>
                <KeywordList
                  matched={result.analysis.matched_keywords}
                  missing={result.analysis.missing_keywords}
                />
              </div>

              <div className="margin-block">
                <h3 className="block-title">Formatting suggestions</h3>
                <ul className="note-list">
                  {result.analysis.formatting_suggestions.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>

              {result.analysis.bullet_point_rewrites?.length > 0 && (
                <div className="margin-block">
                  <h3 className="block-title">Bullet point redlines</h3>
                  <BulletRewrites items={result.analysis.bullet_point_rewrites} />
                </div>
              )}

              <div className="margin-block">
                <h3 className="block-title">Section-by-section feedback</h3>
                <div className="section-feedback-grid">
                  {Object.entries(result.analysis.section_feedback || {}).map(([key, val]) => (
                    <div className="section-feedback-card" key={key}>
                      <h5>{key.replace(/_/g, " ")}</h5>
                      <p>{val}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>
      </main>

      <footer className="page-footer">
        <span>Resumatic · Runs entirely on open-source models via Ollama · No data leaves your machine in self-hosted mode</span>
      </footer>
    </div>
  );
}
