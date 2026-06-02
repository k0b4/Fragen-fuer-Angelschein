from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from . import models


def list_questions(db: Session, fachgebiet: int | None = None, search: str | None = None) -> list[models.Question]:
    query: Select[tuple[models.Question]] = select(models.Question)

    if fachgebiet is not None:
        query = query.where(models.Question.fachgebiet == fachgebiet)

    if search:
        like_term = f"%{search.strip()}%"
        query = query.where(models.Question.frage.ilike(like_term))

    query = query.order_by(models.Question.fachgebiet.asc(), models.Question.id.asc())
    return list(db.scalars(query).all())


def get_question(db: Session, question_id: int) -> models.Question | None:
    return db.get(models.Question, question_id)


def update_question(db: Session, question: models.Question, changes: dict) -> models.Question:
    for key, value in changes.items():
        setattr(question, key, value)
    db.add(question)
    db.commit()
    db.refresh(question)
    return question
