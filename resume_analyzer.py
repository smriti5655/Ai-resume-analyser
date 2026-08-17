"""Resume analysis engine with structured JSON output."""

import json
import os
import re
from typing import Any

import openai

ROLE_KEYWORDS = {
    "Backend Developer": [
        "python", "java", "node", "api", "rest", "sql", "database", "django",
        "flask", "spring", "microservices", "docker", "kubernetes", "aws",
        "mongodb", "postgresql", "redis", "graphql", "ci/cd",
    ],
    "Frontend Developer": [
        "javascript", "typescript", "react", "vue", "angular", "html", "css",
        "tailwind", "redux", "next.js", "responsive", "ui", "ux", "webpack",
        "accessibility", "figma",
    ],
    "HR / Human Resources": [
        "recruitment", "hiring", "onboarding", "payroll", "employee relations",
        "talent", "hris", "compliance", "performance", "interview", "policy",
        "training", "benefits",
    ],
}

COMMON_SECTIONS = [
    "experience", "education", "skills", "projects", "summary",
    "certification", "achievement", "internship", "contact",
]

ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "score": {"type": "integer", "minimum": 0, "maximum": 100},
        "breakdown": {
            "type": "object",
            "properties": {
                "content_quality": {"type": "integer", "minimum": 0, "maximum": 100},
                "role_fit": {"type": "integer", "minimum": 0, "maximum": 100},
                "ats_compatibility": {"type": "integer", "minimum": 0, "maximum": 100},
                "structure": {"type": "integer", "minimum": 0, "maximum": 100},
            },
            "required": ["content_quality", "role_fit", "ats_compatibility", "structure"],
        },
        "summary": {"type": "string"},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "missing_skills": {"type": "array", "items": {"type": "string"}},
        "missing_sections": {"type": "array", "items": {"type": "string"}},
        "suggestions": {"type": "array", "items": {"type": "string"}},
        "ats_feedback": {"type": "array", "items": {"type": "string"}},
        "recommendation": {"type": "string"},
    },
    "required": [
        "score", "breakdown", "summary", "strengths", "weaknesses",
        "missing_skills", "missing_sections", "suggestions",
        "ats_feedback", "recommendation",
    ],
}


def clean_api_key(key: str | None) -> str:
    if not key:
        return ""
    return "".join(key.split())


def normalize_role(job_role: str | None, custom_role: str | None = None) -> str:
    role = (job_role or "").strip()
    custom = (custom_role or "").strip()
    if role == "Other" and custom:
        return custom
    if role == "Other":
        return ""
    return role


def _clamp_score(value: Any, default: int = 75) -> int:
    try:
        score = int(value)
    except (TypeError, ValueError):
        return default
    return max(0, min(100, score))


def _ensure_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value).strip()] if str(value).strip() else []


def format_analysis_text(result: dict[str, Any], role: str) -> str:
    """Render structured analysis as readable plain text."""
    role_label = role or "General Evaluation"
    breakdown = result.get("breakdown") or {}

    lines = [
        f"Resume Score: {result['score']}/100",
        f"Role: {role_label}",
        "",
        "Score Breakdown",
        f"- Content Quality: {breakdown.get('content_quality', 'N/A')}/100",
        f"- Role Fit: {breakdown.get('role_fit', 'N/A')}/100",
        f"- ATS Compatibility: {breakdown.get('ats_compatibility', 'N/A')}/100",
        f"- Structure: {breakdown.get('structure', 'N/A')}/100",
        "",
        "Summary",
        result.get("summary", ""),
        "",
        "Key Strengths",
        *([f"- {s}" for s in result.get("strengths", [])] or ["- None noted"]),
        "",
        "Areas to Improve",
        *([f"- {w}" for w in result.get("weaknesses", [])] or ["- None noted"]),
        "",
        "Missing Skills",
        *([f"- {s}" for s in result.get("missing_skills", [])] or ["- None noted"]),
        "",
        "Missing Sections",
        *([f"- {s}" for s in result.get("missing_sections", [])] or ["- None noted"]),
        "",
        "Suggestions",
        *([f"- {s}" for s in result.get("suggestions", [])] or ["- None noted"]),
        "",
        "ATS Feedback",
        *([f"- {s}" for s in result.get("ats_feedback", [])] or ["- None noted"]),
        "",
        "Final Recommendation",
        result.get("recommendation", ""),
    ]
    return "\n".join(lines)


