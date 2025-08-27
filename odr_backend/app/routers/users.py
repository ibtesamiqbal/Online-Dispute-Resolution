from fastapi import APIRouter, Depends
from app.deps import require_role
from app.services.storage import db

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
def me(user=Depends(require_role("party","lawyer","admin"))):
    u = db()["users"].find_one({"_id": __import__("bson").ObjectId(user["sub"])})
    return {"id": user["sub"], "email": u["email"], "role": u["role"], "name": u["name"]}
