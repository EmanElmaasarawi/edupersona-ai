import json
from pathlib import Path

from domain.entities import Lesson, Section


class JsonLessonRepository:
    def __init__(self, directory: Path):
        self._lessons: dict[str, Lesson] = {}
        for path in sorted(directory.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            sections = sorted((Section(**s) for s in data["sections"]), key=lambda s: s.order)
            if not sections:
                raise ValueError(f"Lesson {path.name} has no sections")
            self._lessons[data["id"]] = Lesson(
                data["id"], data["title"], data.get("description", ""), tuple(sections)
            )

        # ملفات PDF: معرف الدرس هو اسم الملف (وله الأولوية على JSON بنفس المعرف)
        pdfs = sorted(directory.glob("*.pdf"))
        if pdfs:
            from infrastructure.pdf_loader import load_pdf_lesson

            for path in pdfs:
                self._lessons[path.stem] = load_pdf_lesson(path)

    def get(self, lesson_id: str) -> Lesson | None:
        return self._lessons.get(lesson_id)

    def list_all(self) -> list[Lesson]:
        return list(self._lessons.values())
