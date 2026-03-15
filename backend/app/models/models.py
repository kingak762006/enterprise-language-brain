import uuid
import enum
from datetime import datetime
from sqlalchemy import String, Text, Boolean, Float, Integer, DateTime, ForeignKey, JSON
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

# Use String for UUID — works on SQLite and PostgreSQL
UUIDStr = String(36)


def new_uuid():
    return str(uuid.uuid4())


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    EMPLOYEE = "employee"


class ConfidenceLevel(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(UUIDStr, primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="employee")
    department_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("departments.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    department: Mapped["Department"] = relationship("Department", back_populates="users")
    sessions: Mapped[list["ConversationSession"]] = relationship("ConversationSession", back_populates="user")
    queries: Mapped[list["QueryLog"]] = relationship("QueryLog", back_populates="user")


class Department(Base):
    __tablename__ = "departments"
    id: Mapped[str] = mapped_column(UUIDStr, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    context_keywords: Mapped[str] = mapped_column(Text, default="{}")  # JSON stored as text for SQLite
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    users: Mapped[list["User"]] = relationship("User", back_populates="department")
    vocabulary_terms: Mapped[list["VocabularyTerm"]] = relationship("VocabularyTerm", back_populates="department")


class VocabularyTerm(Base):
    __tablename__ = "vocabulary_terms"
    id: Mapped[str] = mapped_column(UUIDStr, primary_key=True, default=new_uuid)
    term: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    definition: Mapped[str] = mapped_column(Text, nullable=False)
    aliases: Mapped[str] = mapped_column(Text, default="[]")  # JSON as text
    department_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("departments.id"), nullable=True)
    is_global: Mapped[bool] = mapped_column(Boolean, default=False)
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    created_by: Mapped[str] = mapped_column(UUIDStr, ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    department: Mapped["Department"] = relationship("Department", back_populates="vocabulary_terms")


class ConversationSession(Base):
    __tablename__ = "conversation_sessions"
    id: Mapped[str] = mapped_column(UUIDStr, primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("users.id"), nullable=False)
    department_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("departments.id"), nullable=True)
    context_memory: Mapped[str] = mapped_column(Text, default="{}")  # JSON as text
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    user: Mapped["User"] = relationship("User", back_populates="sessions")
    queries: Mapped[list["QueryLog"]] = relationship("QueryLog", back_populates="session")


class QueryLog(Base):
    __tablename__ = "query_logs"
    id: Mapped[str] = mapped_column(UUIDStr, primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("users.id"), nullable=True)
    session_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("conversation_sessions.id"), nullable=True)
    department_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("departments.id"), nullable=True)
    original_query: Mapped[str] = mapped_column(Text, nullable=False)
    detected_language: Mapped[str] = mapped_column(String(20), nullable=True)
    normalized_query: Mapped[str] = mapped_column(Text, nullable=True)
    ambiguous_terms: Mapped[str] = mapped_column(Text, default="[]")  # JSON as text
    matched_vocabulary: Mapped[str] = mapped_column(Text, default="[]")
    confidence_score: Mapped[float] = mapped_column(Float, nullable=True)
    confidence_level: Mapped[str] = mapped_column(String(20), nullable=True)
    clarification_asked: Mapped[bool] = mapped_column(Boolean, default=False)
    clarification_question: Mapped[str] = mapped_column(Text, nullable=True)
    clarification_answer: Mapped[str] = mapped_column(Text, nullable=True)
    final_response: Mapped[str] = mapped_column(Text, nullable=True)
    llm_provider: Mapped[str] = mapped_column(String(50), nullable=True)
    response_time_ms: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    user: Mapped["User"] = relationship("User", back_populates="queries")
    session: Mapped["ConversationSession"] = relationship("ConversationSession", back_populates="queries")


class LearnedPattern(Base):
    __tablename__ = "learned_patterns"
    id: Mapped[str] = mapped_column(UUIDStr, primary_key=True, default=new_uuid)
    pattern: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    suggested_interpretation: Mapped[str] = mapped_column(Text, nullable=True)
    department_id: Mapped[str] = mapped_column(UUIDStr, ForeignKey("departments.id"), nullable=True)
    occurrences: Mapped[int] = mapped_column(Integer, default=1)
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
