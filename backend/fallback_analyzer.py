"""
fallback_analyzer.py
---------------------
Deterministic, dependency-free resume analyzer used when no LLM
(Ollama) is reachable. Keeps the product fully functional offline
and gives the frontend something real to render in "demo mode".
"""

import re
from collections import Counter

STOPWORDS = set("""
a an the and or but if while is are was were be been being to of in on
for with at by from up about into over after under again further then
once here there when where why how all any both each few more most other
some such no nor not only own same so than too very s t can will just don
should now i you he she it we they me him her them my your his its our
their this that these those as
""".split())

ACTION_VERBS = {
    "led", "built", "designed", "developed", "implemented", "launched",
    "managed", "created", "improved", "increased", "reduced", "optimized",
    "architected", "delivered", "drove", "spearheaded", "automated",
    "streamlined", "negotiated", "mentored", "scaled", "shipped",
}

WEAK_PHRASES = [
    "responsible for", "duties included", "worked on", "helped with",
    "in charge of", "tasked with",
]


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z+#.]{1,}", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def _top_keywords(text: str, n: int = 25) -> list[str]:
    counts = Counter(_tokenize(text))
    return [w for w, _ in counts.most_common(n)]


def _split_bullets(resume_text: str) -> list[str]:
    lines = [l.strip(" \t-•*") for l in resume_text.splitlines()]
    bullets = [l for l in lines if 25 <= len(l) <= 220]
    return bullets[:8]


def analyze_resume_fallback(resume_text: str, job_description: str) -> dict:
    resume_lower = resume_text.lower()
    word_count = len(resume_text.split())

    jd_keywords = _top_keywords(job_description, 30) if job_description.strip() else []
    resume_keywords = set(_tokenize(resume_text))

    matched = [k for k in jd_keywords if k in resume_keywords]
    missing = [k for k in jd_keywords if k not in resume_keywords]

    has_quantified = bool(re.search(r"\d+%|\$\d+|\d+x|\d+\+", resume_text))
    has_action_verbs = any(v in resume_lower for v in ACTION_VERBS)
    has_weak_phrases = any(p in resume_lower for p in WEAK_PHRASES)
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text))
    has_contact_section = has_email or "phone" in resume_lower

    score = 50
    if jd_keywords:
        match_ratio = len(matched) / max(len(jd_keywords), 1)
        score = int(match_ratio * 60)
    score += 15 if has_quantified else 0
    score += 10 if has_action_verbs else -5
    score -= 10 if has_weak_phrases else 0
    score += 5 if has_contact_section else -5
    score += 5 if 350 <= word_count <= 900 else -5
    score = max(5, min(98, score))

    strengths = []
    weaknesses = []
    formatting_suggestions = []

    if has_action_verbs:
        strengths.append("Uses strong action verbs (e.g. led, built, improved) that read well to recruiters and ATS parsers.")
    else:
        weaknesses.append("Few strong action verbs detected - bullets may start with weak phrasing instead of impact verbs.")

    if has_quantified:
        strengths.append("Includes quantified achievements (numbers, percentages, dollar amounts) which strengthen credibility.")
    else:
        weaknesses.append("Lacks quantified results - add metrics like '%', '$', or 'x' improvements to show measurable impact.")

    if has_weak_phrases:
        weaknesses.append("Contains passive/weak phrases such as 'responsible for' or 'worked on' - replace with direct action verbs.")
        formatting_suggestions.append("Rewrite passive phrases ('responsible for X') as direct achievements ('Delivered X, resulting in Y').")

    if not has_contact_section:
        formatting_suggestions.append("Add a clear contact section (email, phone, LinkedIn) near the top for ATS and recruiter visibility.")

    if word_count < 350:
        weaknesses.append("Resume content seems short - ATS systems and recruiters often expect more detail on experience and skills.")
        formatting_suggestions.append("Expand experience bullets with context, actions, and results (aim for 400-800 words total).")
    elif word_count > 900:
        weaknesses.append("Resume is lengthy - consider trimming to the most relevant, recent, and impactful experience (1-2 pages).")
        formatting_suggestions.append("Trim older or less relevant roles; keep to roughly 1-2 pages / 400-800 words.")

    if jd_keywords:
        if len(matched) < len(jd_keywords) * 0.4:
            weaknesses.append("Low keyword overlap with the job description - ATS may rank this resume lower for this role.")
        else:
            strengths.append("Good keyword alignment with the job description, which should help with ATS ranking.")

    formatting_suggestions.append("Use a single-column, simple layout (no text boxes/graphics) so ATS parsers read content correctly.")
    formatting_suggestions.append("Use standard section headers: Summary, Experience, Skills, Education - ATS systems look for these exact labels.")

    bullets = _split_bullets(resume_text)
    bullet_rewrites = []
    for b in bullets[:4]:
        improved = b
        if not any(v in b.lower() for v in ACTION_VERBS):
            improved = f"Drove {improved[0].lower() + improved[1:]}" if improved else improved
        if not re.search(r"\d+%|\$\d+|\d+x|\d+\+", improved):
            improved = improved.rstrip(".") + ", improving efficiency by an estimated 20-30% (add real metric)."
        bullet_rewrites.append({"original": b, "improved": improved})

    summary = (
        f"This resume scores an estimated {score}/100 in offline rule-based mode "
        f"(no LLM connected). It contains roughly {word_count} words"
        + (f" and matches {len(matched)} of {len(jd_keywords)} key terms from the job description."
           if jd_keywords else ". Add a job description for keyword-match scoring.")
    )

    return {
        "ats_score": score,
        "summary": summary,
        "matched_keywords": matched[:20],
        "missing_keywords": missing[:20],
        "strengths": strengths or ["Resume submitted successfully and was parsed without errors."],
        "weaknesses": weaknesses or ["No major issues detected by the offline analyzer."],
        "formatting_suggestions": formatting_suggestions,
        "bullet_point_rewrites": bullet_rewrites,
        "section_feedback": {
            "summary_section": "Make sure your summary states your target role, years of experience, and top 2-3 skills.",
            "experience_section": "Lead every bullet with an action verb and end with a measurable result.",
            "skills_section": "List skills that match the job description's terminology exactly (e.g. 'JavaScript' not just 'JS').",
            "education_section": "Keep education concise unless you're early-career; list degree, institution, and graduation year.",
        },
    }
