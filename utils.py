"""
utils.py — Backend Processing & AI Engine
AI Resume Scanner & ATS Optimizer
"""

import os
import json
import re
import logging
from pathlib import Path
from typing import Optional

import pdfplumber
from docx import Document
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Text Extraction
# ---------------------------------------------------------------------------

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file (bytes). Returns clean plain text."""
    import io

    text_parts = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            if not pdf.pages:
                raise ValueError("PDF has no pages.")
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text.strip())
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        raise RuntimeError(f"Could not read PDF file: {e}") from e

    full_text = "\n\n".join(text_parts)
    if not full_text.strip():
        raise RuntimeError(
            "No readable text found in PDF. The file may be image-based or encrypted."
        )
    return full_text


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from a DOCX file (bytes). Returns clean plain text."""
    import io

    try:
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        paragraphs.append(cell_text)
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        raise RuntimeError(f"Could not read DOCX file: {e}") from e

    full_text = "\n\n".join(paragraphs)
    if not full_text.strip():
        raise RuntimeError("No readable text found in DOCX file.")
    return full_text


def extract_resume_text(file_bytes: bytes, filename: str) -> str:
    """Route to the correct extractor based on file extension."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: '{ext}'. Please upload PDF or DOCX.")


# ---------------------------------------------------------------------------
# Gemini AI Engine
# ---------------------------------------------------------------------------

ANALYSIS_PROMPT_TEMPLATE = """
You are an expert ATS (Applicant Tracking System) and technical recruiter AI.

Your task is to deeply analyse the following resume against the provided job description and return a comprehensive ATS compatibility report.

---
RESUME TEXT:
{resume_text}

---
JOB DESCRIPTION:
{job_description}

---

Return your analysis as a SINGLE valid JSON object with EXACTLY the following structure (no markdown fences, no extra text before or after):

{{
  "overall_score": <integer 0-100>,
  "score_explanation": "<2-3 sentence explanation of the overall score>",
  "matching_keywords": [
    {{"keyword": "<term>", "context": "<brief note on where/how it appears in resume>"}}
  ],
  "missing_keywords": [
    {{"keyword": "<term>", "importance": "<High|Medium|Low>", "suggestion": "<how to add it naturally>"}}
  ],
  "skill_gap_analysis": {{
    "technical_skills": {{
      "matched": ["<skill1>", "<skill2>"],
      "missing": ["<skill1>", "<skill2>"]
    }},
    "soft_skills": {{
      "matched": ["<skill1>"],
      "missing": ["<skill1>"]
    }},
    "certifications": {{
      "required": ["<cert1>"],
      "present": ["<cert1>"]
    }}
  }},
  "section_scores": {{
    "work_experience": <integer 0-100>,
    "education": <integer 0-100>,
    "skills_section": <integer 0-100>,
    "formatting_ats_friendliness": <integer 0-100>,
    "keywords_density": <integer 0-100>
  }},
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "recommendations": [
    {{
      "priority": "<High|Medium|Low>",
      "category": "<Keywords|Formatting|Content|Skills|Experience>",
      "action": "<short actionable title>",
      "detail": "<detailed explanation with specific examples>"
    }}
  ],
  "optimized_summary": "<a rewritten 3-4 sentence professional summary optimised for this job description>"
}}

