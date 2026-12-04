"""تسجيل المسار والحالة والزمن فقط: بدون أسئلة الطلاب أو المفاتيح أو الـ headers."""
import logging


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=level.upper(), format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
