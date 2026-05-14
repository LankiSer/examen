from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import auth, models, schemas
from ..database import get_db

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=List[schemas.CategoryPublic])
def list_categories(db: Session = Depends(get_db)):
    return db.query(models.Category).order_by(models.Category.id).all()


@router.post("/", response_model=schemas.CategoryPublic, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.require_admin),
):
    exists = db.query(models.Category).filter(models.Category.name == payload.name).first()
    if exists:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Категория с таким именем уже есть")
    row = models.Category(name=payload.name)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.patch("/{category_id}", response_model=schemas.CategoryPublic)
def update_category(
    category_id: int,
    payload: schemas.CategoryUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.require_admin),
):
    row = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Категория не найдена")
    if payload.name is not None:
        clash = (
            db.query(models.Category)
            .filter(models.Category.name == payload.name, models.Category.id != category_id)
            .first()
        )
        if clash:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Имя уже занято")
        row.name = payload.name
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.require_admin),
):
    row = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Категория не найдена")
    if row.items:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Сначала удалите или перенесите записи в этой категории",
        )
    db.delete(row)
    db.commit()
    return None
