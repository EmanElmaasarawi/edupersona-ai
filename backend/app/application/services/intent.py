"""تحديد نية الطالب بقواعد بسيطة: تحية، شكر، ملخص، أو سؤال متابعة يعتمد على ما قبله."""
import re

_DIACRITICS = re.compile(r"[ً-ٰٟـ]")
_GREETING = {"السلام", "عليكم", "ورحمه", "الله", "وبركاته", "اهلا", "مرحبا", "هاي", "صباح", "مساء",
             "الخير", "ازيك", "hi", "hello"}
_THANKS = {"شكرا", "متشكر", "متشكره", "تسلم", "تسلمي", "جزيلا", "ليك", "لك", "تمام"}
_OVERVIEW = ("انجاز", "لخص", "ملخص", "تلخيص", "اعماله", "اهم النقاط", "اهم المعلومات", "بيتكلم عن",
             "يتحدث عن", "اشرح الدرس", "اشرحلي الدرس")
_FOLLOW_START = {"طب", "طيب", "وايه", "وما", "وماذا", "ومتي", "وامتي", "وفين", "واين", "وليه",
                 "ولماذا", "وازاي", "وكيف", "ومين", "ومن", "وهل", "كمان"}
_FOLLOW_ANY = {"عنه", "عنها", "فيه", "فيها", "كمان", "برضه", "ده", "دي", "بتاعه", "بتاعها"}
_PRONOUN_NOUN = re.compile(
    r"^(انجازات|اعمال|حيات|وفات|مولد|نشات|اسباب|نتايج|نتائج|سمك|مكونات|اهميت|دور)(ه|ها)$"
)
_SUBJECTLESS = {"توفي", "ولد", "مات", "اتولد", "عمل", "حكم"}


def _words(text: str) -> list[str]:
    text = _DIACRITICS.sub("", text.lower()).translate(str.maketrans("أإآىة", "ااايه"))
    return re.findall(r"\w+", text)


def detect_intent(question: str) -> str:
    words = _words(question)
    if words and set(words) <= _GREETING:
        return "greeting"
    if words and set(words) <= _THANKS:
        return "thanks"
    if any(key in " ".join(words) for key in _OVERVIEW):
        return "overview"
    return "question"


def is_follow_up(question: str) -> bool:
    words = _words(question)
    if not words:
        return False
    return (
        words[0] in _FOLLOW_START
        or any(w in _FOLLOW_ANY or _PRONOUN_NOUN.match(w) for w in words)
        or (len(words) <= 3 and any(w in _SUBJECTLESS for w in words))
    )
