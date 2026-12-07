"""FastAPI routes for Phase 6: Resume Optimization Workspace (PDF/DOCX upload, ATS matching, export)."""
import io
import re
from typing import Any

from docx import Document
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from pypdf import PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from .learning_career_routes import resolve_learning_track
from .models import User
from .security import get_current_user

router = APIRouter(prefix='/api/resume')

SAMPLE_RESUME_TEXT = """Aarav Sharma
Email: aarav.sharma@example.com | GitHub: github.com/aarav-dev

SUMMARY
Software Developer with experience building web applications in Python and React.

EXPERIENCE
Junior Software Engineer, BrightApps (2024 - Present)
- Built REST APIs using FastAPI and connected them to a SQLite database.
- Developed responsive frontend dashboards in React and CSS.
- Collaborated with teammates using Git for version control.

SKILLS
Python, FastAPI, React, JavaScript, SQL, Git, HTML, CSS

EDUCATION
B.Tech in Computer Science (2024)"""

SAMPLE_JOB_DESCRIPTION = """We are hiring a Full-Stack Software Engineer to build scalable web services and interactive UIs.
Required skills: Python, FastAPI, React, TypeScript, SQL, PostgreSQL, Docker, REST APIs, Git, Pytest, CI/CD.
Experience optimizing API latency and writing automated tests is a strong plus."""

TRACKED_SKILLS = [
    'Python', 'FastAPI', 'React', 'JavaScript', 'TypeScript', 'SQL', 'PostgreSQL',
    'SQLite', 'Docker', 'Kubernetes', 'AWS', 'Git', 'REST APIs', 'GraphQL',
    'Pandas', 'Pytest', 'Vitest', 'CI/CD', 'Node.js', 'HTML', 'CSS',
    'Machine Learning', 'Tailwind', 'Linux', 'Agile',
    'Quantum Computing', 'Quantum', 'Qiskit', 'Underwater Robotics', 'ROS2', 'Computer Vision',
    'Medical Robotics', 'C++', 'Linear Algebra', 'Embedded Systems', 'Control Systems',
    'PyTorch', 'TensorFlow', 'AI',
]

USER_RESUMES: dict[int, dict[str, Any]] = {}


def _extract_text_from_upload(filename: str, raw_bytes: bytes) -> str:
    lower = filename.lower()
    if lower.endswith('.pdf'):
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages = [page.extract_text() or '' for page in reader.pages]
            text = '\n'.join(pages).strip()
            if not text:
                raise HTTPException(status_code=400, detail='No readable text found in the uploaded PDF.')
            return text
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f'Could not parse PDF: {exc}') from exc

    if lower.endswith('.docx'):
        try:
            doc = Document(io.BytesIO(raw_bytes))
            parts = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    row_txt = ' | '.join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_txt:
                        parts.append(row_txt)
            text = '\n'.join(parts).strip()
            if not text:
                raise HTTPException(status_code=400, detail='No readable text found in the uploaded DOCX.')
            return text
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f'Could not parse DOCX: {exc}') from exc

    if lower.endswith('.txt') or lower.endswith('.md'):
        return raw_bytes.decode('utf-8', errors='replace').strip()

    raise HTTPException(status_code=400, detail='Unsupported file type. Upload .pdf, .docx, or .txt.')


def analyze_resume_against_jd(
    resume_text: str,
    job_description: str,
    filename: str = 'Sample_Resume.txt',
    is_sample: bool = True,
) -> dict[str, Any]:
    """Compute ATS keyword match, section checks, suggestions, and before/after preview."""
    jd_lower = job_description.lower()
    res_lower = resume_text.lower()

    jd_keywords = [skill for skill in TRACKED_SKILLS if skill.lower() in jd_lower]
    if not jd_keywords:
        jd_keywords = ['Python', 'React', 'SQL', 'Git', 'REST APIs']

    matched = [kw for kw in jd_keywords if kw.lower() in res_lower]
    missing = [kw for kw in jd_keywords if kw.lower() not in res_lower]

    kw_score = (len(matched) / len(jd_keywords)) * 70 if jd_keywords else 50
    has_metrics = bool(re.search(r'\b\d+%|\b\d+\+|\b\d+x\b|\$\d+|\b\d+\s*(users|ms|requests|hours)\b', res_lower))
    has_sections = sum(
        1 for sec in ('summary', 'experience', 'skills', 'education') if sec in res_lower
    )
    structure_score = (has_sections / 4) * 20
    metrics_score = 10 if has_metrics else 0
    ats_score = min(100, round(kw_score + structure_score + metrics_score))

    suggestions: list[str] = []
    if missing:
        suggestions.append(
            f"Highlight genuine experience with missing job keywords where applicable: {', '.join(missing[:5])}."
        )
    if not has_metrics:
        suggestions.append('Add measurable outcomes to bullet points (e.g., latency reduced by 25%, 500+ active users).')
    if has_sections < 4:
        suggestions.append('Use standard ATS headings: SUMMARY, EXPERIENCE, SKILLS, and EDUCATION.')
    if not suggestions:
        suggestions.append('Strong ATS alignment! Tailor your top summary bullet to mirror the target role title.')

    # Build a clean ATS-structured rewrite preview without fabricating experience
    cleaned_lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
    after_lines = [
        cleaned_lines[0] if cleaned_lines else 'Candidate Name',
        'TARGET ROLE ALIGNMENT: ATS-Structured Format',
        '',
        'CORE SKILLS MATCHED',
        ', '.join(matched) if matched else 'Add core technical skills from your background',
        '',
        'PRIORITY KEYWORDS TO INTEGRATE (IF APPLICABLE)',
        ', '.join(missing) if missing else 'All tracked job keywords are already present',
        '',
        'RESUME CONTENT (ATS-NORMALIZED)',
        *cleaned_lines[1:22],
    ]
    after_preview = '\n'.join(after_lines)

    return {
        'filename': filename,
        'is_sample': is_sample,
        'ats_score': ats_score,
        'matched_keywords': matched,
        'missing_keywords': missing,
        'has_metrics': has_metrics,
        'section_count': has_sections,
        'suggestions': suggestions,
        'resume_text': resume_text,
        'job_description': job_description,
        'before_preview': resume_text,
        'after_preview': after_preview,
    }


