"""Command-line interface: health | demo | run | serve."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .api import health, serve
from .config import Settings
from .service import ValidationError, run_payload

SAMPLE = {'goal': 'Explain retrieval-augmented generation for enterprise search', 'audience': 'engineering leaders', 'quality_score': 0.9}

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="multi-agent-workflow-orchestrator", description="A deterministic multi-agent workflow engine with dependency-aware task scheduling, shared state, retries, and reviewer gates.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("health", help="Print service health as JSON")
    sub.add_parser("demo", help="Run the built-in sample payload")
    run = sub.add_parser("run", help="Run a JSON payload from a file (or stdin with -)")
    run.add_argument("--input", required=True, help="Input JSON file, or - for stdin")
    run.add_argument("--output", help="Write JSON result to this file instead of stdout")
    run.add_argument("--indent", type=int, default=2, help="JSON indent (default: 2)")
    srv = sub.add_parser("serve", help="Start the HTTP API server")
    srv.add_argument("--host", default=None)
    srv.add_argument("--port", type=int, default=None)
    srv.add_argument("--config", help="Optional JSON config file")
    return parser

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "health":
            print(json.dumps(health(), indent=2)); return 0
        if args.command == "demo":
            print(json.dumps(run_payload(json.loads(json.dumps(SAMPLE))), indent=2)); return 0
        if args.command == "run":
            raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
            result = run_payload(json.loads(raw))
            text = json.dumps(result, indent=args.indent)
            if args.output:
                Path(args.output).write_text(text + "\n", encoding="utf-8")
            else:
                print(text)
            return 0
        if args.command == "serve":
            settings = Settings.from_file(args.config) if args.config else Settings.from_env()
            overrides = {}
            if args.host is not None: overrides["host"] = args.host
            if args.port is not None: overrides["port"] = args.port
            if overrides:
                settings = Settings(**{**settings.__dict__, **overrides}).validate()
            serve(settings); return 0
    except FileNotFoundError as exc:
        print(json.dumps({"ok": False, "error": "file_not_found", "detail": str(exc)}), file=sys.stderr); return 2
    except (json.JSONDecodeError, ValidationError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": "invalid_input", "detail": str(exc)}), file=sys.stderr); return 2
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
