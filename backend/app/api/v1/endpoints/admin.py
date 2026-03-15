from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.models.models import User, Department, VocabularyTerm, LearnedPattern, new_uuid
from app.schemas.schemas import DepartmentCreate, DepartmentOut, VocabularyTermCreate, VocabularyTermOut
from app.api.v1.endpoints.auth import get_current_user
from app.utils import load_json, dump_json

router = APIRouter(prefix="/admin", tags=["admin"])


async def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Admin access required")
    return user


def _dept_out(d: Department) -> DepartmentOut:
    return DepartmentOut(id=d.id, name=d.name, code=d.code, description=d.description,
                         context_keywords=load_json(d.context_keywords, {}), created_at=d.created_at)


def _vocab_out(v: VocabularyTerm) -> VocabularyTermOut:
    return VocabularyTermOut(id=v.id, term=v.term, definition=v.definition,
                              aliases=load_json(v.aliases, []), department_id=v.department_id,
                              is_global=v.is_global, usage_count=v.usage_count, created_at=v.created_at)


@router.get("/departments", response_model=list[DepartmentOut])
async def list_departments(db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Department).order_by(Department.name))
    return [_dept_out(d) for d in r.scalars().all()]


@router.post("/departments", response_model=DepartmentOut, status_code=201)
async def create_department(body: DepartmentCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Department).where(Department.code == body.code.upper()))
    if r.scalar_one_or_none():
        raise HTTPException(400, f"Code '{body.code}' exists")
    dept = Department(id=new_uuid(), name=body.name, code=body.code.upper(),
                      description=body.description, context_keywords=dump_json(body.context_keywords))
    db.add(dept)
    await db.flush()
    await db.refresh(dept)
    return _dept_out(dept)


@router.put("/departments/{dept_id}", response_model=DepartmentOut)
async def update_department(dept_id: str, body: DepartmentCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Department).where(Department.id == dept_id))
    dept = r.scalar_one_or_none()
    if not dept:
        raise HTTPException(404, "Not found")
    dept.name = body.name
    dept.code = body.code.upper()
    dept.description = body.description
    dept.context_keywords = dump_json(body.context_keywords)
    await db.flush()
    await db.refresh(dept)
    return _dept_out(dept)


@router.delete("/departments/{dept_id}", status_code=204)
async def delete_department(dept_id: str, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Department).where(Department.id == dept_id))
    dept = r.scalar_one_or_none()
    if not dept:
        raise HTTPException(404, "Not found")
    await db.delete(dept)


@router.get("/vocabulary", response_model=list[VocabularyTermOut])
async def list_vocabulary(department_id: str = None, db: AsyncSession = Depends(get_db)):
    q = select(VocabularyTerm).order_by(VocabularyTerm.usage_count.desc())
    if department_id:
        q = q.where(VocabularyTerm.department_id == department_id)
    r = await db.execute(q)
    return [_vocab_out(v) for v in r.scalars().all()]


@router.post("/vocabulary", response_model=VocabularyTermOut, status_code=201)
async def create_vocab(body: VocabularyTermCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    vt = VocabularyTerm(id=new_uuid(), term=body.term, definition=body.definition,
                         aliases=dump_json(body.aliases), department_id=body.department_id,
                         is_global=body.is_global, created_by=admin.id)
    db.add(vt)
    await db.flush()
    await db.refresh(vt)
    return _vocab_out(vt)


@router.delete("/vocabulary/{term_id}", status_code=204)
async def delete_vocab(term_id: str, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(VocabularyTerm).where(VocabularyTerm.id == term_id))
    vt = r.scalar_one_or_none()
    if not vt:
        raise HTTPException(404, "Not found")
    await db.delete(vt)


@router.get("/patterns")
async def list_patterns(admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(LearnedPattern).where(LearnedPattern.is_approved == False)
                          .order_by(LearnedPattern.occurrences.desc()))
    return [{"id": p.id, "pattern": p.pattern, "suggested_interpretation": p.suggested_interpretation,
             "occurrences": p.occurrences, "confidence": p.confidence, "last_seen": p.last_seen.isoformat()}
            for p in r.scalars().all()]


@router.post("/patterns/{pattern_id}/approve", status_code=201)
async def approve_pattern(pattern_id: str, body: VocabularyTermCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(LearnedPattern).where(LearnedPattern.id == pattern_id))
    pat = r.scalar_one_or_none()
    if not pat:
        raise HTTPException(404, "Not found")
    pat.is_approved = True
    vt = VocabularyTerm(id=new_uuid(), term=body.term, definition=body.definition,
                         aliases=dump_json(body.aliases), department_id=body.department_id,
                         is_global=body.is_global, created_by=admin.id)
    db.add(vt)
    await db.flush()
    return {"message": f"'{body.term}' added to vocabulary"}
