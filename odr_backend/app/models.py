from typing import Literal, Optional, List, Dict, Any
from pydantic import BaseModel, Field

Role = Literal["party", "lawyer", "admin"]

class UserCreate(BaseModel):
    email: str
    password: str
    role: Role = "party"
    name: str

class UserOut(BaseModel):
    id: str
    email: str
    role: Role
    name: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class CaseCreate(BaseModel):
    title: str
    party_a_id: str
    party_b_id: str
    description: str | None = None

class CaseOut(BaseModel):
    id: str
    title: str
    status: Literal["open","processing","resolved"] = "open"
    party_a_id: str
    party_b_id: str
    assigned_lawyer_id: str | None = None

class UploadAck(BaseModel):
    file_id: str
    filename: str
    content_type: str

class GenerateRequest(BaseModel):
    case_id: str
    instructions: str | None = None

class SolutionOut(BaseModel):
    id: str
    case_id: str
    options: List[Dict[str, Any]]  # 3 options
    docx_file_id: str
    pdf_file_id: str | None = None

class AssignLawyerRequest(BaseModel):
    case_id: str
    lawyer_id: str
