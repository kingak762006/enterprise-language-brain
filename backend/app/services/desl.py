"""
Dynamic Enterprise Semantic Layer (DESL)
Orchestrates: multilingual → ambiguity → LLM → response
"""
import time
from dataclasses import dataclass, field
from typing import Optional
from app.services import multilingual, ambiguity, llm


@dataclass
class DELSResult:
    original_query: str
    normalized_query: str
    detected_language: str
    confidence_score: float
    confidence_level: str
    ambiguous_terms: list[dict] = field(default_factory=list)
    needs_clarification: bool = False
    clarification_question: Optional[str] = None
    clarification_term: Optional[str] = None
    response: Optional[str] = None
    response_time_ms: int = 0
    department_used: Optional[str] = None
    vocabulary_matched: list[str] = field(default_factory=list)
    llm_provider: Optional[str] = None


async def process(
    query: str,
    dept_code: Optional[str] = None,
    dept_name: Optional[str] = None,
    dept_keywords: Optional[dict] = None,
    vocabulary: Optional[list[dict]] = None,
    session_memory: Optional[dict] = None,
    history: Optional[list[dict]] = None,
) -> DELSResult:
    t0 = time.time()
    vocabulary = vocabulary or []
    session_memory = session_memory or {}
    history = history or []
    dept_keywords = dept_keywords or {}

    lang_result = multilingual.analyze(query)
    amb_result = ambiguity.analyze(
        query=lang_result.normalized,
        dept=dept_code,
        vocab=vocabulary,
        session_memory=session_memory,
    )

    result = DELSResult(
        original_query=query,
        normalized_query=lang_result.normalized,
        detected_language=lang_result.language,
        confidence_score=amb_result.confidence,
        confidence_level=amb_result.level,
        ambiguous_terms=[{"term": t.term, "interpretations": t.interpretations, "resolved": t.resolved, "resolved_by": t.resolved_by} for t in amb_result.terms],
        needs_clarification=amb_result.needs_clarification,
        clarification_question=amb_result.clarification_question,
        clarification_term=amb_result.clarification_term,
        department_used=dept_code,
        vocabulary_matched=[t.term for t in amb_result.terms if t.resolved_by == "vocabulary"],
    )

    # Low confidence + unresolved → return clarification without LLM call
    if amb_result.level == "low" and amb_result.needs_clarification:
        result.response = amb_result.clarification_question
        result.response_time_ms = int((time.time() - t0) * 1000)
        return result

    resolved_terms = [{"term": t.term, "resolved": t.resolved} for t in amb_result.terms if t.resolved]

    response_text, provider = await llm.chat(
        query=query,
        language=lang_result.language,
        normalized=lang_result.normalized,
        department=f"{dept_name} ({dept_code})" if dept_name else dept_code,
        dept_context=dept_keywords,
        resolved_terms=resolved_terms,
        session_memory=session_memory,
        vocabulary=vocabulary,
        history=history,
    )

    result.response = response_text
    result.llm_provider = provider
    result.response_time_ms = int((time.time() - t0) * 1000)
    return result
