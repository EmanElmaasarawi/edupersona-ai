from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class _Request(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


ID_PATTERN = r"^[A-Za-z0-9_-]{1,64}$"


class SessionCreate(_Request):
    lesson_id: str = Field(pattern=ID_PATTERN)


class SessionUpdate(_Request):
    current_section_id: str = Field(pattern=ID_PATTERN)


class ChatRequest(_Request):
    session_id: str = Field(pattern=ID_PATTERN)
    lesson_id: str = Field(pattern=ID_PATTERN)
    section_id: str = Field(pattern=ID_PATTERN)
    question: str = Field(min_length=1, max_length=500)


class SectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    order: int
    title: str
    content: str


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    description: str
    sections: list[SectionOut]


class SectionSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    order: int
    title: str


class LessonSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    sections: list[SectionSummary]


class SessionOut(BaseModel):
    session_id: str
    lesson_id: str
    current_section_id: str
    created_at: datetime


class CitationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source: str
    page: int | None
    section: str
    snippet: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: list[CitationOut]
    grounded: bool


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
