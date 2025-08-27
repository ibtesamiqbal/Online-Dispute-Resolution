from fastapi import APIRouter, HTTPException, Body
from app.models import UserCreate, UserOut, TokenOut
from app.security import hash_password, verify_password, create_access_token
from app.services.storage import db
from bson import ObjectId

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(user: UserCreate):
    users = db()["users"]
    if users.find_one({"email": user.email}):
        raise HTTPException(400, "Email already registered")
    _id = users.insert_one({
        "email": user.email,
        "password": hash_password(user.password),
        "role": user.role,
        "name": user.name
    }).inserted_id
    return {"id": str(_id), "email": user.email, "role": user.role, "name": user.name}

@router.post("/login", response_model=TokenOut)
def login(email: str = Body(...), password: str = Body(...)):
    users = db()["users"]
    u = users.find_one({"email": email})
    if not u or not verify_password(password, u["password"]):
        raise HTTPException(401, "Invalid credentials")
    token = create_access_token(str(u["_id"]), u["role"])
    return {"access_token": token}
