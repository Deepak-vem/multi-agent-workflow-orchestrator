# Contributing to Multi-Agent Workflow Orchestrator

Thanks for your interest. This project is intentionally dependency-light and
clone-and-run friendly — please keep it that way.

## Development setup
```bash
git clone https://github.com/Deepak-vem/multi-agent-workflow-orchestrator.git
cd multi-agent-workflow-orchestrator
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Guidelines
- Add or update tests for every behaviour change; CI must pass on Windows, macOS and Linux.
- Keep the core deterministic and free of network/secret dependencies; put providers behind the service layer.
- Use structured errors (`ValidationError`) and JSON logging instead of prints in library code.
- Update README/docs/CHANGELOG when behaviour or payloads change.
- Never commit secrets, API keys, or real customer/personal data.