Rules:
- Be precise and actionable in recommendations.
- matching_keywords should have 5–15 items.
- missing_keywords should have 5–15 items.
- recommendations should have 5–8 items, ordered by priority (High first).
- All scores are integers from 0 to 100.
- Do NOT wrap the JSON in markdown code fences.
"""


def analyze_resume_with_gemini(
    resume_text: str,
    job_description: str,
    api_key: str,
    model_name: str = "gemini-3.6-flash",
) -> dict:
    """
    Send resume + job description to Gemini and parse the structured JSON response.
    Returns a dict with all analysis fields.
    """
    try:
        from google import genai
        from google.genai import types
    except ImportError as e:
        raise RuntimeError(
            "google-genai package not installed. Run: pip install google-genai"
        ) from e

    client = genai.Client(api_key=api_key)

    prompt = ANALYSIS_PROMPT_TEMPLATE.format(
        resume_text=resume_text[:12000],      # cap to stay within token limits
        job_description=job_description[:4000],
    )

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=4096,
            ),
        )
    except Exception as e:
        raise RuntimeError(f"Gemini API error: {e}") from e

    raw_text = response.text.strip()

    # Strip markdown code fences if the model wraps output anyway
    raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
    raw_text = re.sub(r"\s*```$", "", raw_text)
    raw_text = raw_text.strip()

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse Gemini JSON. Raw response:\n{raw_text[:500]}")
        raise RuntimeError(
            f"AI returned invalid JSON. Please try again. Error: {e}"
        ) from e

    # Validate required top-level keys
    required_keys = [
        "overall_score", "score_explanation", "matching_keywords",
        "missing_keywords", "skill_gap_analysis", "section_scores",
        "strengths", "recommendations", "optimized_summary",
    ]
    missing_keys = [k for k in required_keys if k not in result]
    if missing_keys:
        raise RuntimeError(
            f"AI response missing expected fields: {missing_keys}. Please try again."
        )

    return result


# ---------------------------------------------------------------------------
# Report Generation
# ---------------------------------------------------------------------------

def generate_report_markdown(
    analysis: dict,
    resume_filename: str,
    job_description_snippet: str,
) -> str:
    """Generate a comprehensive Markdown audit report from the analysis dict."""

    score = analysis.get("overall_score", 0)
    score_emoji = "🔴" if score < 50 else "🟡" if score < 75 else "🟢"

    lines = [
        "# 📄 AI Resume ATS Audit Report",
        "",
        f"**Resume File:** `{resume_filename}`",
        f"**Job Description (preview):** {job_description_snippet[:120]}...",
        "",
        "---",
        "",
        f"## {score_emoji} Overall ATS Match Score: {score}/100",
        "",
        f"> {analysis.get('score_explanation', '')}",
        "",
        "---",
        "",
        "## 📊 Section Breakdown",
        "",
        "| Section | Score |",
        "|---------|-------|",
    ]

    section_scores = analysis.get("section_scores", {})
    section_labels = {
        "work_experience": "Work Experience",
        "education": "Education",
        "skills_section": "Skills Section",
        "formatting_ats_friendliness": "ATS Formatting",
        "keywords_density": "Keyword Density",
    }
    for key, label in section_labels.items():
        s = section_scores.get(key, "N/A")
        bar = "█" * (s // 10) + "░" * (10 - s // 10) if isinstance(s, int) else ""
        lines.append(f"| {label} | {s}/100 {bar} |")

    lines += [
        "",
        "---",
        "",
        "## ✅ Matching Keywords",
        "",
        "| Keyword | Context |",
        "|---------|---------|",
    ]
    for kw in analysis.get("matching_keywords", []):
        lines.append(f"| **{kw.get('keyword', '')}** | {kw.get('context', '')} |")

    lines += [
        "",
        "---",
        "",
        "## ❌ Missing Keywords",
        "",
        "| Keyword | Importance | Suggestion |",
        "|---------|------------|------------|",
    ]
    for kw in analysis.get("missing_keywords", []):
        imp = kw.get("importance", "")
        imp_emoji = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(imp, "")
        lines.append(
            f"| **{kw.get('keyword', '')}** | {imp_emoji} {imp} | {kw.get('suggestion', '')} |"
        )

    # Skill Gap
    sg = analysis.get("skill_gap_analysis", {})
    lines += ["", "---", "", "## 🧠 Skill Gap Analysis", ""]
    for category, label in [
        ("technical_skills", "Technical Skills"),
        ("soft_skills", "Soft Skills"),
    ]:
        cat_data = sg.get(category, {})
        matched = ", ".join(cat_data.get("matched", [])) or "None identified"
        missing = ", ".join(cat_data.get("missing", [])) or "None"
        lines += [
            f"### {label}",
            f"- ✅ **Matched:** {matched}",
            f"- ❌ **Missing:** {missing}",
            "",
        ]

    certs = sg.get("certifications", {})
    req = ", ".join(certs.get("required", [])) or "None specified"
    present = ", ".join(certs.get("present", [])) or "None found"
    lines += [
        "### Certifications",
        f"- 📋 **Required:** {req}",
        f"- ✅ **Present:** {present}",
        "",
    ]

    # Strengths
    lines += ["---", "", "## 💪 Resume Strengths", ""]
    for s in analysis.get("strengths", []):
        lines.append(f"- ✅ {s}")

    # Recommendations
    lines += ["", "---", "", "## 🎯 Actionable Recommendations", ""]
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    recs = sorted(
        analysis.get("recommendations", []),
        key=lambda r: priority_order.get(r.get("priority", "Low"), 3),
    )
    for i, rec in enumerate(recs, 1):
        pri = rec.get("priority", "")
        pri_emoji = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(pri, "")
        lines += [
            f"### {i}. {pri_emoji} [{pri}] {rec.get('action', '')}",
            f"**Category:** {rec.get('category', '')}",
            "",
            rec.get("detail", ""),
            "",
        ]

    # Optimized Summary
    lines += [
        "---",
        "",
        "## ✨ AI-Optimized Professional Summary",
        "",
        f"> {analysis.get('optimized_summary', '')}",
        "",
        "---",
        "",
        "*Report generated by AI Resume Scanner & ATS Optimizer — Powered by Google Gemini*",
    ]

    return "\n".join(lines)
