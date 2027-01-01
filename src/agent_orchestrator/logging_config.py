"""Structured JSON logging (stdlib only)."""
from __future__ import annotations
import json, logging, sys
from datetime import datetime, timezone

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {"timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
                   "level": record.levelname, "logger": record.name, "message": record.getMessage()}
        reserved = {"name","msg","args","levelname","levelno","pathname","filename","module",
                    "exc_info","exc_text","stack_info","lineno","funcName","created","msecs",
                    "relativeCreated","thread","threadName","processName","process","taskName","message"}
        for key, value in record.__dict__.items():
            if key not in reserved and key not in payload and not key.startswith("_"):
                try: json.dumps(value)
                except (TypeError, ValueError): continue
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)

def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)
    if not any(getattr(h, "_json_handler", False) for h in logger.handlers):
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(JsonFormatter())
        handler._json_handler = True  # type: ignore[attr-defined]
        logger.addHandler(handler)
    logger.setLevel(level.upper())
    logger.propagate = False
    return logger
