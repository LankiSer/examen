from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import auth, models, schemas
from ..database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserPublic)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    if auth.get_user_by_email(db, payload.email):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email уже занят")
    user_count = db.query(models.User).count()
    role = schemas.Role.admin.value if user_count == 0 else schemas.Role.user.value
    user = models.User(
        email=payload.email,
        hashed_password=auth.get_password_hash(payload.password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Неверный email или пароль")
    token = auth.create_access_token(str(user.id))
    return schemas.Token(access_token=token)


@router.get("/me", response_model=schemas.UserPublic)
def me(user: models.User = Depends(auth.get_current_user)):
    return user
