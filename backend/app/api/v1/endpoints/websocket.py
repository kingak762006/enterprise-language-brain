import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from app.db.session import AsyncSessionLocal
from app.models.models import User, Department, VocabularyTerm, ConversationSession
from app.services import desl
from app.core.security import decode_token
from app.utils import load_json, dump_json

router = APIRouter(prefix="/ws", tags=["websocket"])


@router.websocket("/chat/{session_id}")
async def ws_chat(websocket: WebSocket, session_id: str):
    await websocket.accept()
    user = None
    session_memory: dict = {}
    history: list = []

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except Exception:
                await websocket.send_json({"type": "error", "message": "Invalid JSON"})
                continue

            t = msg.get("type")

            if t == "auth":
                try:
                    payload = decode_token(msg.get("token", ""))
                    async with AsyncSessionLocal() as db:
                        r = await db.execute(select(User).where(User.id == payload["sub"]))
                        user = r.scalar_one_or_none()
                        r2 = await db.execute(select(ConversationSession).where(ConversationSession.id == session_id))
                        sess = r2.scalar_one_or_none()
                        if sess:
                            session_memory = load_json(sess.context_memory, {})
                    await websocket.send_json({"type": "auth_ok", "username": user.username if user else "guest"})
                except Exception as e:
                    await websocket.send_json({"type": "auth_error", "message": str(e)})

            elif t == "query":
                if not user:
                    await websocket.send_json({"type": "error", "message": "Not authenticated"})
                    continue
                query_text = msg.get("query", "").strip()
                if not query_text:
                    continue
                await websocket.send_json({"type": "thinking"})

                async with AsyncSessionLocal() as db:
                    department = None
                    if user.department_id:
                        r = await db.execute(select(Department).where(Department.id == user.department_id))
                        department = r.scalar_one_or_none()
                    vr = await db.execute(
                        select(VocabularyTerm).where(
                            (VocabularyTerm.is_global == True) |
                            (VocabularyTerm.department_id == user.department_id)
                        )
                    )
                    vocab = [{"term": v.term, "definition": v.definition, "aliases": load_json(v.aliases, [])}
                             for v in vr.scalars().all()]

                result = await desl.process(
                    query=query_text,
                    dept_code=department.code if department else None,
                    dept_name=department.name if department else None,
                    dept_keywords=load_json(department.context_keywords, {}) if department else {},
                    vocabulary=vocab,
                    session_memory=session_memory,
                    history=history,
                )

                history.append({"role": "user", "content": query_text})
                if result.response:
                    history.append({"role": "assistant", "content": result.response})

                await websocket.send_json({
                    "type": "response",
                    "data": {
                        "response": result.response,
                        "confidence_score": result.confidence_score,
                        "confidence_level": result.confidence_level,
                        "detected_language": result.detected_language,
                        "ambiguous_terms": result.ambiguous_terms,
                        "needs_clarification": result.needs_clarification,
                        "clarification_question": result.clarification_question,
                        "clarification_term": result.clarification_term,
                        "vocabulary_matched": result.vocabulary_matched,
                        "llm_provider": result.llm_provider,
                        "response_time_ms": result.response_time_ms,
                    }
                })

            elif t == "clarification":
                term = msg.get("term")
                answer = msg.get("answer")
                if term and answer:
                    session_memory[term] = answer
                    async with AsyncSessionLocal() as db:
                        r = await db.execute(select(ConversationSession).where(ConversationSession.id == session_id))
                        sess = r.scalar_one_or_none()
                        if sess:
                            mem = load_json(sess.context_memory, {})
                            mem[term] = answer
                            sess.context_memory = dump_json(mem)
                            await db.commit()
                    await websocket.send_json({"type": "clarification_saved", "term": term, "answer": answer})

            elif t == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        pass
