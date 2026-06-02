import random

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from ..models import GeneratedTest, GeneratedTestQuestion, Question


def _pick_diverse(questions: list[Question], count: int, rng: random.Random) -> list[Question]:
    if len(questions) < count:
        raise ValueError("Zu wenige Fragen im Fachgebiet vorhanden.")

    remaining = list(questions)
    selected: list[Question] = []

    for _ in range(count):
        weights = [1 / (1 + question.usage_count) for question in remaining]
        index = rng.choices(range(len(remaining)), weights=weights, k=1)[0]
        selected.append(remaining.pop(index))

    return selected


def generate_test(db: Session, seed: int | None = None) -> GeneratedTest:
    rng = random.Random(seed)
    all_selected: list[Question] = []

    for fachgebiet in range(1, 7):
        questions = list(
            db.scalars(select(Question).where(Question.fachgebiet == fachgebiet).order_by(Question.id.asc())).all()
        )
        if len(questions) < 5:
            raise ValueError(f"Fachgebiet {fachgebiet} hat weniger als 5 Fragen.")

        all_selected.extend(_pick_diverse(questions, 5, rng))

    rng.shuffle(all_selected)

    generated_test = GeneratedTest()
    db.add(generated_test)
    db.flush()

    for position, question in enumerate(all_selected, start=1):
        question.usage_count += 1
        db.add(
            GeneratedTestQuestion(
                test_id=generated_test.id,
                question_id=question.id,
                position=position,
            )
        )

    db.commit()
    db.refresh(generated_test)

    result = db.execute(
        select(GeneratedTest)
        .where(GeneratedTest.id == generated_test.id)
        .options(joinedload(GeneratedTest.questions).joinedload(GeneratedTestQuestion.question))
    )
    return result.unique().scalars().first()


def get_generated_test(db: Session, test_id: int) -> GeneratedTest | None:
    result = db.execute(
        select(GeneratedTest)
        .where(GeneratedTest.id == test_id)
        .options(joinedload(GeneratedTest.questions).joinedload(GeneratedTestQuestion.question))
    )
    return result.unique().scalars().first()
