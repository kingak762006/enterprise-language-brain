from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Any
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    department_id: Optional[str] = None


class UserOut(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str]
    role: str
    department_id: Optional[str]
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginRequest(BaseModel):
    username: str
    password: str


class DepartmentCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    context_keywords: dict[str, str] = {}


class DepartmentOut(BaseModel):
    id: str
    name: str
    code: str
    description: Optional[str]
    context_keywords: dict
    created_at: datetime
    model_config = {"from_attributes": True}


class VocabularyTermCreate(BaseModel):
    term: str
    definition: str
    aliases: list[str] = []
    department_id: Optional[str] = None
    is_global: bool = False


class VocabularyTermOut(BaseModel):
    id: str
    term: str
    definition: str
    aliases: list[str]
    department_id: Optional[str]
    is_global: bool
    usage_count: int
    created_at: datetime
    model_config = {"from_attributes": True}


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    department_code: Optional[str] = None


class QueryResponse(BaseModel):
    query_id: str
    original_query: str
    normalized_query: str
    detected_language: str
    confidence_score: float
    confidence_level: str
    ambiguous_terms: list[dict]
    needs_clarification: bool
    clarification_question: Optional[str]
    response: Optional[str]
    response_time_ms: int
    department_used: Optional[str]
    vocabulary_matched: list[str]
    llm_provider: Optional[str]


class SessionCreate(BaseModel):
    department_id: Optional[str] = None


class SessionOut(BaseModel):
    id: str
    user_id: str
    department_id: Optional[str]
    context_memory: dict
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class ClarificationRequest(BaseModel):
    session_id: str
    query_id: str
    clarification: str


class AnalyticsOverview(BaseModel):
    total_queries: int
    high_confidence_pct: float
    medium_confidence_pct: float
    low_confidence_pct: float
    clarification_rate: float
    avg_response_time_ms: float
    top_ambiguous_terms: list[dict]
    queries_by_language: dict[str, int]
    llm_provider_used: str
