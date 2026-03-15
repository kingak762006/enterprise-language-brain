import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.models.models import User, Department, VocabularyTerm, ConversationSession, QueryLog
from app.schemas.schemas import QueryRequest, QueryResponse, ClarificationRequest, SessionCreate, SessionOut
from app.services import desl
from app.api.v1.endpoints.auth import get_current_user
from app.utils import load_json, dump_json
from app.models.models import new_uuid

router = APIRouter(prefix="/query", tags=["query"])


async def _load_context(user, dept_code, db):
    department = None
    code = dept_code
    if not code and user.department_id:
        r = await db.execute(select(Department).where(Department.id == user.department_id))
        department = r.scalar_one_or_none()
        if department:
            code = department.code
    elif code:
        r = await db.execute(select(Department).where(Department.code == code))
        department = r.scalar_one_or_none()
    vocab_q = select(VocabularyTerm).where(
        (VocabularyTerm.is_global == True) |
        (VocabularyTerm.department_id == (department.id if department else None))
    )
    vocab = (await db.execute(vocab_q)).scalars().all()
    return department, code, [
        {"term": v.term, "definition": v.definition, "aliases": load_json(v.aliases, [])}
        for v in vocab
    ], vocab


@router.post("/session", response_model=SessionOut, status_code=201)
async def create_session(body: SessionCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    s = ConversationSession(
        id=new_uuid(), user_id=user.id,
        department_id=body.department_id or user.department_id,
        context_memory="{}"
    )
    db.add(s)
    await db.flush()
    await db.refresh(s)
    return SessionOut(id=s.id, user_id=s.user_id, department_id=s.department_id,
                      context_memory={}, is_active=s.is_active, created_at=s.created_at)


@router.post("", response_model=QueryResponse)
async def process_query(body: QueryRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    session = None
    session_memory = {}
    if body.session_id:
        r = await db.execute(select(ConversationSession).where(
            ConversationSession.id == body.session_id,
            ConversationSession.user_id == user.id,
        ))
        session = r.scalar_one_or_none()
        if session:
            session_memory = load_json(session.context_memory, {})

    department, code, vocab_list, vocab_objs = await _load_context(user, body.department_code, db)

    result = await desl.process(
        query=body.query, dept_code=code,
        dept_name=department.name if department else None,
        dept_keywords=load_json(department.context_keywords, {}) if department else {},
        vocabulary=vocab_list, session_memory=session_memory,
    )

    log = QueryLog(
        id=new_uuid(), user_id=user.id,
        session_id=session.id if session else None,
        department_id=department.id if department else None,
        original_query=body.query,
        detected_language=result.detected_language,
        normalized_query=result.normalized_query,
        ambiguous_terms=dump_json(result.ambiguous_terms),
        matched_vocabulary=dump_json(result.vocabulary_matched),
        confidence_score=result.confidence_score,
        confidence_level=result.confidence_level,
        clarification_asked=result.needs_clarification,
        clarification_question=result.clarification_question,
        final_response=result.response,
        llm_provider=result.llm_provider,
        response_time_ms=result.response_time_ms,
    )
    db.add(log)
    for vo in vocab_objs:
        if vo.term in result.vocabulary_matched:
            vo.usage_count += 1
    await db.flush()
    await db.refresh(log)

    return QueryResponse(
        query_id=log.id, original_query=result.original_query,
        normalized_query=result.normalized_query,
        detected_language=result.detected_language,
        confidence_score=result.confidence_score,
        confidence_level=result.confidence_level,
        ambiguous_terms=result.ambiguous_terms,
        needs_clarification=result.needs_clarification,
        clarification_question=result.clarification_question,
        response=result.response, response_time_ms=result.response_time_ms,
        department_used=result.department_used,
        vocabulary_matched=result.vocabulary_matched,
        llm_provider=result.llm_provider,
    )


@router.post("/clarify", response_model=QueryResponse)
async def clarify(body: ClarificationRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(QueryLog).where(QueryLog.id == body.query_id, QueryLog.user_id == user.id))
    log = r.scalar_one_or_none()
    if not log:
        raise HTTPException(404, "Query not found")
    log.clarification_answer = body.clarification
    if log.session_id:
        r = await db.execute(select(ConversationSession).where(ConversationSession.id == log.session_id))
        sess = r.scalar_one_or_none()
        if sess:
            mem = load_json(sess.context_memory, {})
            terms = load_json(log.ambiguous_terms, [])
            for t in terms:
                if not t.get("resolved"):
                    mem[t["term"]] = body.clarification
                    break
            sess.context_memory = dump_json(mem)
    await db.flush()
    return await process_query(QueryRequest(query=log.original_query, session_id=log.session_id), user, db)
