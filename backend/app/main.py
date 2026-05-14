from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from . import models
from .routers import auth, categories, items, users

Base.metadata.create_all(bind=engine)


def seed_defaults():
    db: Session = SessionLocal()
    try:
        if db.query(models.Category).count() == 0:
            for name in ("Общее", "Работа", "Личное"):
                db.add(models.Category(name=name))
            db.commit()
    finally:
        db.close()


seed_defaults()

app = FastAPI(title="Demo API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(items.router)


@app.get("/health")
def health():
    return {"ok": True}