def normalize_analysis_payload(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize analyzer output into a consistent shape."""
    breakdown_raw = raw.get("breakdown") or {}
    breakdown = {
        "content_quality": _clamp_score(breakdown_raw.get("content_quality")),
        "role_fit": _clamp_score(breakdown_raw.get("role_fit")),
        "ats_compatibility": _clamp_score(breakdown_raw.get("ats_compatibility")),
        "structure": _clamp_score(breakdown_raw.get("structure")),
    }

    score = _clamp_score(raw.get("score"), default=round(sum(breakdown.values()) / 4))

    return {
        "score": score,
        "breakdown": breakdown,
        "summary": str(raw.get("summary") or "").strip(),
        "strengths": _ensure_list(raw.get("strengths")),
        "weaknesses": _ensure_list(raw.get("weaknesses")),
        "missing_skills": _ensure_list(raw.get("missing_skills")),
        "missing_sections": _ensure_list(raw.get("missing_sections")),
        "suggestions": _ensure_list(raw.get("suggestions")),
        "ats_feedback": _ensure_list(raw.get("ats_feedback")),
        "recommendation": str(raw.get("recommendation") or "").strip(),
    }


def analyze_resume_locally(resume_text: str, job_role: str) -> dict[str, Any]:
    """Rule-based analysis returning structured JSON."""
    lower = resume_text.lower()
    words = re.findall(r"[a-zA-Z]+", lower)
    word_count = len(words)

    present_sections = [s for s in COMMON_SECTIONS if s in lower]
    missing_sections = [
        s for s in ["experience", "education", "skills", "projects", "summary"]
        if s not in present_sections
    ]

    role_label = job_role or "General"
    keywords = ROLE_KEYWORDS.get(job_role, [])
    if not keywords and job_role:
        keywords = [
            "experience", "project", "skill", "leadership", "communication",
            "team", "python", "sql", "analysis", "management",
        ]

    matched = sorted({kw for kw in keywords if kw in lower})
    missing_keywords = [kw for kw in keywords if kw not in matched][:8]

    score = 40
    score += min(20, len(present_sections) * 4)
    if word_count >= 200:
        score += 10
    if word_count >= 400:
        score += 5
    if matched:
        score += min(25, len(matched) * 3)
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text):
        score += 5
    if re.search(r"(\+?\d[\d\s\-()]{8,}\d)", resume_text):
        score += 3
    score = max(35, min(92, score))

    strengths = []
    if present_sections:
        strengths.append(f"Clear structure with sections: {', '.join(present_sections)}")
    if matched:
        strengths.append(f"Relevant keywords for {role_label}: {', '.join(matched[:8])}")
    if word_count >= 300:
        strengths.append("Resume length is substantive enough for recruiters and ATS systems")

    weaknesses = []
    if missing_sections:
        weaknesses.append(f"Missing common sections: {', '.join(missing_sections)}")
    if word_count < 200:
        weaknesses.append("Resume content is too brief for most job applications")
    if not matched and job_role:
        weaknesses.append(f"Few role-specific keywords detected for {role_label}")

    suggestions = []
    if missing_sections:
        suggestions.append(f"Add sections: {', '.join(missing_sections)}")
    if missing_keywords:
        suggestions.append(
            f"Highlight applicable {role_label} skills: {', '.join(missing_keywords)}"
        )
    suggestions.append("Use quantified achievements (e.g., improved performance by 20%)")
    suggestions.append("Keep formatting ATS-friendly with standard headings")

    ats_feedback = [
        "Use standard section titles (Experience, Education, Skills, Projects)",
        "Avoid text inside images or complex multi-column layouts",
        "Include role keywords naturally in experience bullets",
    ]

    recommendation = (
        "Strong foundation — refine role keywords and quantify impact before applying."
        if score >= 70 else
        "Solid start — strengthen sections and add role-specific evidence."
        if score >= 55 else
        "Needs more structure and role-specific detail before submitting widely."
    )

    breakdown = {
        "content_quality": _clamp_score(score - 5 if word_count < 200 else score),
        "role_fit": _clamp_score(score - 10 if not matched and job_role else score),
        "ats_compatibility": _clamp_score(score - 3 if missing_sections else score),
        "structure": _clamp_score(min(95, 50 + len(present_sections) * 8)),
    }

    result = normalize_analysis_payload({
        "score": score,
        "breakdown": breakdown,
        "summary": (
            f"Local analysis for {role_label}: score {score}/100 based on structure, "
            f"content depth, and keyword relevance."
        ),
        "strengths": strengths or ["Resume text was extracted successfully"],
        "weaknesses": weaknesses,
        "missing_skills": missing_keywords,
        "missing_sections": missing_sections,
        "suggestions": suggestions,
        "ats_feedback": ats_feedback,
        "recommendation": recommendation,
    })

    result["meta"] = {
        "analyzer": "local",
        "model": None,
        "note": "OpenAI unavailable or quota exceeded. Configure OPENAI_API_KEY for AI analysis.",
    }
    return result


def _role_system_prompt(job_role: str) -> str:
    role_specific = {
        "Backend Developer": (
            "You are an expert technical recruiter for backend engineering roles. "
            "Evaluate server-side technologies, databases, APIs, system design, and scalability."
        ),
        "Frontend Developer": (
            "You are an expert technical recruiter for frontend engineering roles. "
            "Evaluate UI/UX, JavaScript frameworks, responsive design, and web performance."
        ),
        "HR / Human Resources": (
            "You are an expert HR recruiter. Evaluate people management, recruitment, "
            "HR policies, employee relations, and HR certifications."
        ),
    }
    if not job_role:
        return (
            "You are an expert resume reviewer and career coach. "
            "Evaluate the resume against general industry best practices."
        )
    return role_specific.get(
        job_role,
        f"You are an expert recruiter for the {job_role} role. "
        f"Evaluate skills, tools, and experience most relevant to that position.",
    )


def analyze_resume_with_openai(
    resume_text: str,
    job_role: str,
    api_key: str,
    model: str | None = None,
) -> dict[str, Any]:
    """Analyze resume with OpenAI and return structured JSON."""
    model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    client = openai.OpenAI(api_key=api_key)

    role_context = job_role or "general best practices"
    system_prompt = f"""{_role_system_prompt(job_role)}

Analyze the resume for: {role_context}

Return ONLY valid JSON matching this schema:
{json.dumps(ANALYSIS_SCHEMA, indent=2)}

Scoring guidelines:
- score: overall suitability (0-100)
- breakdown: sub-scores for content_quality, role_fit, ats_compatibility, structure
- Be specific and actionable; reference actual resume content when possible
- missing_skills: skills relevant to the target role but not evidenced in the resume
- missing_sections: standard resume sections that appear absent
"""

    response = client.chat.completions.create(
        model=model,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze this resume:\n\n{resume_text}",
            },
        ],
        temperature=0.4,
        max_tokens=2000,
    )

    content = response.choices[0].message.content or "{}"
    parsed = json.loads(content)
    result = normalize_analysis_payload(parsed)
    result["meta"] = {
        "analyzer": "openai",
        "model": model,
        "note": None,
    }
    return result


class ResumeAnalyzer:
    """Main entry point for resume analysis."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ):
        self.api_key = clean_api_key(api_key)
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    @property
    def openai_configured(self) -> bool:
        return bool(self.api_key and self.api_key != "your_openai_api_key_here")

    def analyze(
        self,
        resume_text: str,
        job_role: str = "",
        custom_role: str = "",
    ) -> dict[str, Any]:
        role = normalize_role(job_role, custom_role)
        text = resume_text.strip()
        if not text:
            raise ValueError("Resume text is empty")

        if len(text) > 15000:
            text = text[:15000]

        if not self.openai_configured:
            return analyze_resume_locally(text, role)

        try:
            return analyze_resume_with_openai(
                text, role, self.api_key, self.model
            )
        except Exception as exc:
            print(f"OpenAI analysis failed, using local fallback: {exc}")
            result = analyze_resume_locally(text, role)
            result["meta"]["fallback_reason"] = str(exc)
            return result

    def build_response(
        self,
        resume_text: str,
        job_role: str = "",
        custom_role: str = "",
    ) -> dict[str, Any]:
        role = normalize_role(job_role, custom_role)
        analysis = self.analyze(resume_text, job_role, custom_role)
        analysis_text = format_analysis_text(analysis, role)

        return {
            "success": True,
            "role": role or "General Evaluation",
            "score": analysis["score"],
            "breakdown": analysis["breakdown"],
            "summary": analysis["summary"],
            "strengths": analysis["strengths"],
            "weaknesses": analysis["weaknesses"],
            "missing_skills": analysis["missing_skills"],
            "missing_sections": analysis["missing_sections"],
            "suggestions": analysis["suggestions"],
            "ats_feedback": analysis["ats_feedback"],
            "recommendation": analysis["recommendation"],
            "analysis": analysis_text,
            "meta": analysis.get("meta", {}),
        }
