from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from app.deps import require_role
from app.services.parsers import sniff_and_parse
from app.services.storage import save_file, db
from app.models import UploadAck
import time
from fastapi.responses import StreamingResponse
from app.services.storage import get_file
from bson import ObjectId

router = APIRouter(prefix="/files", tags=["files"])

@router.get("/download/{file_id}")
def download(file_id: str, user=Depends(require_role("party","lawyer","admin"))):
    f = get_file(file_id)
    return StreamingResponse(f, media_type=f.content_type, headers={
        "Content-Disposition": f'attachment; filename="{f.filename}"'
    })

@router.post("/upload", response_model=UploadAck)
async def upload_file(
    case_id: str = Form(...),
    party: str = Form(...),  # "A" or "B"
    f: UploadFile = File(...),
    user=Depends(require_role("party","admin","lawyer")),
):
    data = await f.read()
    text, meta = sniff_and_parse(f.filename, f.content_type, data)
    meta.update({
        "uploader_user_id": user["sub"],
        "party": party,
        "case_id": case_id,
        "extracted_text": text[:1_000_000],  # cap
        "uploaded_at": int(time.time())
    })
    file_id = save_file(data, f.filename, f.content_type or "application/octet-stream", meta)
    # index small text as snippet
    db()["case_notes"].insert_one({
        "case_id": case_id,
        "file_id": file_id,
        "snippet": text[:5000]
    })
    return UploadAck(file_id=file_id, filename=f.filename, content_type=f.content_type or "")
