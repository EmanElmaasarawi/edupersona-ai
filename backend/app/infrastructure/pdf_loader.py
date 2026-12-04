"""تحويل ملف PDF إلى درس: كل صفحة فيها نص تصبح قسما، ورقم الصفحة يظهر في المراجع.

النص العربي يعاد تركيبه من موضع كل حرف على الصفحة، لأن الاستخراج المباشر
قد يعكس ترتيب الكلمات أو يلصقها ببعضها.
"""
import re
import unicodedata
from pathlib import Path

import pdfplumber

from domain.entities import Lesson, Section

_VALID_NAME = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_ARABIC = re.compile(r"[؀-ۿﭐ-﷿ﹰ-﻿]")
# أرقام أو كلمات إنجليزية داخل سطر عربي: تقرأ من اليسار لليمين
_LTR = re.compile(r"[0-9A-Za-z٠-٩]+(?:[ .,:/%-]?[0-9A-Za-z٠-٩]+)*")


def _rows(chars: list[dict]) -> list[list[dict]]:
    rows: list[list[dict]] = []
    for char in sorted(chars, key=lambda c: (c["bottom"], c["x0"])):
        if rows and abs(char["bottom"] - rows[-1][0]["bottom"]) <= char["size"] * 0.4:
            rows[-1].append(char)
        else:
            rows.append([char])
    return rows


def _line(row: list[dict]) -> str:
    rtl = any(_ARABIC.search(c["text"]) for c in row)
    row.sort(key=lambda c: c["x0"] + c["x1"], reverse=rtl)
    text, previous = "", None
    for char in row:
        value = unicodedata.normalize("NFKC", char["text"])
        if previous:
            gap = previous["x0"] - char["x1"] if rtl else char["x0"] - previous["x1"]
            if gap > char["size"] * 0.15:
                text += " "
        if rtl and re.fullmatch(r"[0-9A-Za-z]+", value):
            value = value[::-1]
        text += value
        previous = char
    if rtl:
        text = _LTR.sub(lambda match: match.group()[::-1], text)
    return text.replace("ـ", "")


def _page_lines(page) -> list[str]:
    # الحروف التي بدون رمز معروف تظهر كـ (cid:N) فنتجاهلها
    chars = [c for c in page.dedupe_chars().chars if not c["text"].startswith("(cid:")]
    lines = (" ".join(_line(row).split()) for row in _rows(chars))
    return [line for line in lines if line]


def _title(lines: list[str], number: int) -> str:
    """أول سطر قصير في الصفحة هو عنوان الموضوع."""
    first = lines[0]
    if len(lines) > 1 and len(first) <= 50 and not first.endswith((".", "،", "؟", ":")):
        return first
    return f"صفحة {number}"


def load_pdf_lesson(path: Path) -> Lesson:
    if not _VALID_NAME.match(path.stem):
        raise ValueError(f"اسم ملف الـ PDF لازم يكون إنجليزي بدون مسافات، مثل lesson1.pdf: {path.name}")
    sections = []
    with pdfplumber.open(path) as pdf:
        # عنوان الدرس من خصائص الملف (Title في Word)، وإلا اسم الملف
        lesson_title = str((pdf.metadata or {}).get("Title") or "").strip() or path.stem
        for number, page in enumerate(pdf.pages, 1):
            lines = _page_lines(page)
            if lines:
                title = _title(lines, number)
                body = lines[1:] if title == lines[0] else lines
                sections.append(
                    Section(f"page-{number}", number, title, " ".join(body), path.name, number)
                )
    if not sections:
        raise ValueError(f"لا يوجد نص قابل للقراءة (غالبا PDF مصور scan): {path.name}")
    return Lesson(path.stem, lesson_title, f"من ملف {path.name}", tuple(sections))
