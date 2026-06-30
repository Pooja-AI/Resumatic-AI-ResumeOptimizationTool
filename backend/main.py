"""
main.py
-------
FastAPI backend for the AI Resume Optimization Tool.

Endpoints:
  GET  /api/health              -> health + which LLM backend is active
  POST /api/analyze              -> analyze a resume (file upload OR raw text) vs a job description
  POST /api/analyze-text         -> analyze resume text only (JSON body)

Run locally:
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000
"""

from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from file_parser import extract_text
from llm_client import OLLAMA_HOST, OLLAMA_MODEL, analyze_resume

app = FastAPI(
    title="AI Resume Optimization Tool API",
    description="Open-source-LLM-powered resume analysis, ATS scoring, and rewrite suggestions.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeTextRequest(BaseModel):
    resume_text: str = Field(..., min_length=20, description="Plain text of the resume")
    job_description: Optional[str] = Field("", description="Target job description, optional")


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "llm_backend": "ollama",
        "ollama_host": OLLAMA_HOST,
        "ollama_model": OLLAMA_MODEL,
        "note": "If Ollama is unreachable, requests automatically fall back to a rule-based offline analyzer.",
    }


@app.post("/api/analyze-text")
async def analyze_text(payload: AnalyzeTextRequest):
    if not payload.resume_text.strip():
        raise HTTPException(status_code=400, detail="resume_text cannot be empty.")

    result, mode = await analyze_resume(payload.resume_text, payload.job_description or "")
    return {"mode": mode, "analysis": result}


@app.post("/api/analyze")
async def analyze_file(
    file: UploadFile = File(...),
    job_description: str = Form(""),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded.")

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(file_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 5MB).")

    try:
        resume_text = extract_text(file.filename, file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract any text from the uploaded file.")

    result, mode = await analyze_resume(resume_text, job_description or "")
    return {
        "mode": mode,
        "filename": file.filename,
        "extracted_word_count": len(resume_text.split()),
        "analysis": result,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
