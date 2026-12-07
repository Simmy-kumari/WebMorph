"""FastAPI routes for Profile Photo Upload, Retrieval, and Removal."""
import io
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .security import get_current_user

router = APIRouter(prefix='/api/profile')

PHOTO_STORAGE_DIR = Path(__file__).resolve().parent.parent / 'storage' / 'profile_photos'
PHOTO_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_IMAGE_TYPES = {'image/jpeg', 'image/jpg', 'image/png', 'image/webp'}
MAX_PHOTO_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post('/photo')
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content_type = (file.content_type or '').lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail='Unsupported image format. Please upload JPG, JPEG, PNG, or WEBP.',
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail='Uploaded image is empty.')
    if len(raw_bytes) > MAX_PHOTO_BYTES:
        raise HTTPException(status_code=400, detail='Profile photo must be 5 MB or smaller.')

    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img.verify()
        img = Image.open(io.BytesIO(raw_bytes)).convert('RGB')
    except Exception as exc:
        raise HTTPException(status_code=400, detail='Invalid or corrupted image file.') from exc

    img.thumbnail((400, 400))
    safe_name = f'user_{current_user.id}_{uuid.uuid4().hex[:12]}.webp'
    dest = PHOTO_STORAGE_DIR / safe_name
    img.save(dest, format='WEBP', quality=85)

    # Remove previous photo if any
    if current_user.profile_photo:
        old_path = PHOTO_STORAGE_DIR / current_user.profile_photo
        if old_path.exists():
            old_path.unlink(missing_ok=True)

    current_user.profile_photo = safe_name
    db.commit()
    return {'uploaded': True, 'has_profile_photo': True}


@router.get('/photo')
def get_profile_photo(current_user: User = Depends(get_current_user)):
    if not current_user.profile_photo:
        raise HTTPException(status_code=404, detail='No profile photo set.')
    target = PHOTO_STORAGE_DIR / current_user.profile_photo
    if not target.exists():
        raise HTTPException(status_code=404, detail='Profile photo not found.')
    return FileResponse(target, media_type='image/webp')


@router.delete('/photo')
def delete_profile_photo(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.profile_photo:
        target = PHOTO_STORAGE_DIR / current_user.profile_photo
        if target.exists():
            target.unlink(missing_ok=True)
        current_user.profile_photo = None
        db.commit()
    return {'removed': True, 'has_profile_photo': False}
