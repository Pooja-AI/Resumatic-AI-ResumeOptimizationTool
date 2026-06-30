"""
llm_client.py
--------------
Thin wrapper around an OPEN SOURCE LLM served locally via Ollama
(https://ollama.com). Ollama lets you run models like Llama 3.1,
Mistral, Phi-3, Gemma, etc. fully offline/self-hosted - no API keys,
no per-token cost, no vendor lock-in.

Default model: "llama3.1:8b"  (override with OLLAMA_MODEL env var)
Default host:  "http://localhost:11434" (override with OLLAMA_HOST env var)

If Ollama is unreachable (e.g. not installed yet, or you're running this
demo without a GPU/model pulled), the app automatically falls back to a
deterministic rule-based analyzer (see fallback_analyzer.py) so the API
never breaks the UI - it just runs in "offline/demo mode" and tells the
frontend which mode it used.

To enable real LLM output:
    1. Install Ollama:           https://ollama.com/download
    2. Pull a model:             ollama pull llama3.1:8b
    3. Run the server (default): ollama serve
    4. Start this backend - it will auto-detect Ollama and use it.
"""

import json
import os
import httpx

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
REQUEST_TIMEOUT = 60.0


SYSTEM_PROMPT = """You are an expert resume reviewer, ATS (Applicant \
Tracking System) specialist, and professional recruiter with 15 years \
of hiring experience. You analyze resumes against job descriptions and \
return STRICT JSON only - no markdown, no commentary, no code fences.

The JSON schema you must follow exactly:
{
  "ats_score": <integer 0-100>,
  "summary": "<2-3 sentence overall assessment>",
  "matched_keywords": ["keyword1", "keyword2", ...],
  "missing_keywords": ["keyword1", "keyword2", ...],
  "strengths": ["strength1", "strength2", ...],
  "weaknesses": ["weakness1", "weakness2", ...],
  "formatting_suggestions": ["suggestion1", "suggestion2", ...],
  "bullet_point_rewrites": [
    {"original": "<original bullet>", "improved": "<rewritten bullet with metrics/action verbs>"}
  ],
  "section_feedback": {
    "summary_section": "<feedback>",
    "experience_section": "<feedback>",
    "skills_section": "<feedback>",
    "education_section": "<feedback>"
  }
}

Rules:
- ats_score reflects keyword match + formatting + clarity + quantified impact.
- Always return valid JSON parsable by json.loads. Nothing else.
- Be specific and actionable, referencing actual resume content.
"""


def build_user_prompt(resume_text: str, job_description: str) -> str:
    return f"""Analyze the following RESUME against the JOB DESCRIPTION.

=== JOB DESCRIPTION ===
{job_description or "(no job description provided - give general ATS / best-practice feedback)"}

=== RESUME TEXT ===
{resume_text}

Return ONLY the JSON object described in the system prompt."""


class LLMUnavailableError(Exception):
    pass


async def call_ollama(resume_text: str, job_description: str) -> dict:
    """Call a locally running open-source LLM via Ollama's /api/chat endpoint."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(resume_text, job_description)},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.3},
    }

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            resp = await client.post(f"{OLLAMA_HOST}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
            content = data["message"]["content"]
            return json.loads(content)
    except (httpx.HTTPError, KeyError, json.JSONDecodeError, OSError) as exc:
        raise LLMUnavailableError(str(exc)) from exc


async def analyze_resume(resume_text: str, job_description: str) -> tuple[dict, str]:
    """
    Returns (result_dict, mode) where mode is "llm" or "fallback".
    Tries the open-source LLM first; gracefully degrades to the
    rule-based analyzer if Ollama isn't running.
    """
    try:
        result = await call_ollama(resume_text, job_description)
        return result, "llm"
    except LLMUnavailableError:
        from fallback_analyzer import analyze_resume_fallback
        return analyze_resume_fallback(resume_text, job_description), "fallback"
