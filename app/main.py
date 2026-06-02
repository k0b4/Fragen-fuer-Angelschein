from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .db import engine, get_db
from .services.importer import import_questions_from_xlsx
from .services.test_generator import generate_test, get_generated_test

app = FastAPI(title="Angelschein Fragen")

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
def startup() -> None:
    models.Base.metadata.create_all(bind=engine)


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/import/xlsx", response_model=schemas.ImportResult)
def upload_xlsx(
    file: UploadFile = File(...),
    replace_existing: bool = Form(False),
    db: Session = Depends(get_db),
) -> schemas.ImportResult:
    if not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Bitte eine XLSX-Datei hochladen.")

    content = file.file.read()
    try:
        imported, skipped = import_questions_from_xlsx(db, content=content, replace_existing=replace_existing)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return schemas.ImportResult(imported=imported, skipped=skipped)


@app.get("/api/questions", response_model=list[schemas.QuestionOut])
def list_questions(
    fachgebiet: int | None = Query(default=None, ge=1, le=6),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[schemas.QuestionOut]:
    return crud.list_questions(db, fachgebiet=fachgebiet, search=search)


@app.put("/api/questions/{question_id}", response_model=schemas.QuestionOut)
def edit_question(question_id: int, payload: schemas.QuestionUpdate, db: Session = Depends(get_db)) -> schemas.QuestionOut:
    question = crud.get_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail="Frage nicht gefunden")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        return question

    updated = crud.update_question(db, question, changes)
    return updated


@app.post("/api/tests/generate", response_model=schemas.GeneratedTestOut)
def create_test(seed: int | None = None, db: Session = Depends(get_db)) -> schemas.GeneratedTestOut:
    try:
        generated = generate_test(db, seed=seed)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if generated is None:
        raise HTTPException(status_code=500, detail="Test konnte nicht erstellt werden")

    sorted_items = sorted(generated.questions, key=lambda item: item.position)
    return schemas.GeneratedTestOut(
        test_id=generated.id,
        created_at=generated.created_at,
        questions=[
            schemas.TestQuestionOut(
                position=item.position,
                question_id=item.question.id,
                fachgebiet=item.question.fachgebiet,
                frage=item.question.frage,
                option_a=item.question.option_a,
                option_b=item.question.option_b,
                option_c=item.question.option_c,
                option_d=item.question.option_d,
            )
            for item in sorted_items
        ],
    )


@app.get("/api/tests/{test_id}/solution", response_model=schemas.SolutionOut)
def test_solution(test_id: int, db: Session = Depends(get_db)) -> schemas.SolutionOut:
    generated = get_generated_test(db, test_id)
    if generated is None:
        raise HTTPException(status_code=404, detail="Test nicht gefunden")

    sorted_items = sorted(generated.questions, key=lambda item: item.position)
    return schemas.SolutionOut(
        test_id=generated.id,
        answers=[
            schemas.SolutionItem(
                position=item.position,
                question_id=item.question.id,
                richtige_option=item.question.richtige_option,
            )
            for item in sorted_items
        ],
    )
