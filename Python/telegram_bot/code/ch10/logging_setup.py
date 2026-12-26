import logging
from logging.handlers import RotatingFileHandler


def setup_logging(path: str = "bot.log", level: int = logging.INFO) -> None:
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    console = logging.StreamHandler()
    file = RotatingFileHandler(path, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    console.setFormatter(formatter)
    file.setFormatter(formatter)
    logging.basicConfig(level=level, handlers=[console, file], force=True)
