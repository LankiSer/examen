from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from .. import auth, models, schemas
from ..database import get_db

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/", response_model=List[schemas.ItemPublic])
def list_items(
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    q = db.query(models.Item).options(joinedload(models.Item.category))
    if user.role != schemas.Role.admin.value:
        q = q.filter(models.Item.owner_id == user.id)
    return q.order_by(models.Item.id.desc()).all()


@router.post("/", response_model=schemas.ItemPublic, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: schemas.ItemCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    cat = db.query(models.Category).filter(models.Category.id == payload.category_id).first()
    if not cat:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Категория не найдена")
    row = models.Item(
        title=payload.title,
        description=payload.description,
        category_id=payload.category_id,
        owner_id=user.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    row = (
        db.query(models.Item)
        .options(joinedload(models.Item.category))
        .filter(models.Item.id == row.id)
        .first()
    )
    return row


@router.patch("/{item_id}", response_model=schemas.ItemPublic)
def update_item(
    item_id: int,
    payload: schemas.ItemUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    row = (
        db.query(models.Item)
        .options(joinedload(models.Item.category))
        .filter(models.Item.id == item_id)
        .first()
    )
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Запись не найдена")
    if user.role != schemas.Role.admin.value and row.owner_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Нет прав на изменение")
    if payload.category_id is not None:
        cat = db.query(models.Category).filter(models.Category.id == payload.category_id).first()
        if not cat:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Категория не найдена")
        row.category_id = payload.category_id
    if payload.title is not None:
        row.title = payload.title
    if payload.description is not None:
        row.description = payload.description
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    row = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Запись не найдена")
    if user.role != schemas.Role.admin.value and row.owner_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Нет прав на удаление")
    db.delete(row)
    db.commit()
    return None
