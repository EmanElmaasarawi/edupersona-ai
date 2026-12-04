"""توحيد علامات الاستشهاد في رد النموذج وبناء قائمة المراجع."""
import re

from domain.entities import Answer, Chunk, Citation

# يقبل [1] و 【1】 و 【1†...】 والأرقام العربية
_MARKER = re.compile(r"[\[【]\s*(\d+)(?:†[^\]】]*)?\s*[\]】]")
SNIPPET_LENGTH = 160


def format_answer(raw: str, chunks: list[Chunk]) -> Answer:
    used: dict[int, int] = {}  # رقم المقطع الأصلي -> الرقم المعروض

    def renumber(match: re.Match) -> str:
        index = int(match.group(1))
        if not 1 <= index <= len(chunks):
            return ""
        used.setdefault(index, len(used) + 1)
        return f"[{used[index]}]"

    text = _MARKER.sub(renumber, raw).strip()
    citations = []
    for original, shown in used.items():
        chunk = chunks[original - 1]
        snippet = chunk.text[:SNIPPET_LENGTH]
        if len(chunk.text) > SNIPPET_LENGTH:
            snippet += "…"
        citations.append(Citation(shown, chunk.source, chunk.page, chunk.section_title, snippet))
    return Answer(text=text, citations=citations, grounded=bool(citations))
