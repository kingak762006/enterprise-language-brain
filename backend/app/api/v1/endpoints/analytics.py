from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from collections import Counter
from app.db.session import get_db
from app.models.models import QueryLog
from app.schemas.schemas import AnalyticsOverview
from app.core.config import settings
from app.utils import load_json

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def overview(db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(QueryLog))
    logs = r.scalars().all()
    total = len(logs)
    empty = AnalyticsOverview(total_queries=0, high_confidence_pct=0, medium_confidence_pct=0,
                               low_confidence_pct=0, clarification_rate=0, avg_response_time_ms=0,
                               top_ambiguous_terms=[], queries_by_language={}, llm_provider_used=settings.LLM_PROVIDER)
    if total == 0:
        return empty

    high   = sum(1 for l in logs if l.confidence_level == "high")
    medium = sum(1 for l in logs if l.confidence_level == "medium")
    low    = sum(1 for l in logs if l.confidence_level == "low")
    clarif = sum(1 for l in logs if l.clarification_asked)

    all_terms = []
    for l in logs:
        terms = load_json(l.ambiguous_terms, [])
        all_terms.extend(t["term"] for t in terms if isinstance(t, dict))

    lang_counts = Counter(l.detected_language for l in logs if l.detected_language)
    avg_rt = sum(l.response_time_ms or 0 for l in logs) / total

    return AnalyticsOverview(
        total_queries=total,
        high_confidence_pct=round(high / total * 100, 1),
        medium_confidence_pct=round(medium / total * 100, 1),
        low_confidence_pct=round(low / total * 100, 1),
        clarification_rate=round(clarif / total * 100, 1),
        avg_response_time_ms=round(avg_rt),
        top_ambiguous_terms=[{"term": t, "count": c} for t, c in Counter(all_terms).most_common(10)],
        queries_by_language=dict(lang_counts),
        llm_provider_used=settings.LLM_PROVIDER,
    )


@router.get("/queries/recent")
async def recent(limit: int = 20, db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(QueryLog).order_by(QueryLog.created_at.desc()).limit(limit))
    logs = r.scalars().all()
    return [{
        "id": l.id, "query": l.original_query, "language": l.detected_language,
        "confidence_score": l.confidence_score, "confidence_level": l.confidence_level,
        "clarification_asked": l.clarification_asked, "response_time_ms": l.response_time_ms,
        "llm_provider": l.llm_provider, "created_at": l.created_at.isoformat(),
    } for l in logs]
