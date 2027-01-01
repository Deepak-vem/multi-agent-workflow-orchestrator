"""Runtime configuration: defaults < JSON file < environment variables."""
from __future__ import annotations
import json, os
from dataclasses import dataclass
from pathlib import Path

ENV_PREFIX = "MULTI_AGENT_WORKFLOW_ORCHESTRATOR_"

@dataclass(frozen=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8000
    log_level: str = "INFO"
    max_payload_bytes: int = 1_000_000

    def validate(self) -> "Settings":
        if not isinstance(self.host, str) or not self.host:
            raise ValueError("host must be a non-empty string")
        if isinstance(self.port, bool) or not isinstance(self.port, int) or not 0 <= self.port <= 65535:
            raise ValueError("port must be an integer between 0 and 65535")
        if self.log_level.upper() not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("log_level must be DEBUG, INFO, WARNING, ERROR or CRITICAL")
        if not isinstance(self.max_payload_bytes, int) or self.max_payload_bytes <= 0:
            raise ValueError("max_payload_bytes must be a positive integer")
        return self

    @classmethod
    def from_env(cls, environ: dict | None = None) -> "Settings":
        env = os.environ if environ is None else environ
        values: dict = {}
        if ENV_PREFIX + "HOST" in env: values["host"] = env[ENV_PREFIX + "HOST"]
        if ENV_PREFIX + "PORT" in env:
            try: values["port"] = int(env[ENV_PREFIX + "PORT"])
            except ValueError as exc: raise ValueError("PORT environment variable must be an integer") from exc
        if ENV_PREFIX + "LOG_LEVEL" in env: values["log_level"] = env[ENV_PREFIX + "LOG_LEVEL"].upper()
        if ENV_PREFIX + "MAX_PAYLOAD_BYTES" in env:
            try: values["max_payload_bytes"] = int(env[ENV_PREFIX + "MAX_PAYLOAD_BYTES"])
            except ValueError as exc: raise ValueError("MAX_PAYLOAD_BYTES must be an integer") from exc
        return cls(**values).validate()

    @classmethod
    def from_file(cls, path: str | Path) -> "Settings":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("config file must contain a JSON object")
        allowed = {"host", "port", "log_level", "max_payload_bytes"}
        unknown = set(data) - allowed
        if unknown:
            raise ValueError(f"unknown config keys: {sorted(unknown)}")
        return cls(**data).validate()
