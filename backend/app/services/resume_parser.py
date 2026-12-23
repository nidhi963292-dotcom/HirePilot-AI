"""
Resume Parser Service
Extracts text from PDF files using PyMuPDF and parses structured data via Gemini.
"""

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None
import json
import logging
from typing import Optional

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)


class ExtractedResume(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    skills: list[str] = []
    education: list[dict] = []
    experience: list[dict] = []
    projects: list[dict] = []
    certifications: list[str] = []
    linkedin: Optional[str] = None
    github: Optional[str] = None


RESUME_PARSER_PROMPT = """You are a professional resume parser. Extract all structured information from the resume text provided and return it as valid JSON.

Return ONLY valid JSON with this exact schema (no markdown, no explanation):
{
  "name": "string or null",
  "email": "string or null",
  "phone": "string or null",
  "location": "string or null",
  "summary": "string or null",
  "skills": ["skill1", "skill2"],
  "education": [
    {"degree": "string", "institution": "string", "year": "string", "gpa": "string or null"}
  ],
  "experience": [
    {"title": "string", "company": "string", "duration": "string", "description": "string"}
  ],
  "projects": [
    {"name": "string", "description": "string", "tech_stack": ["tech1", "tech2"]}
  ],
  "certifications": ["cert1", "cert2"],
  "linkedin": "string or null",
  "github": "string or null"
}

Rules:
- Extract ONLY information present in the resume text
- Do NOT fabricate or invent any data
- If a field is missing, use null for strings or [] for arrays
- For skills, extract all technical and soft skills mentioned
- For experience, combine all bullet points into the description field
- Map sections titled INTERNSHIPS, EXPERIENCE, WORK EXPERIENCE, or PROFESSIONAL EXPERIENCE into the experience array (map Designation/Role to title, Organization/Company to company, Duration/Dates to duration, and Responsibilities bullets to description)
- Return ONLY the JSON object, no markdown code blocks"""


async def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract raw text from PDF bytes using PyMuPDF."""
    text_pages = []
    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            for page_num, page in enumerate(doc):
                page_text = page.get_text("text")
                if page_text.strip():
                    text_pages.append(f"--- Page {page_num + 1} ---\n{page_text}")
        full_text = "\n\n".join(text_pages)
        logger.info(f"Extracted {len(full_text)} characters from {len(text_pages)} pages")
        return full_text
    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        raise ValueError(f"Could not extract text from PDF: {e}") from e


def _parse_experience_section(lines: list[str]) -> list[dict]:
    """Extract structured experience/internship entries from plain resume lines."""
    import re

    exp_headers = re.compile(
        r"^(internships?|work\s+experience|professional\s+experience|experience)$",
        re.IGNORECASE,
    )
    other_headers = re.compile(
        r"^(education|projects?|skills?|technical\s+skills|certifications?|achievements?|awards?|summary|objective|publications?|languages?|interests?|hobbies|contact|links|profiles)$",
        re.IGNORECASE,
    )

    section_lines: list[str] = []
    in_section = False
    for raw in lines:
        cleaned = raw.strip().strip(":").strip()
        if not cleaned or cleaned.startswith("--- Page"):
            continue
        if exp_headers.match(cleaned):
            in_section = True
            continue
        if in_section and other_headers.match(cleaned):
            break
        if in_section:
            section_lines.append(raw.strip())

    if not section_lines:
        return []

    entries: list[dict] = []
    current: dict = {}
    bullets: list[str] = []

    def _flush():
        if current.get("company") or current.get("title"):
            current["description"] = " ".join(bullets).strip()
            entries.append(
                {
                    "title": current.get("title") or "",
                    "company": current.get("company") or "",
                    "duration": current.get("duration") or "",
                    "description": current["description"],
                }
            )

    in_bullets = False
    for line in section_lines:
        lower = line.lower()
        dur_match = re.match(r"^(?:duration|dates?|period|timeline)\s*:\s*(.+)$", line, re.IGNORECASE)
        role_match = re.match(r"^(?:designation|role|title|position)\s*:\s*(.+)$", line, re.IGNORECASE)
        comp_match = re.match(r"^(?:company|organization|organisation|employer)\s*:\s*(.+)$", line, re.IGNORECASE)

        if dur_match:
            current["duration"] = dur_match.group(1).strip()
            in_bullets = False
        elif role_match:
            current["title"] = role_match.group(1).strip()
            in_bullets = False
        elif comp_match:
            if current.get("company") or current.get("title"):
                _flush()
                current = {}
                bullets = []
            current["company"] = comp_match.group(1).strip()
            in_bullets = False
        elif re.match(r"^(?:responsibilities|description|highlights|key\s+contributions)\s*:?\s*$", lower):
            in_bullets = True
        elif re.match(r"^[•\-\*\u2022\u25e6\u2023]\s*", line):
            in_bullets = True
            bullet_text = re.sub(r"^[•\-\*\u2022\u25e6\u2023]\s*", "", line).strip()
            if bullet_text:
                bullets.append(bullet_text)
        elif in_bullets and bullets:
            # Continuation of previous wrapped bullet line
            bullets[-1] = f"{bullets[-1]} {line}".strip()
        elif not current.get("company"):
            current["company"] = line
        elif not current.get("title") and not line.endswith("."):
            current["title"] = line
        else:
            bullets.append(line)

    _flush()
    return entries


def _extract_heuristics(pdf_text: str) -> ExtractedResume:
    """Fallback heuristic extraction when Gemini API is not configured or fails."""
    import re

    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", pdf_text)
    phone_match = re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", pdf_text)
    lines = [line.strip() for line in pdf_text.splitlines() if line.strip()]
    name = lines[0] if lines and len(lines[0]) < 50 else None

    # Tech skills dictionary matching
    known_skills = [
        "Python", "JavaScript", "TypeScript", "React", "Next.js", "Node.js", "FastAPI",
        "SQL", "PostgreSQL", "Docker", "Git", "Machine Learning", "PyTorch", "TensorFlow",
        "NLP", "LLM", "AWS", "C++", "Java", "Go", "Kubernetes", "Redis", "Pandas",
        "Scikit-Learn", "HTML", "CSS", "Tailwind", "Linux", "REST", "GraphQL", "Recharts",
    ]
    found_skills = [
        s for s in known_skills
        if re.search(r"\b" + re.escape(s) + r"\b", pdf_text, re.IGNORECASE)
    ]

    experience = _parse_experience_section(lines)

    return ExtractedResume(
        name=name,
        email=email_match.group(0) if email_match else None,
        phone=phone_match.group(0) if phone_match else None,
        summary=pdf_text[:300].strip() if pdf_text else None,
        skills=found_skills,
        experience=experience,
    )


async def parse_resume_with_llm(pdf_text: str) -> ExtractedResume:
    """Use Gemini to extract structured data from resume text, falling back to heuristics."""
    from app.config import settings

    if not pdf_text or not pdf_text.strip():
        logger.warning("Empty PDF text provided to parser")
        return ExtractedResume()

    if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
        logger.warning("GEMINI_API_KEY not configured. Falling back to heuristic resume parser.")
        return _extract_heuristics(pdf_text)

    models_to_try = [settings.GEMINI_MODEL, "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
    seen: set[str] = set()
    client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"timeout": 20000})

    for model_name in models_to_try:
        if model_name in seen:
            continue
        seen.add(model_name)
        try:
            interaction = client.interactions.create(
                model=model_name,
                input=f"Extract structured resume data from this text:\n\n{pdf_text}",
                system_instruction=RESUME_PARSER_PROMPT,
                store=False,
            )

            raw_response = (
                getattr(interaction, "output_text", None)
                or getattr(interaction, "output", None)
                or ""
            )

            # Strip any accidental markdown code fences
            cleaned = str(raw_response).strip()
            if cleaned.startswith("```"):
                lines = cleaned.splitlines()
                cleaned = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

            data = json.loads(cleaned)
            resume = ExtractedResume(**data)
            logger.info(f"Successfully parsed resume with {model_name} for: {resume.name}")
            return resume

        except Exception as e:
            logger.warning(f"Resume LLM parsing with {model_name} failed ({e}); trying fallback.")

    logger.warning("All Gemini models failed for resume parsing; falling back to heuristic parser.")
    return _extract_heuristics(pdf_text)


async def parse_resume(file_bytes: bytes, filename: str) -> ExtractedResume:
    """Main entry point: extract text from PDF then parse with LLM."""
    logger.info(f"Parsing resume: {filename}")
    pdf_text = await extract_text_from_pdf(file_bytes)
    parsed = await parse_resume_with_llm(pdf_text)
    return parsed
