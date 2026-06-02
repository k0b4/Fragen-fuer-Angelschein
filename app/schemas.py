from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class QuestionOut(BaseModel):
    id: int
    fachgebiet: int
    frage: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    richtige_option: str
    erklaerung: str | None = None
    usage_count: int
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class QuestionUpdate(BaseModel):
    fachgebiet: int | None = Field(default=None, ge=1, le=6)
    frage: str | None = None
    option_a: str | None = None
    option_b: str | None = None
    option_c: str | None = None
    option_d: str | None = None
    richtige_option: str | None = None
    erklaerung: str | None = None

    @field_validator("richtige_option")
    @classmethod
    def validate_richtige_option(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip().upper()
        if value not in {"A", "B", "C", "D"}:
            raise ValueError("richtige_option muss A, B, C oder D sein")
        return value


class ImportResult(BaseModel):
    imported: int
    skipped: int


class TestQuestionOut(BaseModel):
    position: int
    question_id: int
    fachgebiet: int
    frage: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str


class GeneratedTestOut(BaseModel):
    test_id: int
    created_at: datetime
    questions: list[TestQuestionOut]


class SolutionItem(BaseModel):
    position: int
    question_id: int
    richtige_option: str


class SolutionOut(BaseModel):
    test_id: int
    answers: list[SolutionItem]
