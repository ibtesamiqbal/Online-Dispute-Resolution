from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from app.deps import require_role
from app.services.storage import db
import docx2txt
from datetime import datetime
import tempfile, os
from bson import ObjectId

router = APIRouter(prefix="/cases", tags=["cases"])

# --------- Create a new case ---------
@router.post("", response_model=dict)
def create_case(payload: dict, user=Depends(require_role("party","admin"))):
    """
    Create a new case.
    """
    cases = db()["cases"]
    doc = {
        "title": payload.get("title"),
        "status": "open",
        "party_a_id": payload.get("party_a_id"),
        "party_b_id": payload.get("party_b_id"),
        "assigned_lawyer_id": None,
        "description": payload.get("description") or "",
        "created_at": datetime.utcnow()
    }
    _id = cases.insert_one(doc).inserted_id
    doc["id"] = str(_id)
    doc["_id"] = _id
    return {k: doc[k] for k in ["id","title","status","party_a_id","party_b_id","assigned_lawyer_id"]}


# --------- Upload document to a case ---------
@router.post("/{case_id}/upload-doc")
async def upload_case_doc(
    case_id: str,
    file: UploadFile = File(...),
    user=Depends(require_role("party","admin"))
):
    """
    Upload a .docx file and extract text for a case
    """
    if not file.filename.endswith(".docx"):
        raise HTTPException(400, "Only .docx files are supported.")

    # Verify case exists
    case = db()["cases"].find_one({"_id": ObjectId(case_id)})
    if not case:
        raise HTTPException(404, "Case not found.")

    # Save temporary file
    contents = await file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    # Extract text
    extracted_text = docx2txt.process(tmp_path)
    os.remove(tmp_path)

    if not extracted_text.strip():
        raise HTTPException(400, "Could not extract any text from this file.")

    # Save file + extracted text to MongoDB GridFS
    fs = db()["fs.files"]
    file_id = fs.insert_one({
        "filename": file.filename,
        "content_type": file.content_type,
        "upload_date": datetime.utcnow(),
        "metadata": {
            "case_id": str(case_id),
            "extracted_text": extracted_text
        }
    }).inserted_id

    return {"ok": True, "file_id": str(file_id), "extracted_text_preview": extracted_text[:200]}
