"""FastAPI routes for General File & Photo Uploads (Feature 6 & 8)."""
import io
import uuid
from pathlib import Path

import pandas as pd
from docx import Document
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image
from pypdf import PdfReader
from sqlalchemy.orm import Session

from .database import get_db
from .models import UploadedAttachment, User
from .security import get_current_user

router = APIRouter(prefix='/api/uploads')

UPLOAD_STORAGE_DIR = Path(__file__).resolve().parent.parent / 'storage' / 'uploads'
UPLOAD_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
IMAGE_TYPES = {'image/jpeg', 'image/jpg', 'image/png', 'image/webp'}
DOC_EXTENSIONS = {'.pdf', '.docx', '.txt', '.md', '.csv', '.xlsx'}


def _parse_document_text(filename: str, raw_bytes: bytes) -> str:
    lower = filename.lower()
    if lower.endswith('.pdf'):
        reader = PdfReader(io.BytesIO(raw_bytes))
        return '\n'.join((p.extract_text() or '') for p in reader.pages).strip()[:4000]
    if lower.endswith('.docx'):
        doc = Document(io.BytesIO(raw_bytes))
        return '\n'.join(p.text for p in doc.paragraphs if p.text.strip()).strip()[:4000]
    if lower.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(raw_bytes))
        cols = ', '.join(str(c) for c in df.columns)
        return f'CSV dataset ({len(df)} rows). Columns: {cols}'
    if lower.endswith('.xlsx'):
        df = pd.read_excel(io.BytesIO(raw_bytes))
        cols = ', '.join(str(c) for c in df.columns)
        return f'Excel dataset ({len(df)} rows). Columns: {cols}'
    if lower.endswith('.txt') or lower.endswith('.md'):
        return raw_bytes.decode('utf-8', errors='replace').strip()[:4000]
    raise ValueError('Unsupported document format.')


@router.post('')
async def upload_attachment(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    filename = Path(file.filename or 'attachment').name
    lower = filename.lower()
    content_type = (file.content_type or 'application/octet-stream').lower()

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail='Uploaded file is empty.')
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail='File size must be 10 MB or smaller.')

    is_image = content_type in IMAGE_TYPES or any(lower.endswith(ext) for ext in ('.jpg', '.jpeg', '.png', '.webp'))
    is_doc = any(lower.endswith(ext) for ext in DOC_EXTENSIONS)

    if not is_image and not is_doc:
        raise HTTPException(
            status_code=400,
            detail='Unsupported file type. Allowed: PDF, DOCX, TXT, CSV, XLSX, JPG, JPEG, PNG, WEBP.',
        )

    extracted_text = ''
    kind = 'photo' if is_image else 'file'

    if is_image:
        try:
            img = Image.open(io.BytesIO(raw_bytes))
            img.verify()
        except Exception as exc:
            raise HTTPException(status_code=400, detail='Invalid or corrupted image file.') from exc
        ext = Path(filename).suffix.lower() or '.png'
    else:
        try:
            extracted_text = _parse_document_text(filename, raw_bytes)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f'Could not parse file: {exc}') from exc
        ext = Path(filename).suffix.lower() or '.bin'

    file_id = uuid.uuid4().hex
    storage_name = f'{file_id}{ext}'
    (UPLOAD_STORAGE_DIR / storage_name).write_bytes(raw_bytes)

    row = UploadedAttachment(
        id=file_id,
        user_id=current_user.id,
        filename=filename,
        content_type=content_type,
        size_bytes=len(raw_bytes),
        storage_name=storage_name,
        kind=kind,
        extracted_text=extracted_text,
    )
    db.add(row)
    db.commit()

    return {
        'id': row.id,
        'filename': row.filename,
        'content_type': row.content_type,
        'size_bytes': row.size_bytes,
        'kind': row.kind,
        'preview_text': row.extracted_text[:240],
    }


@router.get('/{file_id}')
def get_attachment(
    file_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(UploadedAttachment)
        .filter(UploadedAttachment.id == file_id, UploadedAttachment.user_id == current_user.id)
        .first()
    )
    if row is None:
        raise HTTPException(status_code=404, detail='Attachment not found.')
    target = UPLOAD_STORAGE_DIR / row.storage_name
    if not target.exists():
        raise HTTPException(status_code=404, detail='Attachment file missing.')
    return FileResponse(target, media_type=row.content_type, filename=row.filename)
