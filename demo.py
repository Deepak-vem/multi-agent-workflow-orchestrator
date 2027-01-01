"""Runnable demo: executes the built-in sample payload through the service layer."""
from pathlib import Path
import json, sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from agent_orchestrator.cli import SAMPLE
from agent_orchestrator.service import run_payload

if __name__ == "__main__":
    print(json.dumps(run_payload(json.loads(json.dumps(SAMPLE))), indent=2))
