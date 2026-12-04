"""استرجاع BM25 خفيف مع تطبيع للعربية. لا يحتاج أي مكتبات."""
import math
import re
from collections import Counter

from domain.entities import Chunk, Lesson

_DIACRITICS = re.compile(r"[ً-ٰٟـ]")
_TOKEN = re.compile(r"\w+")
_PREFIXES = ("وبال", "وال", "بال", "فال", "كال", "ولل", "ال", "لل")
_SUFFIXES = ("ات", "ها", "ون", "ين", "ه")


def _normalize(text: str) -> str:
    text = _DIACRITICS.sub("", text.lower())
    return text.translate(str.maketrans("أإآىة", "ااايه"))


_STOPWORDS = set(
    _normalize(
        "في من الى على عن هو هي ما ماذا كيف لماذا متى اين هل و او ثم التي الذي هذا هذه ذلك "
        "ان كان يكون مع كل بين عند اذا لكن يعني ايه ازاي ليه امتى فين اللي ده دي عايز عايزه "
        "اشرح اشرحلي وضح قول لي يا مش the a is what how why of"
    ).split()
)


def _stem(word: str) -> str:
    for prefix in _PREFIXES:
        if word.startswith(prefix) and len(word) - len(prefix) >= 3:
            word = word[len(prefix):]
            break
    for suffix in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokenize(text: str) -> list[str]:
    return [_stem(w) for w in _TOKEN.findall(_normalize(text)) if w not in _STOPWORDS]


class KeywordRetriever:
    def retrieve(self, lesson: Lesson, query: str, section_id: str, top_k: int) -> list[Chunk]:
        terms = set(tokenize(query))
        docs = [Counter(tokenize(f"{s.title} {s.content}")) for s in lesson.sections]
        if not terms or not docs:
            return []
        average = sum(sum(d.values()) for d in docs) / len(docs)
        scored = []
        for section, doc in zip(lesson.sections, docs):
            score = 0.0
            for term in terms:
                frequency = doc[term]
                if not frequency:
                    continue
                matches = sum(1 for d in docs if term in d)
                idf = math.log(1 + (len(docs) - matches + 0.5) / (matches + 0.5))
                length = sum(doc.values())
                score += idf * frequency * 2.5 / (frequency + 1.5 * (0.25 + 0.75 * length / average))
            if score > 0:
                if section.id == section_id:
                    score *= 1.15  # أفضلية بسيطة للقسم الحالي
                scored.append((score, section))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [Chunk(s.id, s.title, s.content, s.source, s.page) for _, s in scored[:top_k]]
