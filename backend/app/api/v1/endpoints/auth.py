from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.models.models import User
from app.schemas.schemas import UserCreate, UserOut, Token, LoginRequest
from app.core.security import verify_password, get_password_hash, create_access_token, oauth2_scheme, decode_token

router = APIRouter(prefix="/auth", tags=["auth"])


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    payload = decode_token(token)
    result = await db.execute(select(User).where(User.id == payload["sub"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/register", response_model=UserOut, status_code=201)
async def register(body: UserCreate, db: AsyncSession = Depends(get_db)):
    for field, value, col in [("email", body.email, User.email), ("username", body.username, User.username)]:
        r = await db.execute(select(User).where(col == value))
        if r.scalar_one_or_none():
            raise HTTPException(400, f"{field.capitalize()} already taken")
    user = User(
        email=body.email, username=body.username,
        hashed_password=get_password_hash(body.password),
        full_name=body.full_name, department_id=body.department_id,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return _user_out(user)


@router.post("/login", response_model=Token)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(User).where(User.username == body.username))
    user = r.scalar_one_or_none()
    if not user or not verify_password(body.password, user.hashed_password) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user.id, "role": user.role})
    return Token(access_token=token, user=_user_out(user))


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return _user_out(user)


def _user_out(u: User) -> UserOut:
    return UserOut(
        id=u.id, email=u.email, username=u.username,
        full_name=u.full_name, role=u.role,
        department_id=u.department_id, is_active=u.is_active,
        created_at=u.created_at,
    )
