from fastapi import APIRouter, Depends, HTTPException
from app.deps import require_role
from app.services.storage import db
from bson import ObjectId

router = APIRouter(prefix="/lawyers", tags=["lawyers"])

@router.get("")
def list_lawyers(user=Depends(require_role("party","admin","lawyer"))):
    # Return basic info for lawyers in the system
    cur = db()["users"].find({"role": "lawyer"}, {"name": 1, "email": 1})
    return [{"name": d.get("name"), "email": d.get("email")} for d in cur]

@router.post("/submit-to-lawyer")
def submit_to_lawyer(case_id: str, user=Depends(require_role("party","admin","lawyer"))):
    case = db()["cases"].find_one({"_id": ObjectId(case_id)})
    if not case:
        raise HTTPException(404, "Case not found")
    if not case.get("assigned_lawyer_id"):
        raise HTTPException(400, "No lawyer assigned")
    # create an in-app inbox item for the lawyer
    db()["lawyer_inbox"].insert_one({
        "lawyer_id": case["assigned_lawyer_id"],
        "case_id": str(case["_id"]),
        "created_at": __import__("time").time(),
        "status": "new"
    })
    return {"ok": True}
