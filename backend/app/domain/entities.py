from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class Section:
    id: str
    order: int
    title: str
    content: str
    source: str
    page: int | None = None


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    description: str
    sections: tuple[Section, ...]

    def section(self, section_id: str) -> Section | None:
        return next((s for s in self.sections if s.id == section_id), None)


@dataclass(frozen=True)
class Chunk:
    section_id: str
    section_title: str
    text: str
    source: str
    page: int | None = None


@dataclass(frozen=True)
class Citation:
    id: int
    source: str
    page: int | None
    section: str
    snippet: str


@dataclass(frozen=True)
class Answer:
    text: str
    citations: list[Citation]
    grounded: bool


@dataclass(frozen=True)
class Turn:
    question: str
    answer: str
    topic: str = ""  # آخر سؤال مستقل، تعتمد عليه أسئلة المتابعة


@dataclass
class Session:
    id: str
    lesson_id: str
    current_section_id: str
    created_at: datetime
    history: list[Turn] = field(default_factory=list)