def _get_user_resume_state(user_id: int, prompt: str | None = None) -> dict[str, Any]:
    if user_id in USER_RESUMES:
        state = USER_RESUMES[user_id]
        if prompt and len(prompt.strip()) >= 10:
            return analyze_resume_against_jd(
                state['resume_text'],
                prompt.strip(),
                filename=state['filename'],
                is_sample=state['is_sample'],
            )
        return state
    return analyze_resume_against_jd(
        SAMPLE_RESUME_TEXT,
        prompt.strip() if prompt and len(prompt.strip()) >= 10 else SAMPLE_JOB_DESCRIPTION,
        filename='Sample_Resume_Demo.txt',
        is_sample=True,
    )


class ResumeAnalyzeTextRequest(BaseModel):
    resume_text: str = Field(min_length=20)
    job_description: str = Field(min_length=10)


class ResumeConfirmSkillRequest(BaseModel):
    skill: str = Field(min_length=1, max_length=80)
    confirm: bool = True
    remove: bool = False


@router.get('/current')
def get_current_resume_analysis(current_user: User = Depends(get_current_user)):
    return _get_user_resume_state(current_user.id)


@router.post('/analyze-text')
def analyze_resume_text(
    payload: ResumeAnalyzeTextRequest,
    current_user: User = Depends(get_current_user),
):
    result = analyze_resume_against_jd(
        payload.resume_text.strip(),
        payload.job_description.strip(),
        filename='Custom_Resume_Text.txt',
        is_sample=False,
    )
    USER_RESUMES[current_user.id] = result
    return result


@router.post('/upload')
async def upload_resume_file(
    file: UploadFile = File(...),
    job_description: str = Form(default=SAMPLE_JOB_DESCRIPTION),
    current_user: User = Depends(get_current_user),
):
    filename = (file.filename or 'resume.txt').strip()
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail='Uploaded resume file is empty.')

    extracted_text = _extract_text_from_upload(filename, raw_bytes)
    result = analyze_resume_against_jd(
        extracted_text,
        job_description.strip() or SAMPLE_JOB_DESCRIPTION,
        filename=filename,
        is_sample=False,
    )
    USER_RESUMES[current_user.id] = result
    return result


@router.get('/export')
def export_optimized_resume(
    format: str = Query(default='pdf', pattern='^(pdf|docx)$'),
    current_user: User = Depends(get_current_user),
):
    state = _get_user_resume_state(current_user.id)
    text = state['after_preview']

    if format == 'docx':
        doc = Document()
        doc.add_heading('ATS-Optimized Resume Preview', level=1)
        for line in text.splitlines():
            doc.add_paragraph(line)
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            headers={'Content-Disposition': 'attachment; filename="webmorph_ats_resume.docx"'},
        )

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, title='WebMorph ATS Resume')
    styles = getSampleStyleSheet()
    story = [Paragraph('ATS-Optimized Resume Preview', styles['Title']), Spacer(1, 10)]
    for line in text.splitlines():
        safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(safe_line or '&nbsp;', styles['Normal']))
    doc.build(story)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type='application/pdf',
        headers={'Content-Disposition': 'attachment; filename="webmorph_ats_resume.pdf"'},
    )


@router.post('/confirm-skill')
def confirm_resume_skill(
    payload: ResumeConfirmSkillRequest,
    current_user: User = Depends(get_current_user),
):
    state = dict(_get_user_resume_state(current_user.id))
    skill = payload.skill.strip()
    confirmed: list[str] = list(state.get('confirmed_skills') or [])

    if payload.remove:
        confirmed = [s for s in confirmed if s.lower() != skill.lower()]
        updated_text = state['resume_text']
        if confirmed:
            updated_text = f"{updated_text}\n\nCONFIRMED SKILLS (ADDED BY USER)\n{', '.join(confirmed)}"
        res = analyze_resume_against_jd(
            updated_text,
            state['job_description'],
            filename=state['filename'],
            is_sample=state['is_sample'],
        )
        res['before_preview'] = state['before_preview']
        res['resume_text'] = state['resume_text']
        res['confirmed_skills'] = confirmed
        USER_RESUMES[current_user.id] = res
        return res

    if payload.confirm:
        if not any(s.lower() == skill.lower() for s in confirmed):
            confirmed.append(skill)
        updated_text = f"{state['resume_text']}\n\nCONFIRMED SKILLS (ADDED BY USER)\n{', '.join(confirmed)}"
        res = analyze_resume_against_jd(
            updated_text,
            state['job_description'],
            filename=state['filename'],
            is_sample=state['is_sample'],
        )
        res['before_preview'] = state['before_preview']
        res['resume_text'] = state['resume_text']
        res['confirmed_skills'] = confirmed
        USER_RESUMES[current_user.id] = res
        return res

    # User does NOT have the skill -> do not add it; return learning resources instead
    track_data = resolve_learning_track(prompt=skill, topic=skill)
    track = track_data['selected_track']
    return {
        **state,
        'declined_skill': skill,
        'learning_resources': {
            'skill': skill,
            'title': track['title'],
            'videos': track.get('videos', []),
            'reading_materials': track.get('reading_materials', []),
            'roadmap': track.get('roadmap', []),
        },
    }
