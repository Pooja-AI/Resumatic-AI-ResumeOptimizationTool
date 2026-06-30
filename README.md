# Resumatic — AI Resume Optimization Tool

End-to-end app that analyzes a resume against a job description, scores it
for ATS (Applicant Tracking System) compatibility, flags missing keywords,
rewrites weak bullet points, and gives section-by-section feedback —
powered by a **self-hosted open-source LLM** (via [Ollama](https://ollama.com)),
with an automatic offline rule-based fallback so the app always works.

```
resume-optimizer/
├── backend/                 FastAPI API
│   ├── main.py               API routes
│   ├── llm_client.py          Ollama (open-source LLM) integration
│   ├── fallback_analyzer.py    Dependency-free rule-based analyzer (used if no LLM is running)
│   ├── file_parser.py          PDF / DOCX / TXT text extraction
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 React + Vite UI ("editor's desk" design)
│   ├── src/
│   │   ├── App.jsx / App.css
│   │   └── components/        ScoreDial, KeywordList, BulletRewrites
│   ├── package.json
│   ├── nginx.conf
│   └── Dockerfile
└── docker-compose.yml        Runs Ollama + backend + frontend together
```

## Features

- Upload a resume as **PDF, DOCX, or TXT** (or paste text directly)
- Optional job description for keyword-match / ATS scoring
- AI-generated: ATS score (0-100), strengths/weaknesses, missing keywords,
  formatting suggestions, **rewritten bullet points**, section feedback
- 100% **open-source LLM** — no OpenAI/Anthropic API key required, runs locally via Ollama
- Automatic graceful fallback to a deterministic analyzer if no LLM is running,
  so the demo always works even without a GPU
- Clean, distinctive React UI with drag-and-drop upload, animated ATS score dial,
  keyword chips, and "redline" bullet rewrites

## 1. Run locally (no Docker)

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API will be live at `http://localhost:8000` (docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App will be live at `http://localhost:5173` (Vite proxies `/api` to the backend automatically).

### (Optional but recommended) Enable the real open-source LLM

By default, if no LLM server is detected the backend silently falls back to a
rule-based analyzer so you can demo the UI immediately. To get real LLM-generated
feedback:

```bash
# 1. Install Ollama: https://ollama.com/download
# 2. Pull an open-source model (choose one):
ollama pull llama3.1:8b      # good balance of quality/speed
ollama pull mistral          # smaller/faster
ollama pull phi3             # lightweight, runs on modest hardware

# 3. Start the Ollama server (usually auto-starts after install)
ollama serve

# 4. (Optional) point the backend at a different model/host
export OLLAMA_MODEL=mistral
export OLLAMA_HOST=http://localhost:11434
```

Restart the backend — it auto-detects Ollama and switches the API response's
`"mode"` field from `"fallback"` to `"llm"`.

## 2. Run everything with Docker Compose

```bash
docker compose up --build
# then, in a second terminal, pull a model into the running Ollama container:
docker exec -it resume-ollama ollama pull llama3.1:8b
```

- Frontend: http://localhost:3000
- Backend:  http://localhost:8000/docs
- Ollama:   http://localhost:11434

## 3. Deploying to production

- **Backend**: deploy the `backend/` Docker image to any container host
  (Render, Railway, Fly.io, AWS ECS/Fargate, a VPS, etc). Point `OLLAMA_HOST`
  at a GPU machine running Ollama (or another OpenAI-compatible self-hosted
  LLM server — `llm_client.py` is a single small file, easy to adapt).
- **Frontend**: `npm run build` produces a static `dist/` folder — deploy to
  Vercel, Netlify, Cloudflare Pages, S3+CloudFront, or serve via the included
  nginx Dockerfile. Set `VITE_API_BASE` to your backend's public URL.
- **LLM**: for production-grade throughput, run Ollama on a GPU instance, or
  swap in any self-hosted OpenAI-compatible open-source server (vLLM,
  text-generation-inference, LM Studio) — just adjust the request shape in
  `backend/llm_client.py`.

## API Reference

| Method | Path                | Body                                      | Description                          |
|--------|---------------------|--------------------------------------------|---------------------------------------|
| GET    | `/api/health`        | —                                          | Health check + active LLM backend     |
| POST   | `/api/analyze`        | `multipart/form-data`: `file`, `job_description` | Analyze an uploaded resume file       |
| POST   | `/api/analyze-text`   | `application/json`: `resume_text`, `job_description` | Analyze pasted resume text            |

Response shape:

```json
{
  "mode": "llm",
  "analysis": {
    "ats_score": 78,
    "summary": "...",
    "matched_keywords": ["python", "react"],
    "missing_keywords": ["kubernetes"],
    "strengths": ["..."],
    "weaknesses": ["..."],
    "formatting_suggestions": ["..."],
    "bullet_point_rewrites": [{"original": "...", "improved": "..."}],
    "section_feedback": {
      "summary_section": "...",
      "experience_section": "...",
      "skills_section": "...",
      "education_section": "..."
    }
  }
}
```

## Notes

- Max upload size: 5MB.
- Supported resume formats: `.pdf`, `.docx`, `.txt`.
- No resume data is sent to any third-party API when self-hosting Ollama — everything
  runs on your own infrastructure.
