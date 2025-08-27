from fastapi import Header, HTTPException, Depends
from app.security import decode_token
from typing import Optional

def get_current_user(authorization: Optional[str] = Header(None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Missing bearer token")
    token = authorization.split(" ",1)[1]
    data = decode_token(token)
    if not data:
        raise HTTPException(401, "Invalid token")
    return data

def require_role(*roles: str):
    def dep(user=Depends(get_current_user)):
        if user.get("role") not in roles:
            raise HTTPException(403, "Forbidden")
        return user
    return dep
